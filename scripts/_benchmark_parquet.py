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
import pandas as pd
import os

parquet_path = os.path.expanduser('~/.cache/huggingface/hub/datasets--littlelearner--LittleCurriculum-Chat/snapshots/16eaf620a5aa6da48ec766a37f3538df4e884293/math.parquet')

# Read parquet
t0 = time.time()
df = pd.read_parquet(parquet_path)
t1 = time.time()
print(f"Parquet read: {t1 - t0:.2f}s ({len(df)} rows)")

# Check column types
print(f"Columns: {list(df.columns)}")
print(f"First row: {df.iloc[0]}")
