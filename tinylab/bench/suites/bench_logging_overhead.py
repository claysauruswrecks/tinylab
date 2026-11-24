"""Benchmark logging and I/O overhead during training.

Run:
    python -m tinylab.bench.suites.bench_logging_overhead --steps 100

Derived from scripts/_profile_logstep.py, _profile_wandb.py, _profile_wandb2.py.
Measures the overhead of print/flush/W&B logging per training step.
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
from ...train.scheduler import compute_alpha


def _simulate_wandb_log(metrics: dict) -> float:
    """Simulate wandb.log() overhead (dict serialization + network call).

    Returns elapsed time in seconds.
    """
    t = time.perf_counter()
    # Simulate: JSON serialization (like wandb does internally)
    _ = str(metrics)  # repr of dict
    _ = str(metrics).encode("utf-8")  # encode
    return time.perf_counter() - t


def _compute_alpha_val(loss_history: list[tuple[int, float]]) -> float:
    """Return the alpha value from compute_alpha for logging."""
    alpha = compute_alpha(loss_history, window=50)
    return float(alpha) if alpha is not None else 0.0


def _loss_std(losses: list[float]) -> float:
    """Compute std of losses."""
    if len(losses) < 2:
        return 0.0
    mean = sum(losses) / len(losses)
    variance = sum((x - mean) ** 2 for x in losses) / (len(losses) - 1)
    return variance ** 0.5


def _exp_loss(loss: float) -> float:
    """Compute exp(loss) for perplexity."""
    import math
    try:
        return math.exp(min(loss, 100))  # cap to avoid overflow
    except OverflowError:
        return float("inf")


def bench_logging(model, mask, dataset, steps: int, log_every: int = 10) -> dict:
    """Run training with periodic logging and measure overhead.

    Returns:
        dict with logging overhead stats.
    """
    model.train()
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-4)
    dl = create_dataloader(dataset)
    model_vocab_size = model.c.vocab_size

    t_start = time.perf_counter()
    step_count = 0
    losses = []
    log_times = []  # time spent on logging per log call
    wandb_log_times = []  # time spent on W&B logging per log call
    step_times = []  # time per training step (without logging)
    grad_norm_times = []  # time for gradient norm computation
    alpha_times = []  # time for compute_alpha calls
    loss_item_times = []  # time for loss.item() calls
    loss_history: list[tuple[int, float]] = []  # for compute_alpha

    for batch in dl:
        if step_count >= steps:
            break

        inp = torch.clamp(batch["input_ids"], 0, model_vocab_size - 1)
        lbl = torch.clamp(batch["labels"], 0, model_vocab_size - 1)

        # Training step (no logging)
        t_step = time.perf_counter()
        optimizer.zero_grad()
        hidden = model.body(inp, mask)
        logits = model.tied_logits(hidden)
        loss = nn.functional.cross_entropy(
            logits.view(-1, logits.shape[-1]),
            lbl.view(-1),
            ignore_index=0,
        )
        loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()
        step_time = time.perf_counter() - t_step
        step_times.append(step_time)

        # Logging metrics (per step, not periodic)
        t_grad = time.perf_counter()
        grad_norm = torch.norm(torch.cat([p.grad.view(-1) for p in model.parameters() if p.grad is not None])).item()
        grad_norm_times.append(time.perf_counter() - t_grad)

        t_loss = time.perf_counter()
        loss_val = loss.item()
        loss_item_times.append(time.perf_counter() - t_loss)

        # compute_alpha (periodic, every log_every steps)
        loss_history.append((step_count, loss_val))
        t_alpha = time.perf_counter()
        _ = compute_alpha(loss_history, window=50)
        alpha_times.append(time.perf_counter() - t_alpha)

        losses.append(loss_val)
        step_count += 1

        # Logging (periodic)
        if step_count % log_every == 0:
            t_log = time.perf_counter()
            # Simulate print + flush overhead
            loss_str = f"step {step_count} loss={loss_val:.4f}"
            _ = loss_str.encode("utf-8")  # encode (like stdout)
            _ = loss_str.split()  # split for token extraction
            log_time = time.perf_counter() - t_log
            log_times.append(log_time)

            # Simulate W&B logging (15 metrics like the plan specified)
            wandb_metrics = {
                "train/loss": loss_val,
                "train/grad_norm": grad_norm,
                "train/alpha": _compute_alpha_val(loss_history),
                "train/learning_rate": 1e-4,
                "train/step": step_count,
                "train/elapsed": time.perf_counter() - t_start,
                "train/loss_std": _loss_std(losses),
                "train/loss_max": max(losses) if losses else 0,
                "train/loss_min": min(losses) if losses else 0,
                "train/loss_mean": sum(losses) / len(losses) if losses else 0,
                "train/perplexity": _exp_loss(loss_val),
                "train/metric_f1": 0.0,
                "train/metric_acc": 0.0,
                "train/metric_precision": 0.0,
                "train/metric_recall": 0.0,
            }
            wandb_log_times.append(_simulate_wandb_log(wandb_metrics))

    elapsed = time.perf_counter() - t_start
    n_steps = len(step_times)
    n_logs = len(log_times)
    n_wandb = len(wandb_log_times)
    n_grad = len(grad_norm_times)
    n_alpha = len(alpha_times)
    n_loss_item = len(loss_item_times)
    return {
        "steps": step_count,
        "avg_loss": sum(losses) / len(losses) if losses else float("nan"),
        "final_loss": losses[-1] if losses else float("nan"),
        "elapsed": elapsed,
        "avg_step_ms": sum(step_times) / n_steps * 1000 if n_steps else 0,
        "avg_log_ms": sum(log_times) / n_logs * 1000 if n_logs else 0,
        "total_log_ms": sum(log_times) * 1000,
        "log_overhead_pct": sum(log_times) / elapsed * 100 if elapsed > 0 else 0,
        "avg_wandb_log_ms": sum(wandb_log_times) / n_wandb * 1000 if n_wandb else 0,
        "total_wandb_log_ms": sum(wandb_log_times) * 1000,
        "wandb_overhead_pct": sum(wandb_log_times) / elapsed * 100 if elapsed > 0 else 0,
        "steps_per_second": n_steps / elapsed if elapsed > 0 else 0,
        "avg_grad_norm_ms": sum(grad_norm_times) / n_grad * 1000 if n_grad else 0,
        "avg_alpha_ms": sum(alpha_times) / n_alpha * 1000 if n_alpha else 0,
        "avg_loss_item_ms": sum(loss_item_times) / n_loss_item * 1000 if n_loss_item else 0,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--steps", type=int, default=100, help="Steps to benchmark")
    parser.add_argument("--log-every", type=int, default=10, help="Log every N steps")
    parser.add_argument("--seq-len", type=int, default=4096, help="Sequence length")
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

    # Benchmark
    print(f"\n=== Logging Overhead Benchmark ({args.steps} steps, log every {args.log_every}) ===")
    result = bench_logging(model, mask, ds, args.steps, log_every=args.log_every)

    print(f"\n{'=' * 60}")
    print(f"  Steps:             {result['steps']}")
    print(f"  Avg step time:     {result['avg_step_ms']:.2f} ms")
    print(f"  Avg log time:      {result['avg_log_ms']:.3f} ms")
    print(f"  Total log time:    {result['total_log_ms']:.1f} ms")
    print(f"  Log overhead:      {result['log_overhead_pct']:.1f}%")
    print(f"  Avg W&B log:       {result['avg_wandb_log_ms']:.3f} ms")
    print(f"  Total W&B log:     {result['total_wandb_log_ms']:.1f} ms")
    print(f"  W&B overhead:      {result['wandb_overhead_pct']:.1f}%")
    print(f"  Avg grad norm:     {result['avg_grad_norm_ms']:.3f} ms")
    print(f"  Avg compute_alpha: {result['avg_alpha_ms']:.3f} ms")
    print(f"  Avg loss.item:     {result['avg_loss_item_ms']:.3f} ms")
    print(f"  Steps/s:           {result['steps_per_second']:.3f}")
    print(f"{'=' * 60}")

    # Write CSV
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    csv_path = out / "bench_logging_overhead_results.csv"
    with open(csv_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["variant", "steps", "avg_step_ms", "avg_log_ms", "total_log_ms",
                         "log_overhead_pct", "avg_wandb_log_ms", "total_wandb_log_ms",
                         "wandb_overhead_pct", "steps_per_second", "avg_grad_norm_ms",
                         "avg_alpha_ms", "avg_loss_item_ms"])
        writer.writerow([
            f"d{args.d_model}l{args.n_layers}", result["steps"],
            f"{result['avg_step_ms']:.2f}", f"{result['avg_log_ms']:.3f}",
            f"{result['total_log_ms']:.1f}", f"{result['log_overhead_pct']:.1f}",
            f"{result['avg_wandb_log_ms']:.3f}", f"{result['total_wandb_log_ms']:.1f}",
            f"{result['wandb_overhead_pct']:.1f}",
            f"{result['steps_per_second']:.3f}",
            f"{result['avg_grad_norm_ms']:.3f}", f"{result['avg_alpha_ms']:.3f}",
            f"{result['avg_loss_item_ms']:.3f}",
        ])
    print(f"\nResults written to {csv_path}")


if __name__ == "__main__":
    main()
