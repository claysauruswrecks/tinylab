#!/usr/bin/env python3
"""Grid benchmark: v0 vs v1 across hyperparameter configurations.

Runs both models on a grid of (seq_len, batch_size) and logs:
- Forward time (ms)
- Forward+backward time (ms)
- Throughput (tokens/sec)
- Parameter counts
- Loss at each configuration

All results logged to W&B sweep for direct comparison.

Usage::
    # Run grid bench with W&B
    python -m tinylab.bench.runners.grid_bench --wandb-project m2r-grid-bench

    # Dry run (no W&B, just print)
    python -m tinylab.bench.runners.grid_bench --dry-run

    # Custom grid
    python -m tinylab.bench.runners.grid_bench --seq-lens 64 128 256 --batch-sizes 1 2 --dry-run
"""

from __future__ import annotations

import argparse
import csv
import os
import time
from itertools import product
from pathlib import Path
from typing import Any, Dict, List

import torch

# ---------------------------------------------------------------------------
# .env loading (sandbox env var isolation)
# ---------------------------------------------------------------------------

from ..utils.env import load_env as _load_env

_ENV_PATH = Path(__file__).parents[3] / ".env"  # repo root

_loaded_env = _load_env(_ENV_PATH)
for k, v in _loaded_env.items():
    if k not in os.environ:
        os.environ[k] = v

from ...config import ModelConfig
from ...model.core import Model
from ...model.swa import swa_mask
from ...model.v1.config import V1Config
from ...model.v1.core import V1Model

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
SEED = 42
DEFAULT_SEQ_LENS = [64, 128, 256, 512]
DEFAULT_BATCH_SIZES = [1, 2]
D_MODEL = 256
VOCAB = 16384
FORWARD_ITERS = 50
FB_ITERS = 25
DEVICE = torch.device("cpu")


# ---------------------------------------------------------------------------
# Model factories
# ---------------------------------------------------------------------------


def make_v0_config(
    d_ff: int = 640,
    vocab_size: int = 16384,
) -> ModelConfig:
    return ModelConfig(
        d_model=D_MODEL,
        n_layers=6,
        vocab_size=vocab_size,
        d_ff=d_ff,
        layer_types=("swa", "lin", "swa", "lin", "swa", "lin"),
    )


def make_v1_config(
    d_ff: int = 640,
    vocab_size: int = 16384,
    qk_norm: bool = True,
    bottleneck_ffn: bool = True,
    casted_linear: bool = True,
) -> V1Config:
    return V1Config(
        d_model=D_MODEL,
        n_layers=6,
        vocab_size=vocab_size,
        d_ff=d_ff,
        layer_types=(
            "banded_swa",
            "vectorized_lin",
            "banded_swa",
            "vectorized_lin",
            "banded_swa",
            "vectorized_lin",
        ),
        qk_norm=qk_norm,
        bottleneck_ffn=bottleneck_ffn,
        casted_linear=casted_linear,
    )


# ---------------------------------------------------------------------------
# Benchmark helpers
# ---------------------------------------------------------------------------


def make_inputs(seq_len: int, batch_size: int, device=None):
    """Return idx tensor [B, T]."""
    if device is None:
        device = DEVICE
    return torch.randint(0, VOCAB, (batch_size, seq_len), device=device)


def make_target(seq_len: int, batch_size: int, device=None):
    """Return tgt tensor [B, T]."""
    if device is None:
        device = DEVICE
    return torch.randint(0, VOCAB, (batch_size, seq_len), device=device)


def bench_forward(model, seq_len: int, batch_size: int, config=None, iters: int = FORWARD_ITERS) -> float:
    """Benchmark forward pass only, return mean_ms."""
    torch.compiler.reset()
    model.eval()
    idx = make_inputs(seq_len, batch_size)

    if hasattr(model, "c") and isinstance(getattr(model.c, "layer_types", ()), tuple):
        layer_types = model.c.layer_types
    elif config and hasattr(config, "layer_types"):
        layer_types = config.layer_types
    else:
        layer_types = ("swa", "lin", "swa", "lin", "swa", "lin")

    if "banded_swa" in str(layer_types) or "vectorized_lin" in str(layer_types):
        mask = torch.zeros(batch_size, seq_len, device=DEVICE)
    elif config:
        mask = swa_mask(config, dtype=torch.float32, device=DEVICE)
    else:
        mask = torch.zeros(batch_size, seq_len, device=DEVICE)

    # Warmup
    with torch.no_grad():
        _ = model.body(idx, mask)

    torch.compiler.reset()
    times = []
    for _ in range(iters):
        t0 = time.perf_counter()
        with torch.no_grad():
            _ = model.body(idx, mask)
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)
    return sum(times) / len(times)


def bench_forward_backward(model, seq_len: int, batch_size: int, config=None, iters: int = FB_ITERS) -> float:
    """Benchmark forward+backward pass, return mean_ms."""
    torch.compiler.reset()
    model.train()
    idx = make_inputs(seq_len, batch_size)
    tgt = make_target(seq_len, batch_size)

    if hasattr(model, "c") and isinstance(getattr(model.c, "layer_types", ()), tuple):
        layer_types = model.c.layer_types
    elif config and hasattr(config, "layer_types"):
        layer_types = config.layer_types
    else:
        layer_types = ("swa", "lin", "swa", "lin", "swa", "lin")

    if "banded_swa" in str(layer_types) or "vectorized_lin" in str(layer_types):
        mask = torch.zeros(batch_size, seq_len, device=DEVICE)
    elif config:
        mask = swa_mask(config, dtype=torch.float32, device=DEVICE)
    else:
        mask = torch.zeros(batch_size, seq_len, device=DEVICE)

    # Warmup
    optimizer = torch.optim.SGD(model.parameters(), lr=0.01)
    with torch.no_grad():
        _ = model.body(idx, mask)
    loss = model.full_loss(idx, tgt, mask)
    loss.backward()
    optimizer.step()
    optimizer.zero_grad()

    torch.compiler.reset()
    times = []
    for _ in range(iters):
        optimizer.zero_grad()
        t0 = time.perf_counter()
        _ = model.body(idx, mask)
        loss = model.full_loss(idx, tgt, mask)
        loss.backward()
        optimizer.step()
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)
    return sum(times) / len(times)


def compute_loss(model, seq_len: int, batch_size: int, config=None) -> float:
    """Compute loss at current config, return scalar."""
    model.eval()
    idx = make_inputs(seq_len, batch_size)
    tgt = make_target(seq_len, batch_size)

    if hasattr(model, "c") and isinstance(getattr(model.c, "layer_types", ()), tuple):
        layer_types = model.c.layer_types
    elif config and hasattr(config, "layer_types"):
        layer_types = config.layer_types
    else:
        layer_types = ("swa", "lin", "swa", "lin", "swa", "lin")

    if "banded_swa" in str(layer_types) or "vectorized_lin" in str(layer_types):
        mask = torch.zeros(batch_size, seq_len, device=DEVICE)
    elif config:
        mask = swa_mask(config, dtype=torch.float32, device=DEVICE)
    else:
        mask = torch.zeros(batch_size, seq_len, device=DEVICE)

    with torch.no_grad():
        loss = model.full_loss(idx, tgt, mask)
    return loss.item()


# ---------------------------------------------------------------------------
# Grid benchmark runner
# ---------------------------------------------------------------------------


def run_grid_bench(
    seq_lens: List[int] = None,
    batch_sizes: List[int] = None,
    dry_run: bool = False,
    wandb_project: str = None,
    wandb_entity: str = None,
    wandb_run_name: str = None,
) -> List[Dict[str, Any]]:
    """Run v0 vs v1 grid benchmark and return results."""
    seq_lens = seq_lens or DEFAULT_SEQ_LENS
    batch_sizes = batch_sizes or DEFAULT_BATCH_SIZES
    results = []

    # W&B
    run = None
    if not dry_run and wandb_project:
        try:
            import wandb

            key = _loaded_env.get("WANDB_API_KEY", os.environ.get("WANDB_API_KEY", ""))
            if key:
                wandb.login(key=key, anonymous="allow")
            run = wandb.init(
                project=wandb_project,
                name=wandb_run_name or f"grid-bench__{time.strftime('%Y%m%d_%H%M')}",
                entity=wandb_entity,
                config={
                    "seq_lens": seq_lens,
                    "batch_sizes": batch_sizes,
                    "device": str(DEVICE),
                    "seed": SEED,
                },
            )
        except Exception as e:
            print(f"W&B init failed: {e}")
            run = None

    # Build configs
    v0_cfg = make_v0_config()
    v1_cfg = make_v1_config()
    v0_model = Model(v0_cfg)
    v1_model = V1Model(v1_cfg)

    v0_params = sum(p.numel() for p in v0_model.parameters())
    v1_params = sum(p.numel() for p in v1_model.parameters())

    print("=" * 70)
    print("Grid Benchmark: v0 vs v1")
    print(f"v0: {v0_params:,} params | v1: {v1_params:,} params")
    print(f"Grid: seq_lens={seq_lens}, batch_sizes={batch_sizes}")
    print("=" * 70)

    for seq_len, batch_size in product(seq_lens, batch_sizes):
        print(f"\nseq_len={seq_len}, batch_size={batch_size}:")

        # v0
        v0_fwd = bench_forward(v0_model, seq_len, batch_size, v0_cfg)
        v0_fb = bench_forward_backward(v0_model, seq_len, batch_size, v0_cfg)
        v0_loss = compute_loss(v0_model, seq_len, batch_size, v0_cfg)
        v0_tokens = batch_size * seq_len
        v0_throughput_fwd = v0_tokens / (v0_fwd / 1000) if v0_fwd > 0 else 0
        v0_throughput_train = v0_tokens / (v0_fb / 1000) if v0_fb > 0 else 0

        print(
            f"  v0:  fwd={v0_fwd:6.1f}ms  fb={v0_fb:6.1f}ms  loss={v0_loss:.4f}  tok/s-fwd={v0_throughput_fwd:6.0f}  tok/s-train={v0_throughput_train:6.0f}  lps={v0_loss:.4f}"
        )

        # v1
        v1_fwd = bench_forward(v1_model, seq_len, batch_size)
        v1_fb = bench_forward_backward(v1_model, seq_len, batch_size)
        v1_loss = compute_loss(v1_model, seq_len, batch_size)
        v1_throughput_fwd = v0_tokens / (v1_fwd / 1000) if v1_fwd > 0 else 0
        v1_throughput_train = v0_tokens / (v1_fb / 1000) if v1_fb > 0 else 0

        print(
            f"  v1:  fwd={v1_fwd:6.1f}ms  fb={v1_fb:6.1f}ms  loss={v1_loss:.4f}  tok/s-fwd={v1_throughput_fwd:6.0f}  tok/s-train={v1_throughput_train:6.0f}  lps={v1_loss:.4f}"
        )

        # Speedups
        fwd_speedup = (v0_fwd / v1_fwd - 1) * 100 if v1_fwd > 0 else 0
        fb_speedup = (v0_fb / v1_fb - 1) * 100 if v1_fb > 0 else 0
        print(f"  Speedup: fwd={fwd_speedup:+.0f}%  fb={fb_speedup:+.0f}%")

        for name, fwd, fb, loss, tp_fwd, tp_train, params in [
            (
                "v0",
                v0_fwd,
                v0_fb,
                v0_loss,
                v0_throughput_fwd,
                v0_throughput_train,
                v0_params,
            ),
            (
                "v1",
                v1_fwd,
                v1_fb,
                v1_loss,
                v1_throughput_fwd,
                v1_throughput_train,
                v1_params,
            ),
        ]:
            results.append(
                {
                    "model": name,
                    "seq_len": seq_len,
                    "batch_size": batch_size,
                    "forward_ms": round(fwd, 3),
                    "forward_backward_ms": round(fb, 3),
                    "loss": round(loss, 6),
                    "throughput_fwd_tok_s": round(tp_fwd, 0),
                    "throughput_train_tok_s": round(tp_train, 0),
                    "lps": round(loss, 6),
                    "params": params,
                }
            )

        # W&B logging
        if run:
            wandb.log(
                {
                    f"{name}/forward_ms": fwd,
                    f"{name}/forward_backward_ms": fb,
                    f"{name}/loss": loss,
                    f"{name}/throughput_fwd_tok_s": tp_fwd,
                    f"{name}/throughput_train_tok_s": tp_train,
                    f"{name}/lps": loss,
                    f"{name}/params": params,
                    "seq_len": seq_len,
                    "batch_size": batch_size,
                },
                step=len(results),
            )

    if run:
        run.finish()

    # Write CSV
    csv_path = Path(__file__).parent / "benchmarks_grid.csv"
    with open(csv_path, "w", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "model",
                "seq_len",
                "batch_size",
                "forward_ms",
                "forward_backward_ms",
                "loss",
                "throughput_fwd_tok_s",
                "throughput_train_tok_s",
                "lps",
                "params",
            ],
        )
        writer.writeheader()
        writer.writerows(results)
    print(f"\nResults written to {csv_path}")

    return results


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Grid benchmark: v0 vs v1")
    p.add_argument(
        "--seq-lens",
        type=int,
        nargs="+",
        default=None,
        help="Sequence lengths to benchmark (default: 64 128 256 512)",
    )
    p.add_argument(
        "--batch-sizes",
        type=int,
        nargs="+",
        default=None,
        help="Batch sizes to benchmark (default: 1 2)",
    )
    p.add_argument("--dry-run", action="store_true", help="Run without W&B")
    p.add_argument("--wandb-project", type=str, default="m2r-grid-bench", help="W&B project name")
    p.add_argument("--wandb-entity", type=str, default=None, help="W&B entity")
    p.add_argument("--wandb-run-name", type=str, default=None, help="W&B run name")
    return p.parse_args()


if __name__ == "__main__":
    args = parse_args()
    results = run_grid_bench(
        seq_lens=args.seq_lens,
        batch_sizes=args.batch_sizes,
        dry_run=args.dry_run,
        wandb_project=args.wandb_project,
        wandb_entity=args.wandb_entity,
        wandb_run_name=args.wandb_run_name,
    )
    print(f"\nDone. {len(results)} rows in CSV.")
