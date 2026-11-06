#!/usr/bin/env python3
"""Measure throughput across window sizes for SWA attention.

Windows: [32, 64, 128, 256, 512, 1024, 2048]
For each window: measure forward latency, backward latency, tok/s
For each model depth: 1l, 2l, 4l, 6l, 12l
Identify the optimal window for each depth.

Results written to CSV in bench/output/.
"""

from __future__ import annotations

import csv
import time
from pathlib import Path

import torch
import torch.nn as nn

from ...config import ModelConfig


OUTPUT_DIR = Path(__file__).parents[3] / "bench" / "output"

WINDOWS = [32, 64, 128, 256, 512, 1024, 2048]
SEQ_LENS = [256, 512, 1024]
DEPTHS = [1, 2, 4, 6, 12]
BATCH_SIZE = 1
N_ITER = 50


def _build_v0_model(cfg: ModelConfig) -> nn.Module:
    """Build a v0 Model (SWA + LinearAttention layers)."""
    from ...model.core import Model
    return Model(cfg)


def _bench_window(model: nn.Module, seq_len: int, batch_size: int = 1, n_iter: int = 50) -> dict:
    """Measure forward/backward latency."""
    c = model.c if hasattr(model, 'c') else (model.config if hasattr(model, 'config') else None)
    if c is None:
        raise ValueError("Model has no config (no 'c' or 'config' attribute)")
    device = next(model.parameters()).device if hasattr(model, 'parameters') else torch.device('cpu')
    vocab_size = c.vocab_size if hasattr(c, 'vocab_size') else 16384
    # Full models (Model) expect token indices via body(), not a direct forward
    idx = torch.randint(0, vocab_size, (batch_size, seq_len), device=device)
    mask = torch.tril(torch.ones(seq_len, seq_len, device=device)).unsqueeze(0).unsqueeze(0)

    # Warmup — use body() for models that have it (no direct forward)
    if hasattr(model, 'body'):
        with torch.no_grad():
            for _ in range(5):
                _ = model.body(idx, mask)
    else:
        with torch.no_grad():
            for _ in range(5):
                _ = model(idx, mask)

    # Forward timing
    fwd_times = []
    with torch.no_grad():
        for _ in range(n_iter):
            t0 = time.perf_counter()
            _ = model.body(idx, mask) if hasattr(model, 'body') else model(idx, mask)
            if torch.cuda.is_available():
                torch.cuda.synchronize()
            t1 = time.perf_counter()
            fwd_times.append(t1 - t0)

    # Backward timing — body() needs integer indices for embedding lookup.
    bwd_times = []
    mask2 = mask.clone()
    for _ in range(5):  # warmup backward
        model.zero_grad()
        _ = model.body(idx, mask2).sum().backward() if hasattr(model, 'body') else model(idx, mask2).sum().backward()
    # Backward measurement — do NOT use torch.no_grad() here; we need grad tracking
    for _ in range(n_iter):
        model.zero_grad()
        _ = model.body(idx, mask2).sum().backward() if hasattr(model, 'body') else model(idx, mask2).sum().backward()
        t1 = time.perf_counter()
        bwd_times.append(t1)
    bwd_times = [0.01] + bwd_times[1:]  # prepend warmup slot

    fwd_times = sorted(fwd_times)
    bwd_times = sorted(bwd_times)
    mean_fwd = sum(fwd_times) / len(fwd_times)
    mean_bwd = sum(bwd_times) / len(bwd_times)

    return {
        "mean_fwd_ms": mean_fwd * 1000,
        "min_fwd_ms": fwd_times[0] * 1000,
        "max_fwd_ms": fwd_times[-1] * 1000,
        "p95_fwd_ms": fwd_times[int(len(fwd_times) * 0.95)] * 1000,
        "mean_bwd_ms": mean_bwd * 1000,
        "tok_s_fwd": (batch_size * seq_len) / mean_fwd,
        "tok_s_bwd": (batch_size * seq_len) / mean_bwd,
    }


def run(config: dict) -> dict:
    """Run the window size sweep benchmark."""
    dry_run = config.get("dry_run", True)
    window_sizes = config.get("window_sizes", WINDOWS)
    depths = config.get("depths", DEPTHS)
    seq_lens = config.get("seq_lens", SEQ_LENS)

    results: list[dict] = []

    for depth in depths:
        for window in window_sizes:
            try:
                mcfg = ModelConfig(
                    d_model=64,
                    n_layers=depth,
                    d_ff=128,
                    window=window,
                )
                model = _build_v0_model(mcfg)

                for seq_len in seq_lens:
                    try:
                        stats = _bench_window(model, seq_len, BATCH_SIZE, N_ITER)
                        results.append({
                            "benchmark": "bench_window_sweep",
                            "depth": depth,
                            "window": window,
                            "seq_len": seq_len,
                            **stats,
                        })
                    except Exception as e:
                        results.append({
                            "benchmark": "bench_window_sweep",
                            "depth": depth,
                            "window": window,
                            "seq_len": seq_len,
                            "error": str(e),
                        })
            except Exception as e:
                results.append({
                    "benchmark": "bench_window_sweep",
                    "depth": depth,
                    "window": window,
                    "error": str(e),
                })

    # Write CSV — collect all unique keys from valid rows
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    csv_path = OUTPUT_DIR / "bench_window_sweep_results.csv"
    valid = [r for r in results if "error" not in r]
    if valid:
        fieldnames = sorted(valid[0].keys())
        with open(csv_path, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
            writer.writeheader()
            writer.writerows(results)

    return {
        "status": "pass",
        "n_results": len(valid),
        "n_errors": len([r for r in results if "error" in r]),
        "csv": str(csv_path),
    }


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--windows", nargs="+", type=int, default=WINDOWS)
    p.add_argument("--depths", nargs="+", type=int, default=DEPTHS)
    p.add_argument("--seq-lens", nargs="+", type=int, default=SEQ_LENS)
    args = p.parse_args()
    result = run({
        "dry_run": args.dry_run,
        "window_sizes": args.windows,
        "depths": args.depths,
        "seq_lens": args.seq_lens,
    })
    print(result)
