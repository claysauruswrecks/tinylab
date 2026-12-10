"""Profile backward pass after gelu removal + RoPE fusion + MIMO BMM."""
import os
os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"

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

# Aggregate
print(prof.key_averages(group_by_input_shape=True).table(
    sort_by="cpu_time_total", row_limit=20
))

# Save for analysis
import json
stats = []
for a in prof.key_averages():
    stats.append({
        "name": a.key,
        "cpu_time": a.cpu_time_total,
            "cpu_time_total_pct": a.cpu_time_total / sum(s.cpu_time_total for s in prof.key_averages()) * 100,
            "self_cpu_time": a.self_cpu_time_total,
            "self_cpu_time_pct": a.self_cpu_time_total / sum(s.cpu_time_total for s in prof.key_averages()) * 100,
    })
print(f"Total CPU time: {prof.key_averages().total_cpu_time:.1f}ms")
with open('/tmp/prof_v3.json', 'w') as f:
    json.dump(stats, f, indent=2)
print(f"\nSaved to /tmp/prof_v3.json ({len(stats)} entries)")
