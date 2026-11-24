"""Benchmark padding overhead: cost of _pad_to_fit on training throughput.

Run:
    python -m tinylab.bench.suites.bench_padding_overhead --steps 30

Derived from scripts/_profile_pad.py — measures the overhead of
actual _pad_to_fit() calls on input_ids, labels, and loss_mask.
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
from ...train.loop import _pad_to_fit


def bench_padding(model, dataset, steps: int) -> dict:
    """Benchmark batch creation with actual _pad_to_fit overhead.

    Returns:
        dict with timing stats for _pad_to_fit on input_ids, labels, loss_mask.
    """
    dl = create_dataloader(dataset)
    model_vocab_size = model.c.vocab_size

    t_start = time.perf_counter()
    step_count = 0
    pad_idx_times = []
    pad_lbl_times = []
    pad_mask_times = []
    clamp_times = []

    for batch in dl:
        if step_count >= steps:
            break

        inp = torch.clamp(batch["input_ids"], 0, model_vocab_size - 1)
        lbl = torch.clamp(batch["labels"], 0, model_vocab_size - 1)

        # Measure _pad_to_fit overhead for input_ids
        t_pad = time.perf_counter()
        idx_padded, _ = _pad_to_fit(inp, model)
        pad_idx_times.append(time.perf_counter() - t_pad)

        # Measure _pad_to_fit overhead for labels
        t_pad = time.perf_counter()
        lbl_padded, _ = _pad_to_fit(lbl, model)
        pad_lbl_times.append(time.perf_counter() - t_pad)

        # Measure _pad_to_fit overhead for loss_mask (if available)
        t_pad = time.perf_counter()
        if "loss_mask" in batch:
            mask_padded, _ = _pad_to_fit(batch["loss_mask"], model)
            pad_mask_times.append(time.perf_counter() - t_pad)
        else:
            pad_mask_times.append(0.0)

        # Measure simple clamp overhead for comparison
        t_clamp = time.perf_counter()
        _ = torch.clamp(inp, 0, model_vocab_size - 1)
        clamp_times.append(time.perf_counter() - t_clamp)

        step_count += 1

    elapsed = time.perf_counter() - t_start
    n = len(pad_idx_times)
    pad_mask_nonzero = [t for t in pad_mask_times if t > 0]
    n_mask = len(pad_mask_nonzero)
    return {
        "steps": step_count,
        "elapsed": elapsed,
        "avg_pad_idx_ms": sum(pad_idx_times) / n * 1000 if n else 0,
        "avg_pad_lbl_ms": sum(pad_lbl_times) / n * 1000 if n else 0,
        "avg_pad_mask_ms": sum(pad_mask_nonzero) / n_mask * 1000 if n_mask else 0,
        "avg_clamp_ms": sum(clamp_times) / n * 1000 if n else 0,
        "total_pad_ms": (sum(pad_idx_times) + sum(pad_lbl_times) + sum(pad_mask_nonzero)) * 1000,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--steps", type=int, default=30, help="Steps to benchmark")
    parser.add_argument("--seq-len", type=int, default=4096, help="Sequence length")
    parser.add_argument("--output-dir", default="bench", help="Output directory")
    args = parser.parse_args()

    # Build model
    print("Building model...")
    cfg = ModelConfig(
        d_model=256,
        n_layers=6,
        d_ff=640,
        layer_types=("lin", "swa", "swa", "lin", "swa", "lin"),
        q_heads=2,
        kv_heads=1,
        vocab_size=16384,
        readout="tied",
        act="relu2",
    )
    mask = swa_mask(cfg, dtype=torch.float32)
    model = Model(cfg)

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
    print(f"\n=== _pad_to_fit Overhead Benchmark ({args.steps} steps) ===")
    result = bench_padding(model, ds, args.steps)

    print(f"\n{'=' * 60}")
    print(f"  Avg _pad_to_fit (idx):  {result['avg_pad_idx_ms']:.3f} ms")
    print(f"  Avg _pad_to_fit (lbl):  {result['avg_pad_lbl_ms']:.3f} ms")
    print(f"  Avg _pad_to_fit (mask): {result['avg_pad_mask_ms']:.3f} ms")
    print(f"  Avg clamp (comparison): {result['avg_clamp_ms']:.3f} ms")
    print(f"  Total pad time:         {result['total_pad_ms']:.1f} ms")
    print(f"{'=' * 60}")

    # Write CSV
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    csv_path = out / "bench_padding_overhead_results.csv"
    with open(csv_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["seq_len", "steps", "avg_pad_idx_ms", "avg_pad_lbl_ms",
                         "avg_pad_mask_ms", "avg_clamp_ms", "total_pad_ms"])
        writer.writerow([args.seq_len, result["steps"],
                         f"{result['avg_pad_idx_ms']:.3f}", f"{result['avg_pad_lbl_ms']:.3f}",
                         f"{result['avg_pad_mask_ms']:.3f}", f"{result['avg_clamp_ms']:.3f}",
                         f"{result['total_pad_ms']:.1f}"])
    print(f"\nResults written to {csv_path}")


if __name__ == "__main__":
    main()
