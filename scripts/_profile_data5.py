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

parquet_path = os.path.expanduser('~/.cache/huggingface/hub/datasets--littlelearner--LittleCurriculum-Chat/snapshots/16eaf620a5aa6da48ec766a37f3538df4e884293/math.parquet')

# Create dataset
ds = TokenizedDataset(
    tokenizer_type="unicode",
    vocab_size=16384,
    seq_length=4096,
    data_source="local",
    data_file=parquet_path,
)

# Profile data loading step by step
dataset = ds.dataset

# Step 1: Dataset iteration
t0 = time.time()
items = []
for item in dataset["train"]:
    items.append(item)
    if len(items) >= 8:
        break
t1 = time.time()
print(f"Step 1: Dataset iteration (8 items): {(t1 - t0) * 1000:.1f}ms")

# Step 2: Format LC rows
t0 = time.time()
texts = []
for item in items:
    if isinstance(item, dict) and "problem" in item:
        text = ds._format_lc_row(item["problem"], item.get("answer", ""), item.get("solution", ""))
        texts.append(text)
t1 = time.time()
print(f"Step 2: Format LC rows (8 items): {(t1 - t0) * 1000:.1f}ms")

# Step 3: Tokenize
t0 = time.time()
from tinylab.data.tokenizer import UnicodeTokenizer
tokenizer = UnicodeTokenizer(vocab_size=16384)
encoded = tokenizer(texts)
t1 = time.time()
print(f"Step 3: Tokenize (8 texts): {(t1 - t0) * 1000:.1f}ms")
print(f"  Encoded length: {sum(len(x) for x in encoded["input_ids"])} tokens")

# Step 4: Yield sequences
t0 = time.time()
# The _process_batch yields sequences of seq_length (4096) tokens
# From 8 items, we get ~8 * avg_tokens / 4096 sequences
total_tokens = sum(len(x) for x in encoded["input_ids"])
print(f"Step 4: Total tokens: {total_tokens}")
print(f"Step 4: Sequences yielded: {total_tokens // 4096}")
t1 = time.time()
print(f"Step 4: Yield sequences: {(t1 - t0) * 1000:.1f}ms")
