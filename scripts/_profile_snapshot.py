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
import os
import sys
sys.path.insert(0, "/Users/couchetard/openagent-workspace/private/tinylab")

from tinylab.config import ModelConfig
from tinylab.model.simcot_model import SimCoTModel
from tinylab.model.swa import swa_mask
from tinylab.train.snapshot import full_io_snapshot
from tinylab.data.tokenizer import UnicodeTokenizer

# Config: d_model=128, n_layers=3, window=64
cfg = ModelConfig(
    d_model=128, n_layers=3, window=64,
    vocab_size=16384, d_ff=512,
    nope_layers=0, layer_types=("swa",),
    q_heads=4, kv_heads=2, d_head=32,
    sequence_length=4096,
)
model = SimCoTModel(cfg)
model.eval()

device = torch.device("cpu")
T = 4096
idx = torch.randint(0, 16384, (1, T), device=device)
tgt = idx.clone()
mask = swa_mask(cfg, device=device)

tokenizer = UnicodeTokenizer(vocab_size=16384)

# Profile full_io_snapshot
t0 = time.time()
for _ in range(5):
    result = full_io_snapshot(
        model,
        idx,
        tgt,
        tokenizer,
        device=device,
        max_new_tokens=16,
        tokenizer_type="unicode",
        return_latency=True,
    )
t1 = time.time()
print(f"5 full_io_snapshot calls: {(t1 - t0) / 5 * 1000:.1f}ms each")
