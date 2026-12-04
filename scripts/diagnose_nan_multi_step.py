"""Multi-step NaN trace: run 40 steps in fp16, check when NaN appears."""

import torch
import torch.nn as nn
import argparse
import math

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
    # Optimizer params
    lr=0.01, weight_decay=0.1, beta1=0.9, beta2=0.95, eps=1e-3,
    muon_ns_iterations=5, muon_decay=1.0, muon_decay_every=1,
    muon_exponential=False,
    adamw_eps=1e-3,
    # Scheduler
    warmup_steps=2000,
    # Other
    clip_grad=None,
)

model_kwargs = assemble_model_kwargs(args, config)
model = build_model(config, "composition", **model_kwargs)

device = torch.device("cpu")
model = model.to(device)

# AdamW optimizer
optimizer = get_optimizer("adamw", model.parameters(), lr=args.lr, weight_decay=args.weight_decay,
                          betas=(args.beta1, args.beta2), eps=args.adamw_eps)
lr = args.lr

# Track which params first go NaN
first_nan_param = {}
first_nan_step = {}

# Generate random data
torch.manual_seed(52)

print("Running 40 steps in fp16...")
print("="*70)

for step in range(1, 41):
    # Generate new random data each step (like training loop)
    input_ids = torch.randint(0, 256, (4, 512))  # short seq for speed
    targets = torch.randint(0, 256, (4, 512))
    
    # Forward in fp16
    model.zero_grad()
    
    with torch.autocast(device_type="cpu", dtype=torch.float16):
        loss = model.full_loss(input_ids, targets, None, use_checkpointing=False)
    
    loss_val = loss.item()
    
    # Backward
    loss.backward()
    
    # Check for NaN gradients BEFORE clipping
    nan_grads = [name for name, g in model.named_parameters() 
                 if g.grad is not None and torch.isnan(g.grad).any()]
    
    # Check for NaN params
    nan_params = [name for name, p in model.named_parameters()
                  if torch.isnan(p).any() or torch.isinf(p).any()]
    
    # Compute gradient norm
    total_norm = 0.0
    for name, p in model.named_parameters():
        if p.grad is not None:
            total_norm += p.grad.data.float().pow(2).sum().item()
    total_norm = total_norm ** 0.5
    
    # Log status
    if nan_grads or nan_params or step <= 5 or step == 35 or step == 40:
        print(f"Step {step:3d}: loss={loss_val:.4f} gnorm={total_norm:.6f} "
              f"nan_grads={len(nan_grads)} nan_params={len(nan_params)}")
        if nan_grads and len(nan_grads) <= 5:
            print(f"  NaN grads: {nan_grads}")
        if nan_params and len(nan_params) <= 5:
            print(f"  NaN params: {nan_params}")
    
    # Record first NaN
    for name in nan_grads:
        if name not in first_nan_param:
            first_nan_param[name] = step
    for name in nan_params:
        if name not in first_nan_param:
            first_nan_param[name] = step
    
    # Step optimizer
    optimizer.step()
    lr += 0.0  # no scheduler in this test
    optimizer.zero_grad()

print("\n" + "="*70)
print("First NaN occurrence:")
if first_nan_param:
    for name, step in sorted(first_nan_param.items(), key=lambda x: x[1]):
        print(f"  {name}: first NaN at step {step}")
else:
    print("  No NaN occurred in 40 steps")
