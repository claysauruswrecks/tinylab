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
from tinylab.train.loop import _pad_to_fit

# Config: d_model=128, n_layers=3, window=64
cfg = ModelConfig(
    d_model=128, n_layers=3, window=64,
    vocab_size=16384, d_ff=512,
    nope_layers=0, layer_types=("swa",),
    q_heads=4, kv_heads=2, d_head=32,
    sequence_length=4096,
)
model = SimCoTModel(cfg)

# Profile _pad_to_fit
t0 = time.time()
for _ in range(100):
    idx = torch.randint(0, 16384, (1, 4096))
    labels = torch.randint(0, 16384, (1, 4096))
    loss_mask = torch.ones(1, 4096)
    idx, T = _pad_to_fit(idx, model)
    labels, T = _pad_to_fit(labels, model)
    loss_mask, T = _pad_to_fit(loss_mask, model)
t1 = time.time()
print(f"100 _pad_to_fit calls: {(t1 - t0) / 100 * 1000:.1f}ms each")
