"""Detailed backward profile - identify mul sources."""
import os
os.environ["OMP_NUM_THREADS"] = "12"

import torch
torch._dynamo.config.suppress_errors = True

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

# Profile backward
with torch.profiler.profile(
    activities=[torch.profiler.ProfilerActivity.CPU],
    record_shapes=True,
    with_stack=True,
) as prof:
    loss = model.full_loss(idx, tgt, mask)
    loss.backward()

# Group by op name and find mul sources
total = sum(a.self_cpu_time_total for a in prof.key_averages())
print(f"\nTotal self CPU time: {total:.1f}ms\n")

# Show all aten ops sorted by self_cpu_time
ops = prof.key_averages()
mul_ops = [a for a in ops if 'mul' in a.key.lower()]
mul_ops.sort(key=lambda a: a.self_cpu_time_total, reverse=True)

print("=== MUL operations (top 20) ===")
for a in mul_ops[:20]:
    pct = a.self_cpu_time_total / total * 100
    # Show first stack frame
    stack = a.stack if a.stack else "N/A"
    print(f"  {a.key:55s} {a.self_cpu_time_total:8.1f}ms  ({pct:5.1f}%)")
    # Show stack
    for line in str(stack).split('\n')[:3]:
        print(f"    {line}")
    print()

# Show top 15 overall
print("=== TOP 15 overall ===")
top = sorted(ops, key=lambda a: a.self_cpu_time_total, reverse=True)[:15]
for a in top:
    pct = a.self_cpu_time_total / total * 100
    print(f"  {a.key:55s} {a.self_cpu_time_total:8.1f}ms  ({pct:5.1f}%)")
