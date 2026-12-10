"""Compare forward-only throughput (no backward) to estimate backward fraction."""
import os
os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"

import time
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
model.eval()
model.enable_compile(mode="reduce-overhead")

idx = torch.randint(0, 256, (2, 16384))
mask = swa_mask(model_cfg, device="cpu")

# Warmup
with torch.no_grad():
    _ = model.body(idx, mask)

# Benchmark forward only
times = []
for _ in range(5):
    t0 = time.perf_counter()
    with torch.no_grad():
        _ = model.body(idx, mask)
    t1 = time.perf_counter()
    times.append((t1 - t0) * 1000)

avg_fwd = sum(times) / len(times)
tok_s_fwd = 2 * 16384 / (avg_fwd / 1000)
print(f"Forward only: {avg_fwd:.1f}ms, {tok_s_fwd:,.0f} tok/s")

# Full step (forward + backward)
model.train()
idx2 = torch.randint(0, 256, (2, 16384))
tgt = torch.randint(0, 256, (2, 16384))
mask2 = swa_mask(model_cfg, device="cpu")

# Warmup backward
loss = model.full_loss(idx2, tgt, mask2)
loss.backward()
for p in model.parameters():
    if p.grad is not None:
        p.grad.zero_()

times = []
for _ in range(5):
    t0 = time.perf_counter()
    loss = model.full_loss(idx2, tgt, mask2)
    loss.backward()
    for p in model.parameters():
        if p.grad is not None:
            p.grad.zero_()
    t1 = time.perf_counter()
    times.append((t1 - t0) * 1000)

avg_full = sum(times) / len(times)
tok_s_full = 2 * 16384 / (avg_full / 1000)
print(f"Full step:    {avg_full:.1f}ms, {tok_s_full:,.0f} tok/s")
print(f"Backward est: {avg_full - avg_fwd:.1f}ms ({(avg_full-avg_fwd)/avg_full*100:.0f}% of step)")
