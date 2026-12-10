"""Trace mul operations with torch.autograd.profiler."""
import os
os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"

import torch
from torch.autograd.profiler import profile
from tinylab.config import Config, ModelConfig, DataConfig, TrainConfig
from tinylab.train.models import build_model
from tinylab.model.swa import swa_mask

model_cfg = ModelConfig(
    d_model=256, n_layers=5, n_rounds=2, d_head=64, kv_heads=1, q_heads=2,
    d_ff=128, window=128, rms_eps=1e-6, rope_base=262144, vocab_size=256,
    logo=True, logo_local_mode="ssd", logo_local_window=None,
    logo_local_chunk_size=128, logo_global_window=None, logo_global_chunk_size=128,
    mamba3_mimo_rank=2, mamba3_trapezoidal=True, mamba3_bc_norm=True,
    act="relu2",
)
cfg = Config(
    model=model_cfg,
    data=DataConfig(batch_size=2, sequence_length=16384, tokenizer="unicode"),
    train=TrainConfig(seed=42),
)
model = build_model(cfg, "composition", n_rounds=2, re_inject=True, logo=True, logo_pool_ratio=4, logo_local_mode="ssd", logo_local_window=None, logo_local_chunk_size=128, logo_global_window=None, logo_global_chunk_size=128)
model = model.cpu()
model.train()
model.enable_compile(mode="reduce-overhead")

idx = torch.randint(0, 256, (2, 16384))
tgt = torch.randint(0, 256, (2, 16384))
mask = swa_mask(model_cfg, device="cpu")

# Warmup
loss = model.full_loss(idx, tgt, mask)
loss.backward()
for p in model.parameters():
    if p.grad is not None:
        p.grad.zero_()

# Profile backward with stack traces
with profile(record_shapes=True, profile_memory=True, use_cpu=True) as prof:
    loss = model.full_loss(idx, tgt, mask)
    loss.backward()

# Print top events
print("=== TOP 15 BY SELF CPU TIME ===")
events = sorted(prof.key_averages(), key=lambda k: k.self_cpu_time_total, reverse=True)[:15]
total = sum(k.self_cpu_time_total for k in prof.key_averages())
for k in events:
    pct = k.self_cpu_time_total / total * 100
    print(f"  {k.key}: {k.self_cpu_time_total:.1f}ms ({pct:.1f}%)")

# Print stack traces for top mul
print("\n=== MUL STACK TRACES (top 3) ===")
mul_events = [k for k in prof.key_averages() if 'mul' in k.key.lower() and k.key != 'aten::mul']
for k in sorted(mul_events, key=lambda x: x.self_cpu_time_total, reverse=True)[:3]:
    print(f"\n{ k.key}: {k.self_cpu_time_total:.1f}ms")
    print(f"  Input shapes: {k.input_shapes}")
    for frame in k.stack[:5]:
        print(f"  {frame}")
