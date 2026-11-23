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
from tinylab.data.dataset import TokenizedDataset, create_dataloader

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
dataset = TokenizedDataset(
    tokenizer_type="unicode",
    vocab_size=16384,
    seq_length=4096,
    data_source="local",
    data_file=parquet_path,
)

# Build mask
mask = swa_mask(cfg, device=device)
optimizer = torch.optim.AdamW(model.parameters(), lr=0.0003)

# Create dataloader
dl = create_dataloader(dataset)
batch_iter = iter(dl)

# Warmup
for _ in range(3):
    batch = next(batch_iter)
    input_ids = batch["input_ids"].to(device)
    labels = batch["labels"].to(device)
    loss_mask = batch.get("loss_mask", None)
    if loss_mask is not None:
        loss_mask = loss_mask.to(device)
    
    loss = model.full_loss(input_ids, labels, mask)
    loss.backward()
    optimizer.step()
    optimizer.zero_grad()

# Profile 10 steps with detailed timing
t0 = time.time()
step_times = []
for step in range(10):
    step_start = time.time()
    
    # Data loading
    batch = next(batch_iter)
    input_ids = batch["input_ids"].to(device)
    labels = batch["labels"].to(device)
    loss_mask = batch.get("loss_mask", None)
    if loss_mask is not None:
        loss_mask = loss_mask.to(device)
    t_data = time.time()
    
    # Forward + backward
    loss = model.full_loss(input_ids, labels, mask)
    loss.backward()
    t_bwd = time.time()
    
    # Optimizer step
    optimizer.step()
    optimizer.zero_grad()
    t_opt = time.time()
    
    step_end = time.time()
    
    step_times.append((step_end - step_start) * 1000)
    print(f"Step {step}: data={((t_data - step_start) * 1000):.1f}ms fwd+bwd={((t_bwd - t_data) * 1000):.1f}ms opt={((t_opt - t_bwd) * 1000):.1f}ms other={((step_end - t_opt) * 1000):.1f}ms total={((step_end - step_start) * 1000):.1f}ms")

print(f"\nAvg step: {sum(step_times) / len(step_times):.1f}ms")
print(f"Avg throughput: {4096 / (sum(step_times) / len(step_times) / 1000):.0f} tok/s")
