"""Quick benchmark to confirm current throughput after all optimizations."""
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

# Benchmark
import time
times = []
for i in range(5):
    for p in model.parameters():
        if p.grad is not None:
            p.grad.zero_()
    t0 = time.time()
    loss = model.full_loss(idx, tgt, mask)
    loss.backward()
    t1 = time.time()
    times.append((t1 - t0) * 1000)

print(f"Times: {[f'{t:.1f}' for t in times]}")
print(f"Average: {sum(times)/len(times):.1f}ms")
print(f"Tok/s: {2 * 16384 / (sum(times)/len(times)/1000):.0f}")
