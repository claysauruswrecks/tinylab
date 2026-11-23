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
#"""Inspect first few records from each Nemotron pretrain config."""

from datasets import load_dataset

HF_PRETRAIN_NAME = "nvidia/Nemotron-Pretraining-Specialized-v1.1"
PRETRAIN_CONFIGS = [
    "Nemotron-Pretraining-Formal-Logic",
    "Nemotron-Pretraining-Economics",
    "Nemotron-Pretraining-Multiple-Choice",
    "Nemotron-Pretraining-Unconditional-Algorithmic",
]

for cfg in PRETRAIN_CONFIGS:
    print(f"\n{'=' * 70}")
    print(f"CONFIG: {cfg}")
    print(f"{'=' * 70}")
    
    try:
        ds = load_dataset(HF_PRETRAIN_NAME, cfg, split="train", streaming=True)
        print(f"  Dataset type: {type(ds)}")
        print(f"  Column names: {ds.column_names}")
        
        # Get first 3 records
        for i, record in enumerate(ds):
            if i >= 3:
                break
            print(f"\n  --- Record {i} ---")
            for key, value in record.items():
                if key == "text":
                    text_preview = value[:200] if value else ""
                    print(f"    text ({len(value) if value else 0} chars): {text_preview}...")
                elif key == "license":
                    print(f"    license: {value}")
                elif key == "metadata":
                    meta_str = str(value)[:200] if value else ""
                    print(f"    metadata: {meta_str}...")
                elif key == "uuid":
                    print(f"    uuid: {value}")
                else:
                    print(f"    {key}: {value}")
                    
    except Exception as e:
        print(f"  ERROR loading {cfg}: {e}")
