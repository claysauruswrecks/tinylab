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

# Config 1: d_model=128, n_layers=3, window=64 (ours)
cfg1 = ModelConfig(
    d_model=128, n_layers=3, window=64,
    vocab_size=16384, d_ff=512,
    nope_layers=0, layer_types=("swa",),
    q_heads=4, kv_heads=2, d_head=32,
    sequence_length=4096,
)
m1 = SimCoTModel(cfg1)
m1.eval()

# Config 2: d_model=256, n_layers=1, window=64 (fast historical)
cfg2 = ModelConfig(
    d_model=256, n_layers=1, window=64,
    vocab_size=16384, d_ff=640,
    nope_layers=0, layer_types=("swa",),
    q_heads=4, kv_heads=2, d_head=32,
    sequence_length=4096,
)
m2 = SimCoTModel(cfg2)
m2.eval()

# Config 3: d_model=256, n_layers=1, window=128 (historical)
cfg3 = ModelConfig(
    d_model=256, n_layers=1, window=128,
    vocab_size=16384, d_ff=640,
    nope_layers=0, layer_types=("swa",),
    q_heads=4, kv_heads=2, d_head=32,
    sequence_length=4096,
)
m3 = SimCoTModel(cfg3)
m3.eval()

# Create dummy input
device = torch.device("cpu")
T = 4096
idx = torch.randint(0, 16384, (1, T), device=device)

# Build masks
mask1 = swa_mask(cfg1, device=device)
mask2 = swa_mask(cfg2, device=device)
mask3 = swa_mask(cfg3, device=device)

# Benchmark m1 (our config)
t0 = time.time()
with torch.no_grad():
    for _ in range(3):
        _ = m1(idx, mask1)
t1 = time.time()
print("Our simcot (d=128, l=3, w=64): %.1fms/step" % ((t1 - t0) / 3 * 1000))

# Benchmark m2 (fast historical config)
t0 = time.time()
with torch.no_grad():
    for _ in range(3):
        _ = m2(idx, mask2)
t1 = time.time()
print("Fast historical simcot (d=256, l=1, w=64): %.1fms/step" % ((t1 - t0) / 3 * 1000))

# Benchmark m3 (historical config)
t0 = time.time()
with torch.no_grad():
    for _ in range(3):
        _ = m3(idx, mask3)
t1 = time.time()
print("Historical simcot (d=256, l=1, w=128): %.1fms/step" % ((t1 - t0) / 3 * 1000))

print("\nThroughput comparison:")
print("Our simcot: %.0f tok/s" % (4096 / ((t1 - t0) / 3)))
print("Fast simcot: %.0f tok/s" % (4096 / ((t1 - t0) / 3)))
