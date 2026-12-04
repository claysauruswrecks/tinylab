"""Diagnostic: trace NaN entry point in fp16 training with Muon optimizer.

Reproduces the exact config from composition-d256-l3-r3-w128-optimized.yaml:
  - composition model, d256, 5 layers, n_rounds=2, n_experts=2
  - logo=ssd_both_c128, mamba3_mimo_rank=2
  - fp16, lr=0.01, muon optimizer, grad_clip=1.0
  - seq_len=16384, batch_size=4
  - seed=52

Logs per-step: loss, grad_norm, and which parameter first goes NaN.
Runs on CPU to avoid MPS OOM.
"""

import torch
import torch.nn as nn
import math

torch.manual_seed(52)

# --- Model ---
from tinylab.config import Config, ModelConfig
from tinylab.train.models import build_model
from tinylab.train.config import assemble_model_kwargs
import argparse

config = Config()
# Apply YAML overrides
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
object.__setattr__(config.model, "n_rounds", 2)
object.__setattr__(config.model, "n_experts", 2)
object.__setattr__(config.model, "logo", True)
object.__setattr__(config.model, "logo_local_mode", "ssd")
object.__setattr__(config.model, "logo_local_chunk_size", 128)
object.__setattr__(config.model, "logo_global_chunk_size", 128)
object.__setattr__(config.model, "mamba3_mimo_rank", 2)
object.__setattr__(config.model, "mamba3_trapezoidal", True)
object.__setattr__(config.model, "mamba3_bc_norm", True)

object.__setattr__(config.optim, "name", "muon")
object.__setattr__(config.optim, "lr", 0.01)
object.__setattr__(config.optim, "weight_decay", 0.1)
object.__setattr__(config.optim, "beta1", 0.9)
object.__setattr__(config.optim, "beta2", 0.95)
object.__setattr__(config.optim, "grad_clip", 1.0)
object.__setattr__(config.optim, "muon_momentum", 0.95)
object.__setattr__(config.optim, "muon_ns_steps", 5)
object.__setattr__(config.optim, "muon_ns_coefficients", "3.4445,-4.775,2.0315")
object.__setattr__(config.optim, "muon_adjust_lr_fn", "match_rms_adamw")

object.__setattr__(config.data, "sequence_length", 16384)
object.__setattr__(config.data, "batch_size", 4)
object.__setattr__(config.train, "dtype", "fp16")

args = argparse.Namespace(
    model="composition",
    depth_mu=None, depth_sigma=None, depth_lam=None, depth_scale=None,
    early_exit=False, exit_threshold=1e-4, exit_patience=2, max_r=64,
    prelude_layers=2, core_blocks=4, loop_r=4, coda_layers=2,
    moe_routing=False, moe_routes=4,
    fprm=False, fp_thresh=1e-4, max_iter=64, max_iter_dist="det",
    stepsize=0.01, stepsize_decay=0.0, decay_patience=10,
    training_mode="det", init_std=0.02, fixed_init=False,
    encoder_layers=3, decoder_layers=3, sliding_window=32,
    readout="tied",
    n_layers=5, re_inject=True, nope_layers=0, nope_log_a=362.0,
    extension_mode="auto", yarn_factor=None, yarn_temp=None, yarn_mode="ntk",
    loss="factorized", d_head=64, kv_heads=1, q_heads=2, vocab_size=256,
    sample_softmax=False, n_negatives=128,
    unlikelihood_alpha=0.0, unlikelihood_level="token",
    unlikelihood_window=128, gating_type="softmax",
    spark_density=1.0, hapax=False, hapax_window=128,
    lookup_ffn=False, lookup_hash_bits=8, lookup_n_hashes=4,
    stochastic_act=False, stochastic_sparsity=0.9, venom_sparsity=0.0,
    wasi_rank=0, n_shared=0,
    mol_enabled=False, mol_d_thin=256, mol_n_blocks=4,
    mol_k_active=1, mol_d_ff=512, mol_n_shared=1,
    mol_load_balancing_coef=0.01, mol_layers=(),
    logo=False, logo_pool_ratio=4, logo_local_mode="swa",
    logo_window=None, logo_local_window=None,
    logo_local_chunk_size=None, logo_global_window=None,
    logo_global_chunk_size=None,
    logo_local_recurrent=False, logo_global_recurrent=False,
    adaptive_softmax=False, route_stat=None,
    imitation_lambda=0.0, imitation_use_hidden_mse=False,
    n_rounds=2, n_experts=2,
    # Optimizer args
    optimizer="muon", lr=0.01, weight_decay=0.1, beta1=0.9, beta2=0.95,
    grad_clip=1.0, muon_momentum=0.95, muon_ns_steps=5,
    muon_ns_coefficients="3.4445,-4.775,2.0315", muon_adjust_lr_fn="match_rms_adamw",
    d_model=256,
    # Data args
    seq_len=16384, batch_size=4, data_source="local", data_file="",
    tokenizer_type="unicode", dataset_name="", dataset_config="",
    # Other
    compile=False, compile_mode="reduce-overhead", use_checkpointing=False,
    device="cpu", dtype="fp16", seed=52,
)

model_kwargs = assemble_model_kwargs(args, config)
print(f"Model kwargs: {model_kwargs}")

model = build_model(config, "composition", **model_kwargs)

# Move to fp16 CPU
model = model.to(torch.float16)
device = torch.device("cpu")
model = model.to(device)

# Make all params trainable
for p in model.parameters():
    p.requires_grad = True

# --- Data ---
seq_len = 16384
batch_size = 4
input_ids = torch.randint(0, 256, (batch_size, seq_len))
targets = torch.randint(0, 256, (batch_size, seq_len))

# --- Optimizer (exact Muon from our code) ---
from tinylab.train.optimizers import Muon, MuonWithAuxAdam

muon_params = [p for p in model.parameters() if p.ndim >= 2]
other_params = [p for p in model.parameters() if p.ndim < 2]
ns_coefficients = tuple(float(x) for x in config.optim.muon_ns_coefficients.split(","))

optimizer = MuonWithAuxAdam([
    dict(
        params=muon_params,
        lr=config.optim.lr,
        weight_decay=config.optim.weight_decay,
        momentum=config.optim.muon_momentum,
        ns_steps=config.optim.muon_ns_steps,
        ns_coefficients=ns_coefficients,
        adjust_lr_fn=config.optim.muon_adjust_lr_fn,
    ),
    dict(
        params=other_params,
        lr=config.optim.lr * 0.1,
        weight_decay=config.optim.weight_decay,
        betas=(config.optim.beta1, config.optim.beta2),
        eps=1e-3,  # fp16-safe
    ),
])

# --- LR scheduler ---
from tinylab.train.scheduler import CosineWarmupScheduler
scheduler = CosineWarmupScheduler(warmup_steps=200, total_steps=1000, base_lr=0.01)

# --- Training loop with per-step diagnostics ---
print(f"\nDevice: {device}")
print(f"Dtype: fp16")
print(f"Model params: {sum(p.numel() for p in model.parameters()):,}")
print(f"Muon params (2D): {len(muon_params)}, Other params (1D): {len(other_params)}")
print(f"ns_coefficients: {ns_coefficients}")
print()

use_amp = True
amp_dtype = torch.float16
use_cp = False

# Track which param first goes NaN
first_nan_param = {}

for step in range(50):
    model.zero_grad()
    
    with torch.autocast(device_type="cpu", dtype=torch.float16):
        loss = model.full_loss(input_ids, targets, None, use_checkpointing=use_cp)
        
        if torch.isnan(loss):
            print(f"Step {step}: LOSS NaN before backward! loss={loss}")
            # Check which params are NaN
            for name, p in model.named_parameters():
                if torch.isnan(p).any():
                    print(f"  NaN in {name}")
            break
        
        if torch.isinf(loss):
            print(f"Step {step}: LOSS INF before backward! loss={loss}")
            break
        
        loss.backward()
    
    # Check gradients
    nan_grads = []
    inf_grads = []
    for name, g in model.named_parameters():
        if g.grad is not None:
            if torch.isnan(g.grad).any():
                nan_grads.append(name)
            if torch.isinf(g.grad).any():
                inf_grads.append(name)
    
    if nan_grads or inf_grads:
        print(f"Step {step}: GRADIENT ISSUE!")
        print(f"  NaN grads: {nan_grads[:10]}")
        print(f"  Inf grads: {inf_grads[:10]}")
        # Check which params are NaN
        for name, p in model.named_parameters():
            if torch.isnan(p).any():
                print(f"  NaN in param {name}")
        break
    
    # Grad norm
    total_norm = torch.sqrt(sum((g.grad ** 2).sum() for g in model.parameters() if g.grad is not None))
    
    # Gradient clipping
    grad_clip = config.optim.grad_clip
    if total_norm > grad_clip:
        total_norm_clipped = total_norm.clone()
        clip_coef = grad_clip / (total_norm + 1e-6)
        for g in model.parameters():
            if g.grad is not None:
                g.grad.mul_(clip_coef)
        total_norm = total_norm_clipped
    
    # Check gradients after clipping
    nan_grads2 = []
    inf_grads2 = []
    for name, g in model.named_parameters():
        if g.grad is not None:
            if torch.isnan(g.grad).any():
                nan_grads2.append(name)
            if torch.isinf(g.grad).any():
                inf_grads2.append(name)
    
    if nan_grads2 or inf_grads2:
        print(f"Step {step}: GRADIENT ISSUE AFTER CLIPPING!")
        print(f"  NaN grads: {nan_grads2[:10]}")
        print(f"  Inf grads: {inf_grads2[:10]}")
        break
    
    # Optimizer step
    optimizer.step()
    
    if step % 5 == 0 or torch.isnan(loss) or torch.isinf(loss):
        loss_val = loss.item()
        gnorm = total_norm.item()
        lr_val = scheduler.get_lr(step)
        print(f"Step {step}: loss={loss_val:.4f} gnorm={gnorm:.4f} lr={lr_val:.6f}")
    
    # Update LR manually
    current_lr = scheduler.get_lr(step)
    for pg in optimizer.param_groups:
        if "lr" in pg:
            pg["lr"] = current_lr

print("\nDone")
