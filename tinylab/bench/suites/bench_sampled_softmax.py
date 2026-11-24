#!/usr/bin/env python3
"""Benchmark sampled softmax vs adaptive softmax vs baseline for CompositionModel.

Measures steady-state throughput (tok/s) for:
1. Baseline (tied CE) — standard cross-entropy with tied embeddings
2. + adaptive_softmax — factorized head (no sampling)
3. + adaptive + sampled(128) — adaptive softmax with 128 negative samples
4. + adaptive + sampled(32) — adaptive softmax with 32 negative samples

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

# Sampled softmax flags to sweep
SOFTMAX_FLAGS = [
    {"adaptive_softmax": False, "sample_softmax": False, "n_negatives": 0},
    {"adaptive_softmax": True, "sample_softmax": False, "n_negatives": 0},
    {"adaptive_softmax": True, "sample_softmax": True, "n_negatives": 128},
    {"adaptive_softmax": True, "sample_softmax": True, "n_negatives": 32},
]

# Configurations to test
CONFIGS = [
    {"B": 1, "T": 8192, "warmup": 10, "iters": 30},
]


def _build_model(flags: dict) -> CompositionModel:
    """Build a CompositionModel with the given softmax flags."""
    c = ModelConfig(
        d_model=128,
        n_layers=3,
        n_rounds=3,
        n_experts=3,
        q_heads=2,
        d_head=64,
        kv_heads=1,
        window=128,
        d_state=32,
        d_ff=512,
        vocab_size=16384,
        adaptive_softmax=flags["adaptive_softmax"],
        adaptive_softmax_sample_softmax=flags["sample_softmax"],
        n_negatives=flags["n_negatives"],
    )
    m = CompositionModel(c)
    m.enable_compile(mode="max-autotune")
    return m


def _bench_full_loss(
    model: CompositionModel,
    x: torch.Tensor,
    tgt: torch.Tensor,
    mask: torch.Tensor,
    warmup: int,
    iters: int,
) -> dict:
    """Benchmark full_loss throughput."""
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

    p = argparse.ArgumentParser(description="Sampled softmax benchmark for CompositionModel")
    p.add_argument("--dry-run", action="store_true", help="Skip actual benchmarking")
    p.add_argument("--output-dir", default=str(OUTPUT_DIR), help="Output directory for CSV")
    args = p.parse_args()

    results: list[dict] = []

    for flags in SOFTMAX_FLAGS:
        flag_name = "+".join(f"{k}={v}" for k, v in flags.items() if v) or "baseline"
        print(f"Building model with flags: {flag_name}")
        model = _build_model(flags)
        print(f"  Params: {model.stored_params():,}")

        for cfg in CONFIGS:
            B, T = cfg["B"], cfg["T"]
            warmup = cfg["warmup"]
            iters = cfg["iters"]
            print(f"  Config B={B} T={T} warmup={warmup} iters={iters}")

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

            # Create test data
            x = torch.randint(0, 16384, (B, T))
            tgt = torch.randint(0, 16384, (B, T))
            mask = torch.ones(B, T, dtype=torch.bool)

            # Benchmark
            stats = _bench_full_loss(model, x, tgt, mask, warmup, iters)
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
    csv_path = out_dir / "bench_sampled_softmax.csv"
    valid = [r for r in results if r.get("status") != "dry_run"]
    if valid:
        fieldnames = sorted(valid[0].keys())
        with open(csv_path, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(results)
        print(f"\nResults written to {csv_path}")
