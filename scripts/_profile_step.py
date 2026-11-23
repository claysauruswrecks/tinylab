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
from tinylab.data.dataset import TokenizedDataset
import os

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

# Load data
parquet_path = os.path.expanduser('~/.cache/huggingface/hub/datasets--littlelearner--LittleCurriculum-Chat/snapshots/16eaf620a5aa6da48ec766a37f3538df4e884293/math.parquet')

# Create dataset
ds = TokenizedDataset(
    tokenizer_type="unicode",
    vocab_size=16384,
    seq_length=4096,
    data_source="local",
    data_file=parquet_path,
)

# Build mask
mask = swa_mask(cfg, device=device)
optimizer = torch.optim.AdamW(model.parameters(), lr=0.0003)

# Warmup
for _ in range(3):
    for seq in ds:
        idx = seq.unsqueeze(0).to(device)
        tgt = idx.clone()
        loss = model.full_loss(idx, tgt, mask)
        loss.backward()
        optimizer.step()
        optimizer.zero_grad()
        break

# Profile one step
t0 = time.time()
for _ in range(10):
    t_data = time.time()
    for seq in ds:
        idx = seq.unsqueeze(0).to(device)
        tgt = idx.clone()
        break
    t_data_end = time.time()

    t_fwd = time.time()
    loss = model.full_loss(idx, tgt, mask)
    t_fwd_end = time.time()

    t_bwd = time.time()
    loss.backward()
    t_bwd_end = time.time()

    t_opt = time.time()
    optimizer.step()
    optimizer.zero_grad()
    t_opt_end = time.time()

    t_step = time.time()

print("Per-step breakdown (avg over 10 steps):")
print(f"  Data loading: {(t_data_end - t_data) * 1000:.1f}ms")
print(f"  Forward pass: {(t_fwd_end - t_fwd) * 1000:.1f}ms")
print(f"  Backward pass: {(t_bwd_end - t_bwd) * 1000:.1f}ms")
print(f"  Optimizer step: {(t_opt_end - t_opt) * 1000:.1f}ms")
print(f"  Total step: {(t_step - t0) / 10 * 1000:.1f}ms")
