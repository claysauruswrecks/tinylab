"""Benchmark inference latency: snapshot-based forward pass timing.

Run:
    python -m tinylab.bench.suites.bench_inference_latency --steps 50

Derived from scripts/_profile_snapshot.py — measures inference latency
using snapshot forward passes (no backward, no optimizer).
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
from ...train.snapshot import full_io_snapshot


def bench_inference(model, mask, dataset, steps: int) -> dict:
    """Run inference-only forward passes and measure latency.

    Returns:
        dict with latency stats.
    """
    model.eval()
    dl = create_dataloader(dataset)
    model_vocab_size = model.c.vocab_size

    t_start = time.perf_counter()
    step_count = 0
    latencies = []

    with torch.no_grad():
        for batch in dl:
            if step_count >= steps:
                break
            inp = torch.clamp(batch["input_ids"], 0, model_vocab_size - 1)

            t_fwd = time.perf_counter()
            hidden = model.body(inp, mask)
            logits = model.tied_logits(hidden)
            latency = time.perf_counter() - t_fwd
            latencies.append(latency)

            step_count += 1

    elapsed = time.perf_counter() - t_start
    n = len(latencies)
    return {
        "steps": step_count,
        "elapsed": elapsed,
        "avg_latency_ms": sum(latencies) / n * 1000 if n else 0,
        "p50_latency_ms": sorted(latencies)[n // 2] * 1000 if n else 0,
        "p99_latency_ms": sorted(latencies)[int(n * 0.99)] * 1000 if n else 0,
        "throughput_tok_per_sec": sum(l.size(1) for l in [torch.clamp(
            next(iter(create_dataloader(dataset)))["input_ids"]
        ) for _ in [0]]) / elapsed if elapsed > 0 else 0,
    }


def bench_full_io_snapshot(model, dataset, calls: int) -> dict:
    """Benchmark full_io_snapshot() latency.

    Runs `calls` full I/O snapshot calls (forward pass + top-k predictions
    + loss) and measures prompt processing latency.

    Returns:
        dict with latency stats.
    """
    dl = create_dataloader(dataset)
    batch = next(iter(dl))
    input_ids = batch["input_ids"]
    target_ids = batch["labels"]

    latencies = []
    t_start = time.perf_counter()
    for _ in range(calls):
        result = full_io_snapshot(
            model,
            input_ids,
            target_ids,
            tokenizer=None,
            device="cpu",
            tokenizer_type="unicode",
            return_latency=True,
        )
        if isinstance(result, tuple):
            _, prompt_latency = result[1], result[1]  # result = (text, prompt_latency, ...)
        else:
            prompt_latency = 0.0
        latencies.append(prompt_latency)

    elapsed = time.perf_counter() - t_start
    n = len(latencies)
    return {
        "calls": n,
        "elapsed": elapsed,
        "avg_latency_s": sum(latencies) / n if n else 0,
        "p50_latency_s": sorted(latencies)[n // 2] if n else 0,
        "p99_latency_s": sorted(latencies)[int(n * 0.99)] if n else 0,
        "throughput_calls_per_sec": n / elapsed if elapsed > 0 else 0,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--steps", type=int, default=50, help="Steps to benchmark")
    parser.add_argument("--snapshot-calls", type=int, default=0, help="Run full_io_snapshot benchmark (0=skip)")
    parser.add_argument("--seq-len", type=int, default=1024, help="Sequence length")
    parser.add_argument("--d-model", type=int, default=256, help="Model hidden dim")
    parser.add_argument("--n-layers", type=int, default=6, help="Number of layers")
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

    # Build model
    print("Building model...")
    cfg = ModelConfig(
        d_model=args.d_model,
        n_layers=args.n_layers,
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
    params = sum(p.numel() for p in model.parameters())

    # Benchmark
    print(f"\n=== Inference Latency Benchmark ({args.steps} steps) ===")
    result = bench_inference(model, mask, ds, args.steps)

    print(f"\n{'=' * 60}")
    print(f"  Avg latency:    {result['avg_latency_ms']:.2f} ms")
    print(f"  P50 latency:    {result['p50_latency_ms']:.2f} ms")
    print(f"  P99 latency:    {result['p99_latency_ms']:.2f} ms")
    print(f"{'=' * 60}")

    # Snapshot benchmark
    if args.snapshot_calls > 0:
        print(f"\n=== full_io_snapshot Benchmark ({args.snapshot_calls} calls) ===")
        snap_result = bench_full_io_snapshot(model, ds, args.snapshot_calls)
        print(f"\n{'=' * 60}")
        print(f"  Avg latency:         {snap_result['avg_latency_s']:.4f} s")
        print(f"  P50 latency:         {snap_result['p50_latency_s']:.4f} s")
        print(f"  P99 latency:         {snap_result['p99_latency_s']:.4f} s")
        print(f"  Throughput:          {snap_result['throughput_calls_per_sec']:.1f} calls/sec")
        print(f"{'=' * 60}")

    # Write CSV
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    csv_path = out / "bench_inference_latency_results.csv"
    with open(csv_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["variant", "params", "steps", "avg_latency_ms", "p50_latency_ms", "p99_latency_ms"])
        writer.writerow([
            f"d{args.d_model}l{args.n_layers}", params, result["steps"],
            f"{result['avg_latency_ms']:.2f}", f"{result['p50_latency_ms']:.2f}",
            f"{result['p99_latency_ms']:.2f}",
        ])
    print(f"\nResults written to {csv_path}")


if __name__ == "__main__":
    main()
