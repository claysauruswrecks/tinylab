"""Profile backward pass in detail with v2 (after RoPE fusion + BMM)."""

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

# Warmup
idx = torch.randint(0, 256, (2, 16384))
tgt = torch.randint(0, 256, (2, 16384))
mask = swa_mask(model_cfg, device="cpu")
loss = model.full_loss(idx, tgt, mask)
loss.backward()
for p in model.parameters():
    if p.grad is not None:
        p.grad.zero_()

# Profile backward with profiler
with torch.autograd.profiler.profile(record_shapes=True, profile_memory=True, use_cpu=True) as prof:
    loss = model.full_loss(idx, tgt, mask)
    loss.backward()

# Aggregate by function name
total_time = 0
by_func = {}
for event in prof.key_averages():
    name = event.key
    by_func[name] = by_func.get(name, 0) + event.self_cpu_time_total
    total_time += event.self_cpu_time_total

sorted_events = sorted(by_func.items(), key=lambda x: x[1], reverse=True)

print(f"\n=== Top 50 backward ops by CPU time (batch=2, seq=16384) ===")
print(f"{'Function':55s} {'Time (ms)':>10s}  {'%':>6s}")
print("-" * 72)
for name, ms in sorted_events[:50]:
    pct = ms / total_time * 100 if total_time > 0 else 0
    print(f"{name:55s} {ms:10.1f}  {pct:5.1f}%")
remaining = total_time - sum(ms for _, ms in sorted_events[:50])
pct_remaining = 100 - sum(ms / total_time * 100 for _, ms in sorted_events[:50])
print(f"{'... (remaining)':55s} {remaining:10.1f}  {pct_remaining:5.1f}%")
print(f"\nTotal CPU time: {total_time:.1f}ms")

# Per-component gradient norms
print(f"\n=== Gradient Norms by Component ===")
groups = {}
for name, param in model.named_parameters():
    if param.grad is not None:
        gnorm = param.grad.data.norm(2).item()
        if "." in name:
            top = name.split(".")[0]
        else:
            top = name
        if top not in groups:
            groups[top] = 0
        groups[top] += gnorm ** 2

total_group = sum(groups.values()) ** 0.5
sorted_groups = sorted(groups.items(), key=lambda x: x[1], reverse=True)
for name, gnorm_sq in sorted_groups:
    gnorm = gnorm_sq ** 0.5
    pct = gnorm / total_group * 100 if total_group > 0 else 0
    print(f"  {name:30s} {gnorm:12.4f}  {pct:9.1f}%")

# Save for later comparison
import json
top50 = [{"name": n, "ms": round(m, 1)} for n, m in sorted_events[:50]]
with open("/tmp/prof_v2.json", "w") as f:
    json.dump(top50, f)
