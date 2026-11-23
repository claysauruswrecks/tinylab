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
ds = TokenizedDataset(
    tokenizer_type="unicode",
    vocab_size=16384,
    seq_length=4096,
    data_source="local",
    data_file=parquet_path,
)

# Get the dataset
dataset = ds.dataset

# Profile dataset iteration
t0 = time.time()
count = 0
for item in dataset["train"]:
    count += 1
    if count >= 10:
        break
t1 = time.time()
print(f"10 dataset items: {(t1 - t0) * 1000:.1f}ms ({count} items)")

# Profile tokenization
tokenizer = UnicodeTokenizer(vocab_size=16384)
t0 = time.time()
texts = []
for item in list(dataset["train"])[:10]:
    if isinstance(item, dict) and "problem" in item:
        texts.append(ds._format_lc_row(item["problem"], item.get("answer", ""), item.get("solution", "")))
t1 = time.time()
print(f"10 format_lc_row: {(t1 - t0) * 1000:.1f}ms")

# Profile tokenizer call
t0 = time.time()
encoded = tokenizer(texts)
t1 = time.time()
print(f"Tokenize 10 texts: {(t1 - t0) * 1000:.1f}ms")
print(f"Encoded length: {len(encoded)} tokens total")
