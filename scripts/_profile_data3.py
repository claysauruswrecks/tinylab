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
import pandas as pd
import os

parquet_path = os.path.expanduser('~/.cache/huggingface/hub/datasets--littlelearner--LittleCurriculum-Chat/snapshots/16eaf620a5aa6da48ec766a37f3538df4e884293/math.parquet')
df = pd.read_parquet(parquet_path)

print(f"Total rows: {len(df)}")
print(f"Problem length stats:")
print(df['problem'].str.len().describe())
print(f"\nSolution length stats:")
print(df['solution'].str.len().describe())
print(f"\nAnswer length stats:")
print(df['answer'].str.len().describe())
print(f"\nTotal text length (problem + solution + answer):")
total = df['problem'].str.len() + df['solution'].str.len() + df['answer'].str.len()
print(total.describe())
print(f"\nMax total text length: {total.max()}")
