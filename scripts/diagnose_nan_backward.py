"""Trace backward pass and optimizer step at step 8."""

import torch
import torch.nn as nn
import argparse

torch.manual_seed(52)

from tinylab.config import Config
from tinylab.train.models import build_model
from tinylab.train.config import assemble_model_kwargs
from tinylab.train.optimizers import get_optimizer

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
    model="composition", depth_mu=None, depth_sigma=None, depth_lam=None, depth_scale=None,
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
    lr=0.01, weight_decay=0.1, beta1=0.9, beta2=0.95, eps=1e-3,
    warmup_steps=2000, clip_grad=None, adamw_eps=1e-3,
)

model_kwargs = assemble_model_kwargs(args, config)
model = build_model(config, "composition", **model_kwargs)
device = torch.device("cpu")
model = model.to(device)
optimizer = get_optimizer("adamw", model.parameters(), lr=args.lr, weight_decay=args.weight_decay,
                          betas=(args.beta1, args.beta2), eps=args.adamw_eps)

torch.manual_seed(52)

# Run steps 1-7
print("Running steps 1-7...")
for step in range(1, 8):
    input_ids = torch.randint(0, 256, (4, 512))
    targets = torch.randint(0, 256, (4, 512))
    model.zero_grad()
    with torch.autocast(device_type="cpu", dtype=torch.float16):
        loss = model.full_loss(input_ids, targets, None, use_checkpointing=False)
    loss.backward()
    optimizer.step()
    optimizer.zero_grad()

print(f"Steps 1-7 done. Loss: {loss.item():.4f}")

# === STEP 8: Trace backward + optimizer ===
print("\n=== STEP 8 ===")
input_ids = torch.randint(0, 256, (4, 512))
targets = torch.randint(0, 256, (4, 512))
model.zero_grad()

# Forward
with torch.autocast(device_type="cpu", dtype=torch.float16):
    loss = model.full_loss(input_ids, targets, None, use_checkpointing=False)
print(f"Forward loss: {loss.item():.4f} nan={torch.isnan(loss).item()}")

# Check params before backward
nan_before = sum(1 for p in model.parameters() if torch.isnan(p).any())
print(f"NaN params before backward: {nan_before}")

# Backward
print("Running backward...")
loss.backward()

# Check grads after backward
nan_grads = []
for name, g in model.named_parameters():
    if g.grad is not None and torch.isnan(g.grad).any():
        nan_grads.append(name)
print(f"NaN grads after backward: {len(nan_grads)}")

# Check params after backward
nan_after = sum(1 for p in model.parameters() if torch.isnan(p).any())
print(f"NaN params after backward: {nan_after}")

# Compute grad norm
total_norm = 0.0
for g in model.parameters():
    if g.grad is not None:
        total_norm += g.grad.data.float().pow(2).sum().item()
total_norm = total_norm ** 0.5
print(f"Grad norm (float32): {total_norm:.4f}")

# Check if any grad is NaN or Inf
for name, g in model.named_parameters():
    if g.grad is not None:
        if torch.isnan(g.grad).any():
            print(f"  NaN grad: {name}")
            break

# === Now manually step AdamW and trace ===
print("\n=== MANUALLY STEPPING ADAMW ===")

# Save param copies
saved_params = {name: p.clone() for name, p in model.named_parameters()}

# AdamW step: check what each param update does
for name, p in model.named_parameters():
    if p.grad is None:
        continue
    
    # AdamW update:
    # state = optimizer.state[p]
    # exp_avg = state['exp_avg']
    # exp_avg_sq = state['exp_avg_sq']
    
    # Get optimizer state
    state = optimizer.state.get(p, {})
    exp_avg = state.get('exp_avg', None)
    exp_avg_sq = state.get('exp_avg_sq', None)
    
    grad = p.grad.float()
    grad_norm = grad.norm().item()
    grad_max = grad.abs().max().item()
    grad_nan = torch.isnan(grad).any()
    
    # Check for NaN in state
    state_nan = False
    for k, v in state.items():
        if isinstance(v, torch.Tensor) and torch.isnan(v).any():
            state_nan = True
            break
    
    if grad_nan or state_nan or name.startswith('blocks.0.'):
        print(f"  {name}: grad_norm={grad_norm:.4f} grad_max={grad_max:.4f} "
              f"grad_nan={grad_nan} state_nan={state_nan}")

# Now actually step
print("\nStepping optimizer...")
optimizer.step()

# Check params after step
nan_after_step = []
for name, p in model.named_parameters():
    if torch.isnan(p).any() or torch.isinf(p).any():
        nan_after_step.append(name)
        # Compare with saved
        diff = (p - saved_params[name]).abs().max().item()
        print(f"  NaN/Inf: {name} (max diff from saved: {diff:.4f})")

print(f"\nTotal NaN/Inf params after step: {len(nan_after_step)}")
