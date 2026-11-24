#!/usr/bin/env python3
"""Benchmark full_loss() forward + backward throughput.

Measures the latency of model.full_loss() + backward pass for SimCoTModel.
Tests different model sizes and sequence lengths.

Derived from scripts/_profile_full_loss.py (chunk-010.md).
"""

from __future__ import annotations

import argparse
import csv
import time
from pathlib import Path

import torch
import torch.nn as nn

from ...config import ModelConfig
from ...data.dataset import TokenizedDataset
from ...model.simcot_model import SimCoTModel
from ...model.swa import swa_mask

OUTPUT_DIR = Path(__file__).parents[3] / "bench" / "output"

# Configurations to test
CONFIGS = [
    {"d": 128, "l": 3, "w": 64, "T": 256, "warmup": 5, "iters": 20},
    {"d": 128, "l": 3, "w": 64, "T": 4096, "warmup": 5, "iters": 20},
    {"d": 128, "l": 3, "w": 64, "T": 8192, "warmup": 10, "iters": 30},
]


def _build_model(cfg: ModelConfig, mask: torch.Tensor) -> SimCoTModel:
    """Build a SimCoTModel with the given config."""
    # SimCoTModel takes (cfg, n_layers, d_mem) — mask is used separately
    model = SimCoTModel(cfg, n_layers=cfg.n_layers)
    return model


def _bench_full_loss(
    model: SimCoTModel,
    mask: torch.Tensor,
    T: int,
    warmup: int,
    iters: int,
) -> dict:
    """Benchmark full_loss() forward + backward throughput."""
    model.train()
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-4)
    B = 4

    # Create dummy data on correct device
    device = next(model.parameters()).device
    idx = torch.randint(0, model.c.vocab_size, (B, T), device=device)
    tgt = torch.randint(0, model.c.vocab_size, (B, T), device=device)

    # Warmup
    for _ in range(warmup):
        _ = model.full_loss(idx, tgt, mask)
        optimizer.zero_grad()
        model.full_loss(idx, tgt, mask).backward()

    # Measurement
    times: list[float] = []
    losses: list[float] = []
    for _ in range(iters):
        t0 = time.perf_counter()
        loss = model.full_loss(idx, tgt, mask)
        t_fwd = time.perf_counter()
        optimizer.zero_grad()
        loss.backward()
        t_bwd = time.perf_counter()
        optimizer.step()
        t1 = time.perf_counter()

        times.append((t1 - t0) * 1000)  # total ms
        losses.append(loss.item())

    times.sort()
    n = len(times)
    tok_s = (B * T) / (sum(times) / n / 1000)
    return {
        "mean_ms": sum(times) / n,
        "min_ms": times[0],
        "max_ms": times[-1],
        "p95_ms": times[int(n * 0.95)],
        "total_ms": sum(times),
        "avg_loss": sum(losses) / len(losses),
        "tok_s": tok_s,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="full_loss() forward+backward benchmark")
    p.add_argument("--dry-run", action="store_true", help="Skip actual benchmarking")
    p.add_argument("--output-dir", default=str(OUTPUT_DIR), help="Output directory for CSV")
    args = p.parse_args()

    results: list[dict] = []

    for cfg in CONFIGS:
        d, l, w, T = cfg["d"], cfg["l"], cfg["w"], cfg["T"]
        warmup = cfg["warmup"]
        iters = cfg["iters"]
        print(f"Config d={d} l={l} w={w} T={T} warmup={warmup} iters={iters}")

        if args.dry_run:
            results.append({
                "d_model": d,
                "n_layers": l,
                "window": w,
                "T": T,
                "warmup": warmup,
                "iters": iters,
                "status": "dry_run",
            })
            continue

        # Build model config
        model_cfg = ModelConfig(
            d_model=d,
            n_layers=l,
            d_ff=d * 4,
            window=w,
            q_heads=2,
            kv_heads=1,
            vocab_size=16384,
            readout="tied",
            act="relu2",
        )
        mask = swa_mask(model_cfg, dtype=torch.float32)
        model = _build_model(model_cfg, mask)
        params = sum(p.numel() for p in model.parameters())

        # Benchmark
        stats = _bench_full_loss(model, mask, T, warmup, iters)
        results.append({
            "d_model": d,
            "n_layers": l,
            "window": w,
            "T": T,
            "warmup": warmup,
            "iters": iters,
            "params": params,
            "mean_ms": stats["mean_ms"],
            "min_ms": stats["min_ms"],
            "max_ms": stats["max_ms"],
            "p95_ms": stats["p95_ms"],
            "avg_loss": stats["avg_loss"],
            "tok_s": stats["tok_s"],
            "status": "pass",
        })
        print(f"  mean={stats['mean_ms']:.1f}ms tok_s={stats['tok_s']:.0f} loss={stats['avg_loss']:.4f}")

    # Write CSV
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / "bench_latency_profile.csv"
    valid = [r for r in results if r.get("status") != "dry_run"]
    if valid:
        fieldnames = sorted(valid[0].keys())
        with open(csv_path, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(results)
        print(f"\nResults written to {csv_path}")
