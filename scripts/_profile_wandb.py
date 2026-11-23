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

# Initialize W&B in offline mode
import wandb
wandb.init(mode="offline", project="test", dir="/tmp/wandb_test")

# Profile 100 wandb.log calls
t0 = time.time()
for i in range(100):
    wandb.log({
        "loss": 10.0,
        "normalized_loss": 0.001,
        "lr": 0.0003,
        "tokens_seen": 409600,
        "step": i,
        "throughput_tok_s": 1500,
        "grad_norm": 1.0,
        "grad_overlap": 0.9,
        "elapsed_s": i * 0.6,
        "alpha": 0.5,
        "l3_mb": 100.0,
        "efficiency_ratio": 150.0,
        "pareto_throughput": 1500,
        "pareto_intelligence": 0.1,
        "pareto_memory_efficiency": 0.01,
        "pareto_compute_efficiency": 0.01,
        "pareto_tps_lps": 150.0,
    }, step=i)
t1 = time.time()
print(f"100 wandb.log calls: {(t1 - t0) * 1000:.1f}ms ({(t1 - t0) / 100 * 1000:.1f}ms each)")

wandb.finish()
