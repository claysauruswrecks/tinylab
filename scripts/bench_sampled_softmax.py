#!/usr/bin/env python3
# ============================================================================
# ARCHIVED — mark for archival
# ============================================================================
# This file is marked for archival in the tinylab cleanup (2026-11-23).
# It is dead weight: superseded by the modern training pipeline
# (``python -m tinylab.train``) and the golden on-ramps
# (``make train-composition-ramp`` / ``make bench-composition-*``).
#
# Reason: Standalone bench/profiling script that predates the unified benchmark
# harness (tinylab/bench/runners/ and tinylab/bench/suites/). Not used by the
# golden on-ramp pipeline.
#
# Future integration plan: If any functionality is reusable, migrate it into
# a bench suite under tinylab/bench/suites/ or tinylab/bench/utils/.
# ============================================================================
#"""Benchmark: sampled softmax vs adaptive softmax vs baseline.

Measures steady-state throughput for different AMX feature combinations.
Uses torch.optim.SGD for proper graph management (avoids pre-existing
adaptive softmax double-backward bug in bench context).
"""
import time

import torch
from tinylab.config import ModelConfig
from tinylab.model.composition_model import CompositionModel


def bench(model, B, T, steps=20):
    """Measure throughput in tok/s for `steps` forward+backward passes."""
    mask = torch.tril(torch.ones(T, T)).unsqueeze(0).unsqueeze(0)
    optimizer = torch.optim.SGD(model.parameters(), lr=0.001)
    # Warmup
    for _ in range(5):
        idx = torch.randint(0, model.c.vocab_size, (B, T))
        loss = model.full_loss(idx, idx, mask)
        loss.backward()
        optimizer.step()
        optimizer.zero_grad()
    # Measure
    t0 = time.perf_counter()
    for _ in range(steps):
        idx = torch.randint(0, model.c.vocab_size, (B, T))
        loss = model.full_loss(idx, idx, mask)
        loss.backward()
        optimizer.step()
        optimizer.zero_grad()
    t1 = time.perf_counter()
    elapsed = t1 - t0
    tok_s = (B * T * steps) / elapsed
    return tok_s, elapsed / steps


def main():
    B, T = 1, 8192

    # Baseline: tied CE
    c0 = ModelConfig(
        d_model=128, n_layers=3, vocab_size=16384, window=128,
        layer_types=("swa", "swa", "swa"),
    )
    m0 = CompositionModel(c0, n_rounds=3, n_experts=3)
    tok_s0, _ = bench(m0, B, T)
    print(f"Baseline (tied CE):           {tok_s0:,.0f} tok/s")

    # Adaptive softmax (no sampling)
    c1 = ModelConfig(
        d_model=128, n_layers=3, vocab_size=16384, window=128,
        layer_types=("swa", "swa", "swa"), adaptive_softmax=True,
    )
    m1 = CompositionModel(c1, n_rounds=3, n_experts=3, sample_softmax=False)
    tok_s1, _ = bench(m1, B, T)
    print(f"+ adaptive_softmax:           {tok_s1:,.0f} tok/s ({tok_s1/tok_s0*100:0.0f}%)")

    # Adaptive softmax + sampled softmax (128 negatives)
    c2 = ModelConfig(
        d_model=128, n_layers=3, vocab_size=16384, window=128,
        layer_types=("swa", "swa", "swa"), adaptive_softmax=True,
    )
    m2 = CompositionModel(c2, n_rounds=3, n_experts=3, sample_softmax=True, n_negatives=128)
    tok_s2, _ = bench(m2, B, T)
    print(f"+ adaptive + sampled(128):    {tok_s2:,.0f} tok/s ({tok_s2/tok_s0*100:0.0f}%)")

    # Adaptive softmax + sampled softmax (32 negatives)
    c3 = ModelConfig(
        d_model=128, n_layers=3, vocab_size=16384, window=128,
        layer_types=("swa", "swa", "swa"), adaptive_softmax=True,
    )
    m3 = CompositionModel(c3, n_rounds=3, n_experts=3, sample_softmax=True, n_negatives=32)
    tok_s3, _ = bench(m3, B, T)
    print(f"+ adaptive + sampled(32):     {tok_s3:,.0f} tok/s ({tok_s3/tok_s0*100:0.0f}%)")

    print(f"\nTarget: >20,000 tok/s")
    for name, ts in [("Baseline", tok_s0), ("+ adaptive", tok_s1), ("+ sampled(128)", tok_s2), ("+ sampled(32)", tok_s3)]:
        mark = "PASS" if ts > 20000 else "FAIL"
        print(f"  {name}: {ts:,.0f} tok/s [{mark}]")


if __name__ == "__main__":
    main()
