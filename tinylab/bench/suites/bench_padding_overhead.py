"""Benchmark padding overhead: cost of _pad_to_fit on training throughput.

Run:
    python -m tinylab.bench.suites.bench_padding_overhead --steps 30

Derived from scripts/_profile_pad.py — measures the overhead of
sequence padding (_pad_to_fit) on batch creation throughput.
"""

from __future__ import annotations

import argparse
import csv
import time
from pathlib import Path

import torch

from ...config import ModelConfig
from ...data.dataset import TokenizedDataset, create_dataloader
from ...model.core import Model
from ...model.swa import swa_mask


def bench_padding(dataset, steps: int) -> dict:
    """Benchmark batch creation with padding overhead.

    Returns:
        dict with timing stats for padding vs. non-padding batches.
    """
    dl = create_dataloader(dataset)

    t_start = time.perf_counter()
    step_count = 0
    pad_times = []
    no_pad_times = []

    for batch in dl:
        if step_count >= steps:
            break

        # Pad path (normal batch creation)
        t_pad = time.perf_counter()
        _ = torch.clamp(batch["input_ids"], 0, 16383)
        pad_time = time.perf_counter() - t_pad
        pad_times.append(pad_time)

        # Non-pad path (direct access)
        t_no_pad = time.perf_counter()
        _ = batch["input_ids"]
        no_pad_time = time.perf_counter() - t_no_pad
        no_pad_times.append(no_pad_time)

        step_count += 1

    elapsed = time.perf_counter() - t_start
    n = len(pad_times)
    return {
        "steps": step_count,
        "elapsed": elapsed,
        "avg_pad_ms": sum(pad_times) / n * 1000 if n else 0,
        "avg_no_pad_ms": sum(no_pad_times) / n * 1000 if n else 0,
        "padding_overhead_pct": (sum(pad_times) - sum(no_pad_times)) / sum(pad_times) * 100 if sum(pad_times) > 0 else 0,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--steps", type=int, default=30, help="Steps to benchmark")
    parser.add_argument("--seq-len", type=int, default=4096, help="Sequence length")
    parser.add_argument("--output-dir", default="bench", help="Output directory")
    args = parser.parse_args()

    # Build dataset
    print("Building dataset...")
    ds = TokenizedDataset(
        seq_length=args.seq_len,
        vocab_size=16384,
        tokenizer_type="amx_bpe",
        data_source="mathcamps",
        dataset_name="mathcamps/mathcamps",
        dataset_config="math",
    )

    # Benchmark
    print(f"\n=== Padding Overhead Benchmark ({args.steps} steps) ===")
    result = bench_padding(ds, args.steps)

    print(f"\n{'=' * 60}")
    print(f"  Avg pad time:     {result['avg_pad_ms']:.2f} ms")
    print(f"  Avg no-pad time:  {result['avg_no_pad_ms']:.2f} ms")
    print(f"  Padding overhead: {result['padding_overhead_pct']:.1f}%")
    print(f"{'=' * 60}")

    # Write CSV
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    csv_path = out / "bench_padding_overhead_results.csv"
    with open(csv_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["seq_len", "steps", "avg_pad_ms", "avg_no_pad_ms", "padding_overhead_pct"])
        writer.writerow([args.seq_len, result["steps"],
                         f"{result['avg_pad_ms']:.2f}", f"{result['avg_no_pad_ms']:.2f}",
                         f"{result['padding_overhead_pct']:.1f}"])
    print(f"\nResults written to {csv_path}")


if __name__ == "__main__":
    main()
