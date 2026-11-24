#!/usr/bin/env python3
"""Benchmark data loading throughput for TokenizedDataset.

Measures end-to-end data loading latency: parquet → dict → _format_lc_row() → tokenizer.
Tests different configurations:
1. B=1, T=256 (small batch)
2. B=4, T=4096 (medium batch)
3. B=4, T=8192 (large batch)

Also supports scaled throughput profiling (chunks 006, 007) for large-sample benchmarks.
"""

from __future__ import annotations

import argparse
import csv
import time
from pathlib import Path

import torch

from tinylab.data.dataset import TokenizedDataset
from tinylab.data.tokenizer import UnicodeTokenizer
from tinylab.bench.utils.timing import bench_timing

OUTPUT_DIR = Path(__file__).parents[3] / "bench" / "output"

# Default data file (HuggingFace snapshot)
DEFAULT_DATA_FILE = (
    "~/.cache/huggingface/hub/datasets--littlelearner--LittleCurriculum-Chat/"
    "snapshots/16eaf620a5aa6da48ec766a37f3538df4e884293/math.parquet"
)

# Configurations to test
CONFIGS = [
    {"B": 1, "T": 256, "warmup": 3, "iters": 10},
    {"B": 4, "T": 4096, "warmup": 5, "iters": 20},
    {"B": 4, "T": 8192, "warmup": 10, "iters": 30},
]

# Scaled throughput configs (chunks 006, 007)
SCALED_CONFIGS = [
    {"count": 100, "warmup": 10, "iters": 20},
    {"count": 1000, "warmup": 50, "iters": 100},
]


def _build_dataset(data_file: str, seq_length: int) -> TokenizedDataset:
    """Build a TokenizedDataset with the given configuration."""
    return TokenizedDataset(
        data_file=data_file,
        tokenizer_type="unicode",
        vocab_size=16384,
        seq_length=seq_length,
        data_source="hf",
    )


def _bench_data_loading(
    dataset: TokenizedDataset,
    tokenizer: UnicodeTokenizer,
    B: int,
    T: int,
    warmup: int,
    iters: int,
) -> dict:
    """Benchmark data loading throughput (combined measurement)."""
    # Warmup — iterate through some batches to cache parquet data
    count = 0
    for seq in dataset:
        _ = tokenizer(seq.tolist())
        count += 1
        if count >= warmup:
            break

    # Measurement — collect wall-clock deltas
    times: list[float] = []
    for _ in range(iters):
        t0 = time.perf_counter()
        # Get one sequence from the dataset
        seq = next(iter(dataset))
        _ = tokenizer(seq.tolist())
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)  # ms

    times.sort()
    n = len(times)
    tok_s = T / (sum(times) / n / 1000)  # tok/s = seq_length / mean_ms
    return {
        "mean_ms": sum(times) / n,
        "min_ms": times[0],
        "max_ms": times[-1],
        "p95_ms": times[int(n * 0.95)],
        "total_ms": sum(times),
        "tok_s": tok_s,
    }


def _bench_scaled_throughput(
    dataset: TokenizedDataset,
    tokenizer: UnicodeTokenizer,
    count: int,
    warmup: int,
    iters: int,
) -> dict:
    """Benchmark scaled throughput for large-sample profiling (chunks 006, 007).

    Measures total throughput across many samples to capture caching effects.
    """
    import sys
    # Warmup
    count = 0
    for seq in dataset:
        _ = tokenizer(seq.tolist())
        count += 1
        if count >= warmup:
            break

    # Measurement
    times: list[float] = []
    for _ in range(iters):
        t0 = time.perf_counter()
        processed = 0
        for seq in dataset:
            _ = tokenizer(seq.tolist())
            processed += 1
            if processed >= count:
                break
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)  # ms

    times.sort()
    n = len(times)
    # Throughput: tokens per second (count items × avg seq_length)
    avg_tok_s = sum(times) / n  # ms per batch
    tok_s = count / (avg_tok_s / 1000)  # tokens/s
    return {
        "mean_ms": sum(times) / n,
        "min_ms": times[0],
        "max_ms": times[-1],
        "p95_ms": times[int(n * 0.95)],
        "total_ms": sum(times),
        "tok_s": tok_s,
        "items_per_s": count / (sum(times) / n / 1000),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Data loading benchmark for TokenizedDataset")
    p.add_argument("--data-file", default=DEFAULT_DATA_FILE, help="Path to parquet file")
    p.add_argument("--dry-run", action="store_true", help="Skip actual benchmarking")
    p.add_argument("--output-dir", default=str(OUTPUT_DIR), help="Output directory for CSV")
    p.add_argument("--scaled", action="store_true", help="Use scaled throughput mode (chunks 006, 007)")
    args = p.parse_args()

    results: list[dict] = []

    if args.scaled:
        # Scaled throughput mode (chunks 006, 007)
        for cfg in SCALED_CONFIGS:
            count = cfg["count"]
            warmup = cfg["warmup"]
            iters = cfg["iters"]
            print(f"Config count={count} warmup={warmup} iters={iters}")

            if args.dry_run:
                results.append({
                    "count": count,
                    "warmup": warmup,
                    "iters": iters,
                    "status": "dry_run",
                })
                continue

            dataset = _build_dataset(args.data_file, 256)  # use default seq length
            tokenizer = UnicodeTokenizer(vocab_size=16384)

            stats = _bench_scaled_throughput(dataset, tokenizer, count, warmup, iters)
            results.append({
                "count": count,
                "warmup": warmup,
                "iters": iters,
                "mean_ms": stats["mean_ms"],
                "min_ms": stats["min_ms"],
                "max_ms": stats["max_ms"],
                "p95_ms": stats["p95_ms"],
                "tok_s": stats["tok_s"],
                "items_per_s": stats["items_per_s"],
                "status": "pass",
            })
            print(f"  mean={stats['mean_ms']:.1f}ms tok_s={stats['tok_s']:.0f} items/s={stats['items_per_s']:.1f}")
    else:
        # Standard configs
        for cfg in CONFIGS:
            B, T = cfg["B"], cfg["T"]
            warmup = cfg["warmup"]
            iters = cfg["iters"]
            print(f"Config B={B} T={T} warmup={warmup} iters={iters}")

            if args.dry_run:
                results.append({
                    "B": B,
                    "T": T,
                    "warmup": warmup,
                    "iters": iters,
                    "status": "dry_run",
                })
                continue

            # Build dataset
            dataset = _build_dataset(args.data_file, T)
            tokenizer = UnicodeTokenizer(vocab_size=16384)

            # Benchmark
            stats = _bench_data_loading(dataset, tokenizer, B, T, warmup, iters)
            results.append({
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
            print(f"  mean={stats['mean_ms']:.1f}ms tok_s={stats['tok_s']:.0f}")

    # Write CSV
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / "bench_data_loading.csv"
    valid = [r for r in results if r.get("status") != "dry_run"]
    if valid:
        fieldnames = sorted(valid[0].keys())
        with open(csv_path, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(results)
        print(f"\nResults written to {csv_path}")
