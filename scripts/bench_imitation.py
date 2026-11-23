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
##!/usr/bin/env python3
"""Quick throughput benchmark for imitation_loss variants.

Usage:
    uv run python scripts/bench_imitation.py [--batch 1] [--seq 256]
"""
from __future__ import annotations

import argparse
import time

import torch
from tinylab.config import Config, ModelConfig
from tinylab.train.models import build_model


def bench(model, idx, mask, loss_mask, use_imitation, use_hidden_mse, steps=50, imitation_lambda=0.1):
    """Run forward+backward for `steps` iterations and return avg tok/s."""
    # Warmup
    for _ in range(10):
        if use_imitation:
            loss = model.imitation_loss(
                idx, idx, mask, loss_mask=loss_mask,
                imitation_lambda=imitation_lambda, use_hidden_mse=use_hidden_mse
            )
        else:
            loss = model.loss(idx, idx, mask, loss_mask=loss_mask)
        loss.backward()

    # Measure
    torch.cuda.synchronize() if torch.cuda.is_available() else None
    t0 = time.perf_counter()
    for _ in range(steps):
        if use_imitation:
            loss = model.imitation_loss(
                idx, idx, mask, loss_mask=loss_mask,
                imitation_lambda=imitation_lambda, use_hidden_mse=use_hidden_mse
            )
        else:
            loss = model.loss(idx, idx, mask, loss_mask=loss_mask)
        loss.backward()
    torch.cuda.synchronize() if torch.cuda.is_available() else None
    t1 = time.perf_counter()

    elapsed = t1 - t0
    total_tokens = idx.numel() * steps
    return total_tokens / elapsed


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--batch", type=int, default=1)
    parser.add_argument("--seq", type=int, default=256)
    args = parser.parse_args()

    B, T = args.batch, args.seq
    torch.set_default_dtype(torch.float32)

    model_cfg = ModelConfig(
        type='composition', d_model=256, n_layers=3, n_rounds=3, n_experts=3,
        window=128, q_heads=2, d_head=128, kv_heads=2, d_state=32, d_ff=512,
        vocab_size=16384, rms_eps='1e-6', rope_base=10000.0, readout='tied',
        act='relu2', adaptive_softmax=False, route_stat='prefix',
        imitation_lambda=0.1, imitation_use_hidden_mse=False,
    )
    config = Config(model=model_cfg, compile=False)
    model = build_model(config, 'composition')
    model.train()

    idx = torch.randint(0, 16384, (B, T))
    mask = torch.ones(B, T, dtype=torch.bool)
    loss_mask = torch.ones(B, T, dtype=torch.bool)

    configs = [
        ("Baseline (no AMX)", False, False, 0.0),
        ("+ imitation (KL only)", True, False, 0.1),
        ("+ imitation (KL+MSE)", True, True, 0.1),
    ]

    print(f"\nBenchmark: B={B}, T={T}, window=128, no compile")
    print("=" * 70)

    for name, use_imit, use_mse, lam in configs:
        tokps = bench(model, idx, mask, loss_mask, use_imit, use_mse, steps=30, imitation_lambda=lam)
        print(f"  {name:35s}: {tokps:8.0f} tok/s")

    print("=" * 70)
    print()


if __name__ == "__main__":
    main()
