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

# Create a batch
batch = torch.randint(0, 16384, (1, 4096))
labels = batch.clone()
mask = swa_mask(cfg, device=device)

# Warmup
loss = model.full_loss(batch, labels, mask)
loss.backward()

# Profile 10 full_loss calls
t0 = time.time()
for i in range(10):
    loss = model.full_loss(batch, labels, mask)
    loss.backward()
t1 = time.time()
print(f"10 full_loss calls: {(t1 - t0) / 10 * 1000:.1f}ms each")
print(f"Throughput: {4096 / ((t1 - t0) / 10):.0f} tok/s")
