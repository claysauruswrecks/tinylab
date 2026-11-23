"""Benchmark dataloader batch creation overhead.

Run:
    python -m tinylab.bench.suites.bench_dataloader --steps 50

Derived from scripts/_profile_create_training_batch.py.
Measures overhead of batch creation (collation, tensor conversion).
"""

from __future__ import annotations

import argparse
import csv
import time
from pathlib import Path

import torch

from ...config import ModelConfig
from ...data.dataset import TokenizedDataset, create_dataloader


def bench_dataloader(dataset, steps: int) -> dict:
    """Benchmark dataloader batch creation overhead.

    Returns:
        dict with batch creation timing stats.
    """
    dl = create_dataloader(dataset)

    t_start = time.perf_counter()
    step_count = 0
    batch_times = []
    tensor_times = []

    for batch in dl:
        if step_count >= steps:
            break

        # Batch creation (collation)
        t_batch = time.perf_counter()
        _ = batch["input_ids"]
        _ = batch["labels"]
        batch_time = time.perf_counter() - t_batch
        batch_times.append(batch_time)

        # Tensor operations
        t_tensor = time.perf_counter()
        _ = torch.clamp(batch["input_ids"], 0, 16383)
        _ = torch.clamp(batch["labels"], 0, 16383)
        tensor_time = time.perf_counter() - t_tensor
        tensor_times.append(tensor_time)

        step_count += 1

    elapsed = time.perf_counter() - t_start
    n = len(batch_times)
    return {
        "steps": step_count,
        "elapsed": elapsed,
        "avg_batch_ms": sum(batch_times) / n * 1000 if n else 0,
        "avg_tensor_ms": sum(tensor_times) / n * 1000 if n else 0,
        "batch_overhead_pct": sum(batch_times) / elapsed * 100 if elapsed > 0 else 0,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--steps", type=int, default=50, help="Steps to benchmark")
    parser.add_argument("--seq-len", type=int, default=4096, help="Sequence length")
    parser.add_argument("--batch-size", type=int, default=1, help="Batch size")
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
    print(f"\n=== Dataloader Benchmark ({args.steps} steps) ===")
    result = bench_dataloader(ds, args.steps)

    print(f"\n{'=' * 60}")
    print(f"  Avg batch time:   {result['avg_batch_ms']:.2f} ms")
    print(f"  Avg tensor time:  {result['avg_tensor_ms']:.2f} ms")
    print(f"  Batch overhead:   {result['batch_overhead_pct']:.1f}%")
    print(f"{'=' * 60}")

    # Write CSV
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    csv_path = out / "bench_dataloader_results.csv"
    with open(csv_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["seq_len", "batch_size", "steps", "avg_batch_ms", "avg_tensor_ms", "batch_overhead_pct"])
        writer.writerow([args.seq_len, args.batch_size, result["steps"],
                         f"{result['avg_batch_ms']:.2f}", f"{result['avg_tensor_ms']:.2f}",
                         f"{result['batch_overhead_pct']:.1f}"])
    print(f"\nResults written to {csv_path}")


if __name__ == "__main__":
    main()
