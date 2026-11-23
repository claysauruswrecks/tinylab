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

from tinylab.data.tokenizer import make_tokenizer

tokenizer = make_tokenizer("unicode", vocab_size=16384)

# Profile 100 tokenizer calls with 8 texts of 4096 tokens each
texts = ["This is a test sentence. " * 100] * 8

t0 = time.time()
for i in range(100):
    encoded = tokenizer(
        texts,
        truncation=False,
        padding=False,
        return_tensors=None,
    )
t1 = time.time()
print(f"100 tokenizer calls: {(t1 - t0) / 100 * 1000:.1f}ms each")
