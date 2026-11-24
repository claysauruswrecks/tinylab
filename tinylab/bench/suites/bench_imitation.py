#!/usr/bin/env python3
"""Benchmark imitation loss variants for CompositionModel on CPU.

Measures throughput (tok/s) for each combination of imitation loss flags:
1. Baseline (no AMX) — standard cross-entropy loss
2. + imitation (KL only) — imitation loss with KL divergence
3. + imitation (KL+MSE) — imitation loss with KL divergence + hidden-state MSE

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

# Imitation loss flags to sweep
IMITATION_FLAGS = [
    {"adaptive_softmax": False, "route_stat": "none", "imitation_lambda": 0.0, "use_hidden_mse": False},
    {"adaptive_softmax": False, "route_stat": "none", "imitation_lambda": 0.1, "use_hidden_mse": False},
    {"adaptive_softmax": False, "route_stat": "none", "imitation_lambda": 0.1, "use_hidden_mse": True},
]

# Configurations to test
CONFIGS = [
    {"B": 1, "T": 256, "warmup": 10, "iters": 30},
    {"B": 2, "T": 256, "warmup": 10, "iters": 30},
]


def _build_model(flags: dict) -> CompositionModel:
    """Build a CompositionModel with the given feature flags."""
    c = ModelConfig(
        d_model=256,
        n_layers=3,
        n_rounds=3,
        n_experts=3,
        q_heads=4,
        d_head=32,
        kv_heads=1,
        window=128,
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

    p = argparse.ArgumentParser(description="Imitation loss benchmark for CompositionModel")
    p.add_argument("--dry-run", action="store_true", help="Skip actual benchmarking")
    p.add_argument("--output-dir", default=str(OUTPUT_DIR), help="Output directory for CSV")
    args = p.parse_args()

    results: list[dict] = []

    for flags in IMITATION_FLAGS:
        flag_name = "+".join(k for k, v in flags.items() if v) or "baseline"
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
    csv_path = out_dir / "bench_imitation.csv"
    valid = [r for r in results if r.get("status") != "dry_run"]
    if valid:
        fieldnames = sorted(valid[0].keys())
        with open(csv_path, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(results)
        print(f"\nResults written to {csv_path}")
