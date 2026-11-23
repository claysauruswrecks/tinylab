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
#"""Inspect first few records from Nemotron SFT datasets."""

from datasets import load_dataset

# SFT Math
print("=" * 70)
print("NEMOTRON SFT MATH — FIRST 3 RECORDS")
print("=" * 70)

try:
    ds = load_dataset("nvidia/Nemotron-SFT-Math-v4", split="train", streaming=True)
    print(f"  Dataset type: {type(ds)}")
    print(f"  Column names: {ds.column_names}")
    
    for i, record in enumerate(ds):
        if i >= 3:
            break
        print(f"\n  --- Record {i} ---")
        for key, value in record.items():
            if key == "messages":
                # Show first message
                if value and len(value) > 0:
                    first_msg = value[0]
                    msg_text = first_msg.get("content", "")[:200] if first_msg else ""
                    msg_role = first_msg.get("role", "") if first_msg else ""
                    print(f"    messages ({len(value)} total): role={msg_role}, content={msg_text}...")
                else:
                    print(f"    messages: empty")
            elif key == "metadata":
                meta_str = str(value)[:200] if value else ""
                print(f"    metadata: {meta_str}...")
            elif key == "uuid":
                print(f"    uuid: {value}")
            else:
                val_str = str(value)[:200] if value else ""
                print(f"    {key}: {val_str}")
                
except Exception as e:
    print(f"  ERROR loading SFT-Math: {e}")

# OpenCodeReasoning
print(f"\n{'=' * 70}")
print("OPENCODEREASONING — FIRST 3 RECORDS")
print(f"{'=' * 70}")

try:
    ds = load_dataset("nvidia/OpenCodeReasoning", "split_0", split="train", streaming=True)
    print(f"  Dataset type: {type(ds)}")
    print(f"  Column names: {ds.column_names}")
    
    for i, record in enumerate(ds):
        if i >= 3:
            break
        print(f"\n  --- Record {i} ---")
        for key, value in record.items():
            if key == "input":
                print(f"    input ({len(value) if value else 0} chars): {value[:200] if value else ''}...")
            elif key == "output":
                print(f"    output ({len(value) if value else 0} chars): {value[:200] if value else ''}...")
            elif key == "metadata":
                meta_str = str(value)[:200] if value else ""
                print(f"    metadata: {meta_str}...")
            elif key == "uuid":
                print(f"    uuid: {value}")
            else:
                val_str = str(value)[:200] if value else ""
                print(f"    {key}: {val_str}")
                
except Exception as e:
    print(f"  ERROR loading OpenCodeReasoning: {e}")
