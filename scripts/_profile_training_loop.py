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
from tinylab.train.loop import training_loop
from tinylab.train.scheduler import compute_alpha
from tinylab.data.dataset import TokenizedDataset, create_dataloader
import wandb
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

# Initialize W&B
wandb.init(mode="offline", project="test", dir="/tmp/wandb_test3")

# Create dataloader
dl = create_dataloader(dataset)

# Profile the training loop
t0 = time.time()
for step in range(24):
    step_start = time.time()
    
    # Simulate one step of the training loop
    batch = next(dl)
    input_ids = batch["input_ids"].to(device)
    labels = batch["labels"].to(device)
    loss_mask = batch.get("loss_mask", None)
    if loss_mask is not None:
        loss_mask = loss_mask.to(device)
    
    loss = model.full_loss(input_ids, labels, mask)
    loss.backward()
    optimizer.step()
    optimizer.zero_grad()
    
    step_end = time.time()
    print(f"Step {step}: {((step_end - step_start) * 1000):.1f}ms")

t1 = time.time()
print(f"\nAvg step: {(t1 - t0) / 24 * 1000:.1f}ms")
print(f"Avg throughput: {4096 / ((t1 - t0) / 24):.0f} tok/s")
