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

# Profile 100 print statements with flush=True
t0 = time.time()
for i in range(100):
    print(
        f"Step {i:>8d} | "
        f"Loss 10.0000 (1.000 norm) | "
        f"LR 3.000000e-04 | "
        f"Toks {i * 4096:>12d} | "
        f"1500 tok/s | "
        f"Gnorm 1.0000 | "
        f"Elapsed {i * 0.6:.0f}s",
        flush=True,
    )
t1 = time.time()
print(f"100 print calls: {(t1 - t0) / 100 * 1000:.1f}ms each")
