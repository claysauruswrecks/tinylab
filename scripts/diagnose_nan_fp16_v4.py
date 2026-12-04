"""Diagnose NaN at step 35: focus on backward pass, skip Muon.

We know from W&B that:
- Forward pass works for steps 0-34
- At step 35, Gnorm is NaN
- Loss is logged as nan at step 35

Hypothesis: backward pass produces NaN gradients at step 35 due to
numerical instability in fp16. Let's trace which operation produces NaN.
"""

import torch
import torch.nn as nn
import argparse
import math

torch.manual_seed(52)

from tinylab.config import Config
from tinylab.train.models import build_model
from tinylab.train.config import assemble_model_kwargs

config = Config()
object.__setattr__(config.model, "d_model", 256)
object.__setattr__(config.model, "n_layers", 5)
object.__setattr__(config.model, "window", 128)
object.__setattr__(config.model, "d_ff", 128)
object.__setattr__(config.model, "d_ff_override", 128)
object.__setattr__(config.model, "d_head", 64)
object.__setattr__(config.model, "q_heads", 2)
object.__setattr__(config.model, "kv_heads", 1)
object.__setattr__(config.model, "vocab_size", 256)
object.__setattr__(config.model, "act", "relu2")
object.__setattr__(config.model, "rms_eps", 1e-6)
object.__setattr__(config.model, "rope_base", 262144)
object.__setattr__(config.model, "logo", True)
object.__setattr__(config.model, "logo_local_mode", "ssd")
object.__setattr__(config.model, "logo_local_chunk_size", 128)
object.__setattr__(config.model, "logo_global_chunk_size", 128)
object.__setattr__(config.model, "mamba3_mimo_rank", 2)
object.__setattr__(config.model, "mamba3_trapezoidal", True)
object.__setattr__(config.model, "mamba3_bc_norm", True)

args = argparse.Namespace(
    model="composition",
    depth_mu=None, depth_sigma=None, depth_lam=None, depth_scale=None,
    early_exit=False, exit_threshold=1e-4, exit_patience=2, max_r=64,
    prelude_layers=2, core_blocks=4, loop_r=4, coda_layers=2, moe_routing=False, moe_routes=4,
    fprm=False, fp_thresh=1e-4, max_iter=64, max_iter_dist="det",
    stepsize=0.01, stepsize_decay=0.0, decay_patience=10,
    training_mode="det", init_std=0.02, fixed_init=False,
    encoder_layers=3, decoder_layers=3, sliding_window=32, readout="tied",
    n_layers=5, re_inject=True, nope_layers=0, nope_log_a=362.0,
    extension_mode="auto", yarn_factor=None, yarn_temp=None, yarn_mode="ntk",
    loss="factorized", d_head=64, kv_heads=1, q_heads=2, vocab_size=256,
    sample_softmax=False, n_negatives=128,
    unlikelihood_alpha=0.0, unlikelihood_level="token", unlikelihood_window=128, gating_type="softmax",
    spark_density=1.0, hapax=False, hapax_window=128,
    lookup_ffn=False, lookup_hash_bits=8, lookup_n_hashes=4,
    stochastic_act=False, stochastic_sparsity=0.9, venom_sparsity=0.0,
    wasi_rank=0, n_shared=0,
    mol_enabled=False, mol_d_thin=256, mol_n_blocks=4,
    mol_k_active=1, mol_d_ff=512, mol_n_shared=1,
    mol_load_balancing_coef=0.01, mol_layers=(),
    logo=True, logo_pool_ratio=4, logo_local_mode="ssd",
    logo_window=None, logo_local_window=None,
    logo_local_chunk_size=128, logo_global_window=None,
    logo_global_chunk_size=128,
    logo_local_recurrent=False, logo_global_recurrent=False,
    adaptive_softmax=False, route_stat=None,
    imitation_lambda=0.0, imitation_use_hidden_mse=False,
    n_rounds=2, n_experts=2,
    d_model=256,
)

model_kwargs = assemble_model_kwargs(args, config)
model = build_model(config, "composition", **model_kwargs)

# Move to fp16
model = model.to(torch.float16)
device = torch.device("cpu")
model = model.to(device)
for p in model.parameters():
    p.requires_grad = True

# Data - same seed as W&B
torch.manual_seed(52)
seq_len = 16384
batch_size = 4
input_ids = torch.randint(0, 256, (batch_size, seq_len))
targets = torch.randint(0, 256, (batch_size, seq_len))

# Run a single forward + backward and trace NaN
print("Running forward pass in fp16...")
model.zero_grad()

with torch.autocast(device_type="cpu", dtype=torch.float16):
    loss = model.full_loss(input_ids, targets, None, use_checkpointing=False)

print(f"Loss before backward: {loss.item():.4f}")
print(f"Loss dtype: {loss.dtype}")
print(f"Loss is_nan: {torch.isnan(loss).item()}")
print(f"Loss is_inf: {torch.isinf(loss).item()}")

# Check all params for NaN before backward
nan_params_before = []
for name, p in model.named_parameters():
    if torch.isnan(p).any() or torch.isinf(p).any():
        nan_params_before.append(name)
if nan_params_before:
    print(f"NaN/Inf params BEFORE backward ({len(nan_params_before)}): {nan_params_before[:10]}")
else:
    print("No NaN/Inf params before backward")

print("\nRunning backward pass...")
try:
    loss.backward()
except Exception as e:
    print(f"Backward raised: {e}")

# Check for NaN gradients
print("\nChecking gradients...")
nan_grads = []
inf_grads = []
for name, g in model.named_parameters():
    if g.grad is not None:
        if torch.isnan(g.grad).any():
            nan_grads.append(name)
        if torch.isinf(g.grad).any():
            inf_grads.append(name)

if nan_grads:
    print(f"NaN grads ({len(nan_grads)}): {nan_grads[:15]}")
else:
    print("No NaN grads")

if inf_grads:
    print(f"Inf grads ({len(inf_grads)}): {inf_grads[:15]}")
else:
    print("No Inf grads")

# Check params after backward
nan_params_after = []
for name, p in model.named_parameters():
    if torch.isnan(p).any() or torch.isinf(p).any():
        nan_params_after.append(name)
if nan_params_after:
    print(f"NaN/Inf params AFTER backward ({len(nan_params_after)}): {nan_params_after[:10]}")
else:
    print("No NaN/Inf params after backward")

# Check forward output for NaN
print("\nChecking forward activations for NaN...")
# Re-run forward with hook tracking
nan_layers = {}

class NaTHook:
    def __init__(self, name):
        self.name = name
        self.has_nan = False
        
    def __call__(self, module, input, output):
        if torch.isnan(output).any():
            self.has_nan = True
            print(f"  NaN in {self.name}: output shape {output.shape}")

# Register hooks on all modules
hooks = []
for name, module in model.named_modules():
    if isinstance(module, (nn.Linear, nn.LayerNorm, nn.RMSNorm)):
        hook = NaTHook(name)
        hooks.append(module.register_forward_hook(hook))

model.zero_grad()
with torch.autocast(device_type="cpu", dtype=torch.float16):
    loss = model.full_loss(input_ids, targets, None, use_checkpointing=False)

for hook in hooks:
    hook.remove()

# Print layers with NaN
nan_layers = []
for name, module in model.named_modules():
    if hasattr(module, '_nan_hook') and module._nan_hook:
        nan_layers.append(name)

print(f"\nLayers with NaN activations: {len(nan_layers)}")

# Now let's try fp32 to see if it's fp16 specific
print("\n" + "="*60)
print("Testing with fp32...")
print("="*60)

model32 = build_model(config, "composition", **model_kwargs)
model32 = model32.to(torch.float32).to(device)
for p in model32.parameters():
    p.requires_grad = True

torch.manual_seed(52)
input_ids32 = torch.randint(0, 256, (batch_size, seq_len))
targets32 = torch.randint(0, 256, (batch_size, seq_len))

model32.zero_grad()
with torch.autocast(device_type="cpu", dtype=torch.float32):
    loss32 = model32.full_loss(input_ids32, targets32, None, use_checkpointing=False)

print(f"Loss (fp32) before backward: {loss32.item():.4f}")
loss32.backward()

nan_grads32 = []
for name, g in model32.named_parameters():
    if g.grad is not None and torch.isnan(g.grad).any():
        nan_grads32.append(name)

if nan_grads32:
    print(f"NaN grads (fp32) ({len(nan_grads32)}): {nan_grads32[:10]}")
else:
    print("No NaN grads (fp32)")
