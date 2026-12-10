"""Identify which mul operations dominate the backward pass."""
import os
os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"

import torch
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

# Profile with stack traces for mul
with torch.profiler.profile(
    activities=[torch.profiler.ProfilerActivity.CPU],
    with_stack=True,
    record_shapes=False,
) as prof:
    loss = model.full_loss(idx, tgt, mask)
    loss.backward()

# Get all mul events with stack traces
mul_events = [k for k in prof.key_averages() if 'mul' in k.key.lower()]
total_time = sum(k.self_cpu_time_total for k in prof.key_averages())

print(f"Total CPU time: {total_time:.1f}ms")
print(f"\n=== MUL EVENTS (top 10) ===")
mul_total = sum(k.self_cpu_time_total for k in mul_events)
print(f"Mul total: {mul_total:.1f}ms ({mul_total/total_time*100:.1f}%)")
for k in sorted(mul_events, key=lambda x: x.self_cpu_time_total, reverse=True)[:10]:
    print(f"  {k.key}: {k.self_cpu_time_total:.1f}ms")
    # Print first few stack frames
    for line in k.stack[:3]:
        print(f"    {line[:120]}")
