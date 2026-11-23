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
import os
import sys
sys.path.insert(0, "/Users/couchetard/openagent-workspace/private/tinylab")

from tinylab.data.dataset import TokenizedDataset
from tinylab.data.tokenizer import UnicodeTokenizer

parquet_path = os.path.expanduser('~/.cache/huggingface/hub/datasets--littlelearner--LittleCurriculum-Chat/snapshots/16eaf620a5aa6da48ec766a37f3538df4e884293/math.parquet')

# Create dataset
t0 = time.time()
ds = TokenizedDataset(
    tokenizer_type="unicode",
    vocab_size=16384,
    seq_length=4096,
    data_source="local",
    data_file=parquet_path,
)
t1 = time.time()
print(f"Dataset creation: {(t1 - t0) * 1000:.1f}ms")

# Profile data loading
t0 = time.time()
count = 0
for seq in ds:
    count += 1
    if count >= 10:
        break
t1 = time.time()
print(f"10 sequences: {(t1 - t0) * 1000:.1f}ms ({(10 * 4096) / (t1 - t0):.0f} tok/s)")

# Profile tokenization only
tokenizer = UnicodeTokenizer(vocab_size=16384)
t0 = time.time()
for _ in range(100):
    _ = ds._format_lc_row("test problem text here", "test answer", "test solution text here")
t1 = time.time()
print(f"100 format_lc_row: {(t1 - t0) / 100 * 1000:.1f}ms each")
