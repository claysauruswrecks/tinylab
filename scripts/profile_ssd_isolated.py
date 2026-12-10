"""Profile SSD forward+backward in isolation to measure the optimization target."""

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
model.train()

# Get the SSD layer from layer 1 (first looped block)
ssd_global = model.blocks[1].mixer.ssd_global

# Create a single-token input to isolate SSD
x = torch.randn(2, 16384, 256)

print("=== SSD Global Forward+Backward Profile ===")
print(f"Input shape: {x.shape}")
print(f"Chunk size: {ssd_global.chunk_size}")
print(f"MIMO rank: {ssd_global.mimo_rank}")
print(f"n_heads: {ssd_global.n_heads}, d_head: {ssd_global.d_head}, n_state: {ssd_global.n_state}")

# Warmup
_ = ssd_global(x)
x.requires_grad_(True)
loss = ssd_global(x).sum()
loss.backward()
x.grad.zero_()

# Profile forward
t0 = time.perf_counter()
out = ssd_global(x)
t1 = time.perf_counter()
print(f"SSD forward: {(t1-t0)*1000:.1f}ms")

# Profile backward
t0 = time.perf_counter()
loss = out.sum()
loss.backward()
t1 = time.perf_counter()
print(f"SSD backward: {(t1-t0)*1000:.1f}ms")

# Profile with compile
print("\n=== With torch.compile (reduce-overhead) ===")
ssd_global.enable_compile = lambda mode: None  # no-op
ssd_compiled = torch.compile(ssd_global, mode="reduce-overhead")

# Warmup
x.requires_grad_(True)
_ = ssd_compiled(x)
loss = ssd_compiled(x).sum()
loss.backward()
x.grad.zero_()

t0 = time.perf_counter()
out = ssd_compiled(x)
t1 = time.perf_counter()
print(f"SSD forward (compiled): {(t1-t0)*1000:.1f}ms")

t0 = time.perf_counter()
loss = out.sum()
loss.backward()
t1 = time.perf_counter()
print(f"SSD backward (compiled): {(t1-t0)*1000:.1f}ms")

# Profile backward with profiler
print("\n=== Backward Profile (compiled) ===")
x.requires_grad_(True)
out = ssd_compiled(x)
with torch.profiler.profile(
    activities=[torch.profiler.ProfilerActivity.CPU],
    record_shapes=False,
    profile_memory=False,
    with_stack=False,
) as prof:
    loss = out.sum()
    loss.backward()

print(prof.key_averages().table(sort_by="cpu_time_total", row_limit=15))
print(f"\nTotal CPU time: {prof.key_averages().total_cpu_time:.1f}ms")
