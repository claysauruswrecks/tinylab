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
import torch
import sys
sys.path.insert(0, "/Users/couchetard/openagent-workspace/private/tinylab")

from tinylab.config import ModelConfig
from tinylab.model.simcot_model import SimCoTModel
from tinylab.model.swa import swa_mask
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

device = torch.device("cpu")
T = 4096
idx = torch.randint(0, 16384, (1, T), device=device)

# Build mask
mask = swa_mask(cfg, device=device)
print(f"Original mask shape: {mask.shape}")

# Pad idx
idx_padded, new_T = _pad_to_fit(idx, model)
print(f"Padded idx shape: {idx_padded.shape}, new_T: {new_T}")

# The mask shape is [1, W, 2*W] = [1, 64, 128]
# The padded idx shape is [1, new_T]
# The SlidingWindowAttention expects mask to be [1, W, 2*W] for each chunk
# So the mask shape should not change after padding
