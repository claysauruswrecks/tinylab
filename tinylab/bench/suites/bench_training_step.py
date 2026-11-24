"""Benchmark full training step: 4-phase timing (data/forward/backward/opt).

Run:
    python -m tinylab.bench.suites.bench_training_step --steps 20

Derived from scripts/_profile_step.py — profiles the 4 phases of a
training step separately for bottleneck analysis.

Also supports 5-phase mode (with _pad_to_fit padding timing) via --with-padding.
"""

from __future__ import annotations

import argparse
import csv
import time
from pathlib import Path

import torch
import torch.nn as nn

from ...config import ModelConfig
from ...data.dataset import TokenizedDataset, create_dataloader
from ...model.core import Model
from ...model.swa import swa_mask
from ...train.loop import _pad_to_fit


def bench_training_step(model, mask, dataset, steps: int, with_padding: bool = False, opt_only: bool = False) -> dict:
    """Run `steps` training iterations with per-phase timing.

    Args:
        model: Model to benchmark.
        mask: Attention mask.
        dataset: Dataset to load batches from.
        steps: Number of steps to run.
        with_padding: If True, adds a 5th "pad" phase between data and forward.
        opt_only: If True, skips forward/backward and measures only zero_grad + opt step.

    Returns:
        dict with avg phase times and loss stats.
    """
    model.train()
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-4)
    dl = create_dataloader(dataset)
    model_vocab_size = model.c.vocab_size

    t_start = time.perf_counter()
    step_count = 0
    losses = []

    # Phase accumulators
    data_times = []
    pad_times = []  # Only used if with_padding=True
    fwd_times = []
    bwd_times = []
    opt_times = []
    zero_grad_times = []  # Only used if opt_only=True

    for batch in dl:
        if step_count >= steps:
            break

        inp = torch.clamp(batch["input_ids"], 0, model_vocab_size - 1)
        lbl = torch.clamp(batch["labels"], 0, model_vocab_size - 1)

        # Data phase
        t_data = time.perf_counter()
        data_times.append(t_data - t_start if step_count == 0 else 0)
        t_pad = time.perf_counter()

        # Padding phase (optional)
        if with_padding:
            inp, _ = _pad_to_fit(inp, model)
            lbl, _ = _pad_to_fit(lbl, model)
        pad_times.append(t_pad - t_data)
        t_fwd = time.perf_counter()

        if opt_only:
            # Opt-only mode: only measure zero_grad + opt step
            t_zg = time.perf_counter()
            optimizer.zero_grad()
            zero_grad_times.append(time.perf_counter() - t_zg)
            t_opt = time.perf_counter()
        else:
            # Forward
            hidden = model.body(inp, mask)
            logits = model.tied_logits(hidden)
            loss = nn.functional.cross_entropy(
                logits.view(-1, logits.shape[-1]),
                lbl.view(-1),
                ignore_index=0,
            )
            t_bwd = time.perf_counter()

            # Backward
            optimizer.zero_grad()
            loss.backward()
            t_opt = time.perf_counter()

        # Opt step
        nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()

        data_times.append(t_fwd - t_data)
        pad_times.append(time.perf_counter() - t_pad)
        if not opt_only:
            fwd_times.append(t_bwd - t_fwd)
            bwd_times.append(t_opt - t_bwd)
        opt_times.append(time.perf_counter() - t_opt)

        if not opt_only:
            losses.append(loss.item())
        step_count += 1

        if not opt_only and step_count % 10 == 0:
            print(f"  step {step_count:3d}  loss={loss.item():.4f}")

    elapsed = time.perf_counter() - t_start
    n = len(data_times)
    result = {
        "steps": step_count,
        "avg_loss": sum(losses) / len(losses) if losses else float("nan"),
        "final_loss": losses[-1] if losses else float("nan"),
        "elapsed": elapsed,
        "steps_per_second": step_count / elapsed if elapsed > 0 else 0,
        "avg_data_ms": sum(data_times) / n * 1000 if n else 0,
        "avg_fwd_ms": sum(fwd_times) / n * 1000 if n else 0,
        "avg_bwd_ms": sum(bwd_times) / n * 1000 if n else 0,
        "avg_opt_ms": sum(opt_times) / n * 1000 if n else 0,
    }
    if with_padding:
        result["avg_pad_ms"] = sum(pad_times) / n * 1000 if n else 0
    if opt_only:
        result["avg_zero_grad_ms"] = sum(zero_grad_times) / n * 1000 if n else 0
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--steps", type=int, default=30, help="Steps to benchmark")
    parser.add_argument("--seq-len", type=int, default=4096, help="Sequence length")
    parser.add_argument("--d-model", type=int, default=256, help="Model hidden dim")
    parser.add_argument("--n-layers", type=int, default=6, help="Number of layers")
    parser.add_argument("--with-padding", action="store_true", help="Include _pad_to_fit timing as 5th phase")
    parser.add_argument("--opt-only", action="store_true", help="Opt-only mode: measure zero_grad + opt step timing")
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
    if args.opt_only:
        mode_label = "Opt-Only"
    elif args.with_padding:
        mode_label = "5-Phase +padding"
    else:
        mode_label = "4-Phase"
    print(f"\n=== {mode_label} Training Step Benchmark ({args.steps} steps) ===")
    result = bench_training_step(model, mask, ds, args.steps, with_padding=args.with_padding, opt_only=args.opt_only)

    print(f"\n{'=' * 60}")
    print(f"{'Phase':<12} {'Avg (ms)':>10} {'% of step':>10}")
    print(f"{'-' * 32}")
    total_ms = result["avg_data_ms"] + result["avg_fwd_ms"] + result["avg_bwd_ms"] + result["avg_opt_ms"]
    if args.opt_only:
        total_ms = result["avg_opt_ms"] + result["avg_zero_grad_ms"] + result["avg_data_ms"]
        print(f"{'data':<12} {result['avg_data_ms']:>10.2f} {result['avg_data_ms'] / total_ms * 100 if total_ms > 0 else 0:>9.1f}%")
        print(f"{'zero_grad':<12} {result['avg_zero_grad_ms']:>10.2f} {result['avg_zero_grad_ms'] / total_ms * 100 if total_ms > 0 else 0:>9.1f}%")
        print(f"{'optimizer':<12} {result['avg_opt_ms']:>10.2f} {result['avg_opt_ms'] / total_ms * 100 if total_ms > 0 else 0:>9.1f}%")
    else:
        if args.with_padding:
            total_ms += result["avg_pad_ms"]
            print(f"{'pad':<12} {result['avg_pad_ms']:>10.2f} {result['avg_pad_ms'] / total_ms * 100 if total_ms > 0 else 0:>9.1f}%")
        for name, val in [("data", result["avg_data_ms"]), ("forward", result["avg_fwd_ms"]),
                           ("backward", result["avg_bwd_ms"]), ("optimizer", result["avg_opt_ms"])]:
            pct = val / total_ms * 100 if total_ms > 0 else 0
            print(f"{name:<12} {val:>10.2f} {pct:>9.1f}%")
    print(f"{'total':<12} {total_ms:>10.2f} {100:>9.1f}%")
    print(f"{'=' * 60}")
    print(f"Steps/s: {result['steps_per_second']:.3f}")
    if not args.opt_only:
        print(f"Avg loss: {result['avg_loss']:.4f}")

    # Write CSV
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    csv_path = out / "bench_training_step_results.csv"
    if args.opt_only:
        row = ["variant", "params", "steps_per_second",
               "avg_data_ms", "avg_zero_grad_ms", "avg_opt_ms"]
        csv_row = [
            f"d{args.d_model}l{args.n_layers}", params,
            f"{result['steps_per_second']:.3f}",
            f"{result['avg_data_ms']:.2f}", f"{result['avg_zero_grad_ms']:.2f}",
            f"{result['avg_opt_ms']:.2f}",
        ]
    else:
        row = ["variant", "params", "steps_per_second", "final_loss",
               "avg_data_ms", "avg_fwd_ms", "avg_bwd_ms", "avg_opt_ms"]
        if args.with_padding:
            row.append("avg_pad_ms")
        csv_row = [
            f"d{args.d_model}l{args.n_layers}", params,
            f"{result['steps_per_second']:.3f}", f"{result['final_loss']:.4f}",
            f"{result['avg_data_ms']:.2f}", f"{result['avg_fwd_ms']:.2f}",
            f"{result['avg_bwd_ms']:.2f}", f"{result['avg_opt_ms']:.2f}",
        ]
        if args.with_padding:
            csv_row.append(f"{result['avg_pad_ms']:.2f}")
    with open(csv_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(row)
        writer.writerow(csv_row)
    print(f"\nResults written to {csv_path}")


if __name__ == "__main__":
    main()
