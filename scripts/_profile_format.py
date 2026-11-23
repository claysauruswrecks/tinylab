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
import sys
sys.path.insert(0, "/Users/couchetard/openagent-workspace/private/tinylab")

# Simulate what happens in _process_batch
def format_lc_row_with_import(problem, answer, solution):
    """Simulates _format_lc_row which imports name_to_str every call"""
    from tinylab.data.special_tokens import name_to_str
    return (
        name_to_str("<|atom:tinylab:v0:turn:user:start|>") + "\n"
        + f"{problem}\n"
        + name_to_str("<|atom:tinylab:v0:turn:assistant:start|>") + "\n"
        + name_to_str("<|atom:tinylab:v0:turn:assistant:reasoning:start|>") + "\n"
        + f"{solution}\n"
        + name_to_str("<|atom:tinylab:v0:turn:assistant:reasoning:end|>") + "\n"
        + name_to_str("<|atom:tinylab:v0:turn:assistant:answer:start|>") + "\n"
        + f"{answer}\n"
        + name_to_str("<|atom:tinylab:v0:turn:assistant:answer:end|>") + "\n"
        + name_to_str("<|atom:tinylab:v0:turn:assistant:end|>")
    )

# Load a sample row
import pandas as pd
import os
parquet_path = os.path.expanduser('~/.cache/huggingface/hub/datasets--littlelearner--LittleCurriculum-Chat/snapshots/16eaf620a5aa6da48ec766a37f3538df4e884293/math.parquet')
df = pd.read_parquet(parquet_path)
row = df.iloc[0]

# Profile 8 format_lc_row calls (one batch)
t0 = time.time()
for _ in range(8):
    result = format_lc_row_with_import(row["problem"], row["answer"], row["solution"])
t1 = time.time()
print(f"8 format_lc_row calls (with import): {(t1 - t0) * 1000:.1f}ms")

# Now profile the full _process_batch
from tinylab.data.dataset import TokenizedDataset
from tinylab.data.tokenizer import UnicodeTokenizer

ds = TokenizedDataset(
    tokenizer_type="unicode",
    vocab_size=16384,
    seq_length=4096,
    data_source="local",
    data_file=parquet_path,
)

# Profile 10 full sequences
t0 = time.time()
count = 0
for seq in ds:
    count += 1
    if count >= 10:
        break
t1 = time.time()
print(f"10 sequences: {(t1 - t0) * 1000:.1f}ms ({(10 * 4096) / (t1 - t0):.0f} tok/s)")
