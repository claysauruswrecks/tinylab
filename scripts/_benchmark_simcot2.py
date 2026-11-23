#!/usr/bin/env python3

# ============================================================================
# ARCHIVED — mark for archival
# ============================================================================
# This file is marked for archival in the tinylab cleanup (2026-11-23).
# It is dead weight: superseded by the modern training pipeline
# (``python -m tinylab.train``) and the golden on-ramps
# (``make train-composition-ramp`` / ``make bench-composition-*``).
#
# Reason: Old benchmark scripts for data/parquet/simcot that predate the unified benchmark harness (tinylab/bench/runners/ and tinylab/bench/suites/).
#
# Future integration plan: If any benchmark data loaders or metrics are reusable, migrate them into tinylab/bench/utils/ or a new bench suite.
# ============================================================================
#
import time
import torch
import sys
sys.path.insert(0, "/Users/couchetard/openagent-workspace/private/tinylab")

from tinylab.config import ModelConfig
from tinylab.model.simcot_model import SimCoTModel
from tinylab.model.swa import swa_mask
import torch.nn.functional as F

# Config: d_model=128, n_layers=3, window=64 (ours)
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
tgt = torch.randint(0, 16384, (1, T), device=device)
mask = swa_mask(cfg, device=device)

# Benchmark forward pass only
t0 = time.time()
with torch.no_grad():
    for _ in range(3):
        _ = model(idx, mask)
t1 = time.time()
print("Forward pass: %.1fms" % ((t1 - t0) / 3 * 1000))

# Benchmark full_loss (no backward)
t0 = time.time()
with torch.no_grad():
    for _ in range(3):
        _ = model.full_loss(idx, tgt, mask)
t1 = time.time()
print("full_loss (no backward): %.1fms" % ((t1 - t0) / 3 * 1000))

# Benchmark forward + backward
model.train()
t0 = time.time()
for _ in range(3):
    loss = model.full_loss(idx, tgt, mask)
    loss.backward()
t1 = time.time()
print("Forward + backward: %.1fms" % ((t1 - t0) / 3 * 1000))
