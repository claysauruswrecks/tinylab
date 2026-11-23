#!/usr/bin/env python3

# ============================================================================
# ARCHIVED — mark for archival
# ============================================================================
# This file is marked for archival in the tinylab cleanup (2026-11-23).
# It is dead weight: superseded by the modern training pipeline
# (``python -m tinylab.train``) and the golden on-ramps
# (``make train-composition-ramp`` / ``make bench-composition-*``).
#
# Reason: One-off profiling scripts for debugging throughput, memory, and data loading. They use hardcoded paths and ad-hoc logic.
#
# Future integration plan: If any profiling methodology is reusable, capture it as a bench suite in tinylab/bench/suites/bench_profile.py instead.
# ============================================================================
#
import time
import torch
import sys
sys.path.insert(0, "/Users/couchetard/openagent-workspace/private/tinylab")

from tinylab.config import ModelConfig
from tinylab.model.simcot_model import SimCoTModel
from tinylab.model.swa import swa_mask

# Config: d_model=128, n_layers=3, window=64
cfg = ModelConfig(
    d_model=128, n_layers=3, window=64,
    vocab_size=16384, d_ff=512,
    nope_layers=0, layer_types=("swa",),
    q_heads=4, kv_heads=2, d_head=32,
    sequence_length=4096,
)
model = SimCoTModel(cfg)
model.train()

device = torch.device("cpu")
T = 4096
idx = torch.randint(0, 16384, (1, T), device=device)
tgt = idx.clone()
mask = swa_mask(cfg, device=device)

# Forward + backward
loss = model.full_loss(idx, tgt, mask)
loss.backward()

# Profile gradient norm computation (line 851-854)
t0 = time.time()
for _ in range(100):
    grad_norm = 0.0
    for p in model.parameters():
        if p.grad is not None:
            grad_norm += p.grad.norm().item() ** 2
    grad_norm = grad_norm**0.5
t1 = time.time()
print(f"100 gradient norm computations: {(t1 - t0) / 100 * 1000:.1f}ms each")

# Profile compute_alpha
from tinylab.scheduler import compute_alpha
loss_history = [(i * 4096, 10.0) for i in range(50)]
t0 = time.time()
for _ in range(100):
    alpha = compute_alpha(loss_history, window=50)
t1 = time.time()
print(f"100 compute_alpha calls: {(t1 - t0) / 100 * 1000:.1f}ms each")

# Profile loss.item()
t0 = time.time()
for _ in range(100):
    _ = loss.item()
t1 = time.time()
print(f"100 loss.item() calls: {(t1 - t0) / 100 * 1000:.1f}ms each")
