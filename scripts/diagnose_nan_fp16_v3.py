"""Diagnose NaN at step 35: composition model + logo (SSD) + fp16 + Muon, CPU.

Exact config from W&B runs:
  - model=composition, d256, 5l, window=128, logo=true, logo_local_mode=ssd
  - n_experts=2, n_rounds=2, mamba3_mimo_rank=2
  - fp16, lr=0.01, Muon, seed=52
  - seq_len=16384, batch_size=4
"""

import torch
import torch.nn as nn
import argparse
import math

torch.manual_seed(52)

from tinylab.config import Config
from tinylab.train.models import build_model
from tinylab.train.config import assemble_model_kwargs
from tinylab.train.optimizers import MuonWithAuxAdam

# Build model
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

# Check param shapes
print("Param shapes:")
for name, p in model.named_parameters():
    print(f"  {name}: {tuple(p.shape)} ndim={p.ndim}")

# Move to fp16
model = model.to(torch.float16)
device = torch.device("cpu")
model = model.to(device)
for p in model.parameters():
    p.requires_grad = True

# Data
seq_len = 16384
batch_size = 4
torch.manual_seed(52)
input_ids = torch.randint(0, 256, (batch_size, seq_len))
targets = torch.randint(0, 256, (batch_size, seq_len))

# Optimizer
muon_params = [p for p in model.parameters() if p.ndim >= 2]
other_params = [p for p in model.parameters() if p.ndim < 2]
ns_coefficients = (3.4445, -4.775, 2.0315)

print(f"\nMuon params (2D): {len(muon_params)}, Other params (1D): {len(other_params)}")

optimizer = MuonWithAuxAdam([
    dict(
        params=muon_params,
        lr=0.01,
        weight_decay=0.1,
        momentum=0.95,
        ns_steps=5,
        ns_coefficients=ns_coefficients,
        adjust_lr_fn="match_rms_adamw",
    ),
    dict(
        params=other_params,
        lr=0.01 * 0.1,
        weight_decay=0.1,
        betas=(0.9, 0.95),
        eps=1e-3,
    ),
])

# Training loop with per-step diagnostics
vocab_entropy = math.log(256)  # 5.5452
print(f"\nDevice: {device}, Dtype: fp16")
print(f"Model params: {sum(p.numel() for p in model.parameters()):,}")
print(f"Vocab entropy: {vocab_entropy:.4f}")
print()

for step in range(40):
    model.zero_grad()
    
    with torch.autocast(device_type="cpu", dtype=torch.float16):
        loss = model.full_loss(input_ids, targets, None, use_checkpointing=False)
        
        if torch.isnan(loss) or torch.isinf(loss):
            print(f"Step {step}: LOSS ISSUE before backward! loss={loss.item() if not torch.isnan(loss) else 'nan'}")
            for name, p in model.named_parameters():
                if torch.isnan(p).any() or torch.isinf(p).any():
                    print(f"  NaN/Inf in param {name}")
            break
        
        loss.backward()
    
    # Check for NaN/Inf in gradients
    nan_grads = []
    inf_grads = []
    max_abs_grads = {}
    for name, g in model.named_parameters():
        if g.grad is not None:
            if torch.isnan(g.grad).any():
                nan_grads.append(name)
            if torch.isinf(g.grad).any():
                inf_grads.append(name)
            max_abs_grads[name] = g.grad.abs().max().item()
    
    if nan_grads or inf_grads:
        print(f"\n*** Step {step}: GRADIENT ISSUE! ***")
        if nan_grads:
            print(f"  NaN grads ({len(nan_grads)}): {nan_grads[:10]}")
        if inf_grads:
            print(f"  Inf grads ({len(inf_grads)}): {inf_grads[:10]}")
        break
    
    # Grad norm
    total_norm = torch.sqrt(sum((g.grad ** 2).sum() for g in model.parameters() if g.grad is not None))
    
    # Gradient clipping
    grad_clip = 1.0
    if total_norm > grad_clip:
        clip_coef = grad_clip / (total_norm + 1e-6)
        for g in model.parameters():
            if g.grad is not None:
                g.grad.mul_(clip_coef)
        total_norm = grad_clip
    
    # Optimizer step
    optimizer.step()
    
    # Check params after optimizer step
    for name, p in model.named_parameters():
        if torch.isnan(p).any() or torch.isinf(p).any():
            print(f"\n*** Step {step}: PARAM ISSUE after optimizer! param={name} ***")
            break
    
    # Log
    loss_val = loss.item()
    gnorm = total_norm.item()
    if step % 5 == 0 or torch.isnan(loss) or torch.isinf(loss) or gnorm > 10:
        print(f"Step {step}: loss={loss_val:.4f} gnorm={gnorm:.4f}")

print("\nDone")
