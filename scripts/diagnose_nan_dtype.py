"""Test if fp32 forward pass is stable through 40 steps."""

import torch
import torch.nn as nn
import argparse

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

# Test both dtypes
for dtype_str, dtype in [("fp16", torch.float16), ("fp32", torch.float32)]:
    print(f"\n{'='*60}")
    print(f"Testing {dtype_str} ({dtype})")
    print(f"{'='*60}")
    
    torch.manual_seed(52)
    model = build_model(config, "composition", **model_kwargs)
    device = torch.device("cpu")
    model = model.to(device)
    optimizer = get_optimizer("adamw", model.parameters(), lr=args.lr, weight_decay=args.weight_decay,
                              betas=(args.beta1, args.beta2), eps=args.adamw_eps)
    
    torch.manual_seed(52)
    
    nan_step = None
    for step in range(1, 41):
        input_ids = torch.randint(0, 256, (4, 512))
        targets = torch.randint(0, 256, (4, 512))
        
        model.zero_grad()
        
        if dtype == torch.float16:
            with torch.autocast(device_type="cpu", dtype=torch.float16):
                loss = model.full_loss(input_ids, targets, None, use_checkpointing=False)
        else:
            loss = model.full_loss(input_ids, targets, None, use_checkpointing=False)
        
        loss_val = loss.item()
        
        if torch.isnan(loss):
            if nan_step is None:
                nan_step = step
            print(f"  Step {step}: loss=NaN")
        elif step <= 5 or step == 40 or step == nan_step:
            print(f"  Step {step}: loss={loss_val:.4f}")
        
        if torch.isnan(loss):
            loss.backward()
        else:
            loss.backward()
            optimizer.step()
            optimizer.zero_grad()
    
    if nan_step:
        print(f"  *** NaN first appears at step {nan_step}")
    else:
        print(f"  *** All 40 steps clean")
