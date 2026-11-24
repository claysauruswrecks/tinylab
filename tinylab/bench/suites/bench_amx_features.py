#!/usr/bin/env python3
"""Benchmark AMX feature overhead for CompositionModel on CPU.

Measures throughput (tok/s) for each combination of AMX feature flags:
1. adaptive_softmax (factorized head)
2. route_stat (prefix vs windowed routing statistics)
3. imitation_lambda (DYSI-style imitation loss with KL divergence)
4. imitation_use_hidden_mse (hidden-state MSE for exposure bias correction)

Tests two batch/seq configurations:
- B=2, T=256 (compiled, 20 steps)
- B=4, T=8192 (compiled, 20-step warmup + 50-step steady-state)

Uses the ``bench_timing`` helper from ``tinylab.bench.utils.timing``.
"""

from __future__ import annotations

import csv
from pathlib import Path

import torch

from ...config import ModelConfig
from ...model.composition_model import CompositionModel
from ..utils.timing import bench_timing

OUTPUT_DIR = Path(__file__).parents[3] / "bench" / "output"

# Feature flags to sweep
FEATURE_FLAGS = [
    {"adaptive_softmax": False, "route_stat": False, "imitation_lambda": 0.0, "use_hidden_mse": False},
    {"adaptive_softmax": True, "route_stat": False, "imitation_lambda": 0.0, "use_hidden_mse": False},
    {"adaptive_softmax": True, "route_stat": True, "imitation_lambda": 0.0, "use_hidden_mse": False},
    {"adaptive_softmax": True, "route_stat": True, "imitation_lambda": 0.5, "use_hidden_mse": False},
    {"adaptive_softmax": True, "route_stat": True, "imitation_lambda": 0.5, "use_hidden_mse": True},
]

# Configurations to test
CONFIGS = [
    {"B": 2, "T": 256, "warmup": 3, "iters": 20},
    {"B": 4, "T": 8192, "warmup": 20, "iters": 50},
]


def _build_model(flags: dict) -> CompositionModel:
    """Build a CompositionModel with the given AMX feature flags."""
    c = ModelConfig(
        d_model=256,
        n_layers=3,
        n_rounds=3,
        n_experts=3,
        q_heads=4,
        d_head=32,
        kv_heads=1,
        window=256,
        d_state=32,
        d_ff=1024,
        vocab_size=16384,
        adaptive_softmax=flags["adaptive_softmax"],
        route_stat=flags["route_stat"],
        imitation_lambda=flags["imitation_lambda"],
        imitation_use_hidden_mse=flags["use_hidden_mse"],
    )
    m = CompositionModel(c)
    m.enable_compile(mode="max-autotune")
    return m


def _bench_full_loss(model: CompositionModel, x: torch.Tensor, tgt: torch.Tensor, warmup: int, iters: int) -> dict:
    """Benchmark full_loss throughput."""
    device = x.device
    mask = torch.ones(x.shape[0], x.shape[1], dtype=torch.bool, device=device)
    stats = bench_timing(
        lambda: model.compiled_loss(x, tgt, mask),
        warmup=warmup,
        iters=iters,
    )
    B, T = x.shape
    tok_s = (B * T) / (stats["mean_ms"] / 1000)
    return {**stats, "tok_s": tok_s}


if __name__ == "__main__":
    import argparse
    import time

    p = argparse.ArgumentParser(description="AMX feature benchmark for CompositionModel")
    p.add_argument("--dry-run", action="store_true", help="Skip actual benchmarking")
    p.add_argument("--output-dir", default=str(OUTPUT_DIR), help="Output directory for CSV")
    args = p.parse_args()

    results: list[dict] = []

    for flags in FEATURE_FLAGS:
        flag_name = "+".join(k for k, v in flags.items() if v) or "baseline"

        for cfg in CONFIGS:
            B, T = cfg["B"], cfg["T"]
            warmup = cfg["warmup"]
            iters = cfg["iters"]
            print(f"Config {flag_name} B={B} T={T} warmup={warmup} iters={iters}")

            if args.dry_run:
                results.append({
                    "flags": flag_name,
                    "B": B,
                    "T": T,
                    "warmup": warmup,
                    "iters": iters,
                    "status": "dry_run",
                })
                continue

            model = _build_model(flags)
            print(f"  Params: {model.stored_params():,}")

            # Create test data
            x = torch.randint(0, 16384, (B, T))
            tgt = torch.randint(0, 16384, (B, T))

            # Benchmark
            stats = _bench_full_loss(model, x, tgt, warmup, iters)
            results.append({
                "flags": flag_name,
                "B": B,
                "T": T,
                "warmup": warmup,
                "iters": iters,
                "mean_ms": stats["mean_ms"],
                "min_ms": stats["min_ms"],
                "max_ms": stats["max_ms"],
                "p95_ms": stats["p95_ms"],
                "tok_s": stats["tok_s"],
                "status": "pass",
            })
            print(f"    mean={stats['mean_ms']:.1f}ms tok_s={stats['tok_s']:.0f}")

    # Write CSV
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / "bench_amx_features.csv"
    valid = [r for r in results if r.get("status") != "dry_run"]
    if valid:
        fieldnames = sorted(valid[0].keys())
        with open(csv_path, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(results)
        print(f"\nResults written to {csv_path}")
