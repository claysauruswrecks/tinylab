#!/usr/bin/env python3
"""Benchmark torch.compile impact on CompositionModel loss paths.

Measures forward pass latency with torch.compile vs without for CompositionModel.
Tests 9 configurations covering compiled vs non-compiled, with/without loss_mask,
and 3 torch.compile modes.

Derived from scripts/bench_composition_compile.py (chunk-003.md).
"""

from __future__ import annotations

import argparse
import csv
import time
from pathlib import Path

import torch

from ...config import ModelConfig
from ...model.composition_model import CompositionModel
from ..utils.timing import bench_timing

OUTPUT_DIR = Path(__file__).parents[3] / "bench" / "output"

# 9-configuration test matrix from chunk-003
TEST_CONFIGS = [
    {"name": "non_compiled_no_mask", "compiled": False, "mode": None, "use_mask": False, "imitation": False},
    {"name": "non_compiled_with_mask", "compiled": False, "mode": None, "use_mask": True, "imitation": False},
    {"name": "compiled_default_no_mask", "compiled": True, "mode": "default", "use_mask": False, "imitation": False},
    {"name": "compiled_default_with_mask", "compiled": True, "mode": "default", "use_mask": True, "imitation": False},
    {"name": "compiled_reduce_overhead_no_mask", "compiled": True, "mode": "reduce-overhead", "use_mask": False, "imitation": False},
    {"name": "compiled_reduce_overhead_with_mask", "compiled": True, "mode": "reduce-overhead", "use_mask": True, "imitation": False},
    {"name": "compiled_max_autotune_no_mask", "compiled": True, "mode": "max-autotune", "use_mask": False, "imitation": False},
    {"name": "compiled_max_autotune_with_mask", "compiled": True, "mode": "max-autotune", "use_mask": True, "imitation": False},
    {"name": "imitation_loss", "compiled": True, "mode": "max-autotune", "use_mask": True, "imitation": True},
]

# Model config from chunk-003: train-composition-ramp
MODEL_CONFIG = {
    "d_model": 256,
    "n_layers": 3,
    "n_rounds": 3,
    "n_experts": 3,
    "q_heads": 4,
    "d_head": 32,
    "kv_heads": 1,
    "window": 128,
    "d_state": 32,
    "d_ff": 1024,
    "vocab_size": 16384,
    "adaptive_softmax": True,
}


def _build_model(cfg: dict) -> CompositionModel:
    """Build a CompositionModel with the given config."""
    c = ModelConfig(**cfg)
    m = CompositionModel(c)
    return m


def _bench_loss(model: CompositionModel, x: torch.Tensor, tgt: torch.Tensor, mask: torch.Tensor, use_mask: bool, warmup: int, iters: int) -> dict:
    """Benchmark loss throughput."""
    B, T = x.shape

    if use_mask:
        loss_fn = lambda: model.compiled_loss(x, tgt, mask) if model.compiled_loss else model.full_loss(x, tgt, mask)
    else:
        loss_fn = lambda: model.compiled_loss(x, tgt, torch.ones_like(mask)) if model.compiled_loss else model.full_loss(x, tgt, mask)

    stats = bench_timing(loss_fn, warmup=warmup, iters=iters)
    tok_s = (B * T) / (stats["mean_ms"] / 1000)
    return {**stats, "tok_s": tok_s}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Compile comparison benchmark for CompositionModel")
    p.add_argument("--dry-run", action="store_true", help="Skip actual benchmarking")
    p.add_argument("--output-dir", default=str(OUTPUT_DIR), help="Output directory for CSV")
    args = p.parse_args()

    results: list[dict] = []

    for test_cfg in TEST_CONFIGS:
        name = test_cfg["name"]
        compiled = test_cfg["compiled"]
        mode = test_cfg["mode"]
        use_mask = test_cfg["use_mask"]
        imitation = test_cfg["imitation"]

        print(f"Config: {name} compiled={compiled} mode={mode} mask={use_mask} imitation={imitation}")

        if args.dry_run:
            results.append({
                "name": name,
                "compiled": compiled,
                "mode": mode,
                "use_mask": use_mask,
                "imitation": imitation,
                "status": "dry_run",
            })
            continue

        # Build model
        model_cfg = dict(MODEL_CONFIG)
        if imitation:
            model_cfg["imitation_lambda"] = 0.5
            model_cfg["imitation_use_hidden_mse"] = True

        model = _build_model(model_cfg)
        if compiled:
            model.enable_compile(mode=mode)

        print(f"  Params: {model.stored_params():,}")

        # Create test data
        x = torch.randint(0, 16384, (1, 255))
        tgt = torch.randint(0, 16384, (1, 255))
        mask = torch.ones(1, 255, dtype=torch.bool)

        # Benchmark
        stats = _bench_loss(model, x, tgt, mask, use_mask, warmup=3, iters=10)
        results.append({
            "name": name,
            "compiled": compiled,
            "mode": mode,
            "use_mask": use_mask,
            "imitation": imitation,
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
    csv_path = out_dir / "bench_compile_comparison.csv"
    valid = [r for r in results if r.get("status") != "dry_run"]
    if valid:
        fieldnames = sorted(valid[0].keys())
        with open(csv_path, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(results)
        print(f"\nResults written to {csv_path}")
