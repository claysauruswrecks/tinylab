#!/usr/bin/env python3
# ============================================================================
# ARCHIVED — mark for archival
# ============================================================================
# This file is marked for archival in the tinylab cleanup (2026-11-23).
# It is dead weight: superseded by the modern training pipeline
# (``python -m tinylab.train``) and the golden on-ramps
# (``make train-composition-ramp`` / ``make bench-composition-*``).
#
# Reason: 61 historical training scripts (v3–v43, codi, simcot, hybrid, nemotron, v0/v1) that predate the unified ``tinylab.train`` package. They use hardcoded paths, ad-hoc subprocess calls, and are superseded by YAML configs in experiments/ plus the composition model pipeline.
#
# Future integration plan: The experiment knowledge is preserved in scripts/consolidated_experiments.py (reference only). If any training technique (e.g., gru-sequence-loss, autoregressive-loss, specific init schemes) is still needed, it should be wired through the modern config system (tinylab/train/config.py) and tested in the composition ramp pipeline, not via standalone scripts.
# ============================================================================
#
"""Train the fastest 131k context models from benchmark results.

Usage:
    python scripts/train_131k.py [--total-tokens 1000000] [--workers 1] [--smoke]

Runs training at 131,072 context length for the fastest trainable global-mixing
models identified by the 131k benchmark:
  - v2 (l=6, d=512) — 40k tok/s inference
  - v0-allswa-4l (l=6, d=512) — 34k tok/s inference

Note: chain_pool was fastest in benchmarks (271k tok/s) but is NOT trainable
via the train CLI (trainable=False in catalog). It uses a different build path
(ChainPoolModel) that requires a separate training entrypoint.

Tests whether the backward pass hang seen in the benchmark harness
also occurs during actual training.

Default: smoke test (100K tokens, 1 config per model).
Use --total-tokens N for longer runs.
"""

from __future__ import annotations

import argparse
import os
import re
import signal
import subprocess
import sys
import time
from pathlib import Path

# Add tinylab to path for bench helpers
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from tinylab.bench.runners.launch import build_run_slug


# Models to train (from benchmark selection)
# Note: chain_pool is NOT trainable via train CLI (trainable=False in catalog).
# Only v2 and v0-allswa-4l are trainable.
TRAIN_MODELS = [
    {
        "model": "v2",
        "d_model": 512,
        "n_layers": 6,
        "seq_len": 131072,
    },
    {
        "model": "v0-allswa-4l",
        "d_model": 512,
        "n_layers": 6,
        "seq_len": 131072,
    },
]


def build_command(
    model: str,
    total_tokens: int,
    seq_len: int,
    d_model: int,
    n_layers: int,
    dtype: str = "bf16",
    lr: float = 3e-4,
    warmup: int = 2000,
    wandb_project: str | None = None,
    data_file: str | None = None,
    compile: bool = False,
    experiment_idx: int = 0,
    min_tok_s: float | None = None,
) -> list[str]:
    """Build the CLI command for one training config."""
    cmd = [
        str(Path(__file__).resolve().parent.parent / ".venv" / "bin" / "python3"),
        "-m",
        "tinylab.train",
        "--model",
        model,
        "--total-tokens",
        str(total_tokens),
        "--seq-len",
        str(seq_len),
        "--d-model",
        str(d_model),
        "--n-layers",
        str(n_layers),
        "--dtype",
        dtype,
        "--lr",
        str(lr),
        "--warmup",
        str(warmup),
        "--weight-decay",
        "0.1",
        "--grad-clip",
        "1.0",
    ]

    if wandb_project is not None:
        cmd.extend(["--wandb-project", wandb_project])
        cmd.extend(["--wandb-dir", "wandb"])

    if compile:
        cmd.extend(["--compile"])

    # Disable epoch-based training; use total_tokens only
    cmd.extend(["--num-epochs", "0"])

    if min_tok_s is not None:
        cmd.extend(["--min-tok-s", str(min_tok_s)])

    # Data source
    if data_file:
        cmd.extend(["--data-source", "local", "--data-file", data_file])
    else:
        cmd.extend([
            "--data-source", "local",
            "--data-file",
            str(Path(__file__).resolve().parent.parent / "tinylab" / "data" / "synthetic_131k.jsonl"),
        ])

    return cmd


def run_config(
    model: str,
    total_tokens: int,
    seq_len: int,
    d_model: int,
    n_layers: int,
    dtype: str,
    lr: float,
    warmup: int,
    wandb_project: str | None,
    data_file: str | None,
    compile: bool,
    experiment_idx: int,
    min_tok_s: float | None = None,
) -> dict:
    """Run one config and return results."""
    cmd = build_command(
        model, total_tokens, seq_len, d_model, n_layers,
        dtype, lr, warmup, wandb_project, data_file,
        compile, experiment_idx, min_tok_s,
    )

    run_name = build_run_slug({
        "model": model,
        "d_model": d_model,
        "n_layers": n_layers,
        "seq_len": seq_len,
        "lr": lr,
        "total_tokens": total_tokens,
        "window": None,
        "dff": None,
        "latent_tokens": None,
        "fp_thresh": None,
        "max_iter": None,
        "layer_types": None,
        "act": None,
        "n_experts": None,
        "k_experts": None,
        "d_state": None,
        "training_mode": None,
        "dtype": dtype,
        "init_std": None,
        "warmup": warmup,
        "stepsize": None,
        "stepsize_decay": None,
        "decay_patience": None,
    }) + f"__{total_tokens // 1_000_000}M"

    log_file = f"tinylab/logs/train_131k_{run_name}_{experiment_idx}.log"

    print(f"\n{'=' * 70}")
    print(f"RUN: {run_name} (idx={experiment_idx})")
    print(f"{'=' * 70}")
    print(f"CMD: {' '.join(cmd)}")
    print(f"LOG: {log_file}")
    print(f"SEQ_LEN: {seq_len:,} (131k context)")
    print(f"TOTAL_TOKENS: {total_tokens:,}")

    start = time.time()
    log_dir = Path(log_file).parent
    log_dir.mkdir(parents=True, exist_ok=True)
    log_fh = open(log_file, "w", buffering=1)

    proc = subprocess.Popen(
        cmd,
        stdout=log_fh,
        stderr=subprocess.STDOUT,
        cwd=str(Path(__file__).resolve().parent.parent),
        env={
            **os.environ,
            "PYTHONPATH": str(Path(__file__).resolve().parent.parent),
            "OMP_NUM_THREADS": "16",
            "MKL_NUM_THREADS": "16",
            "PYTHONUNBUFFERED": "1",
        },
        start_new_session=True,
    )

    # Progress monitoring: if no log output for 5 min, assume backward pass hang
    last_output_time = time.time()
    HANG_TIMEOUT = 300  # 5 minutes without output = hang

    def _check_progress():
        """Check if process is making progress by reading log file size."""
        try:
            current_size = os.path.getsize(log_file)
            return current_size
        except OSError:
            return 0

    prev_size = _check_progress()

    def _handle_sigint(signum, frame):
        print(f"\nINTERRUPT: killing process group (pgid={proc.pid})")
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        finally:
            log_fh.close()
        sys.exit(1)

    old_handler = signal.signal(signal.SIGINT, _handle_sigint)

    try:
        while True:
            exit_code = proc.poll()
            if exit_code is not None:
                break

            # Check for hang: no new log output for HANG_TIMEOUT seconds
            current_size = _check_progress()
            if current_size > prev_size:
                prev_size = current_size
                last_output_time = time.time()
            elif time.time() - last_output_time > HANG_TIMEOUT:
                print(f"\n⚠️  HANG DETECTED: no log output for {HANG_TIMEOUT}s after {time.time() - start:.0f}s")
                print(f"  Killing process group (pgid={proc.pid})")
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                proc.wait()
                exit_code = -9
                break

            time.sleep(10)

    finally:
        log_fh.close()
        signal.signal(signal.SIGINT, old_handler)

    elapsed = time.time() - start

    # Parse final loss from log
    final_loss = None
    throughput = None
    if os.path.exists(log_file):
        with open(log_file) as f:
            lines = f.readlines()
        for line in reversed(lines):
            if "Step" in line and "Loss" in line:
                import re
                m = re.search(r"Loss\s+([\d.]+)", line)
                if m:
                    final_loss = float(m.group(1))
                m = re.search(r"([\d.]+) tok/s", line)
                if m:
                    throughput = float(m.group(1))
                break

    return {
        "model": model,
        "d_model": d_model,
        "n_layers": n_layers,
        "seq_len": seq_len,
        "total_tokens": total_tokens,
        "dtype": dtype,
        "lr": lr,
        "warmup": warmup,
        "compile": compile,
        "experiment_idx": experiment_idx,
        "run_name": run_name,
        "log_file": log_file,
        "exit_code": exit_code,
        "elapsed_s": elapsed,
        "final_loss": final_loss,
        "throughput_tok_s": throughput,
        "status": "ok" if exit_code == 0 else "failed",
    }


def main():
    parser = argparse.ArgumentParser(description="Train fastest 131k context models")
    parser.add_argument("--total-tokens", type=int, default=100_000,
                        help="Total training tokens per run")
    parser.add_argument("--workers", type=int, default=1,
                        help="Number of parallel workers (default: 1)")
    parser.add_argument("--dtype", default="bf16", choices=["bf16", "fp32"],
                        help="Training dtype")
    parser.add_argument("--lr", type=float, default=3e-4,
                        help="Learning rate")
    parser.add_argument("--warmup", type=int, default=2000,
                        help="Warmup steps")
    parser.add_argument("--wandb-project", default=None,
                        help="W&B project name")
    parser.add_argument("--data-file", default=None,
                        help="Local parquet file path")
    parser.add_argument("--compile", action="store_true",
                        help="Enable torch.compile")
    parser.add_argument("--min-tok-s", type=float, default=None,
                        help="Stop training if throughput drops below threshold")
    parser.add_argument("--skip", nargs="+", default=[],
                        help="Models to skip")
    args = parser.parse_args()

    # Auto-generate wandb project
    if args.wandb_project is None:
        tokens_m = args.total_tokens // 1_000_000
        args.wandb_project = f"train-131k-{tokens_m}M" if tokens_m > 0 else f"train-131k-smoke"

    print(f"\n{'=' * 70}")
    print(f"TRAIN 131K CONTEXT: {len(TRAIN_MODELS)} models")
    print(f"Tokens per run: {args.total_tokens:,}")
    print(f"{'=' * 70}")

    # Build grid points
    grid_points = []
    for cfg in TRAIN_MODELS:
        if cfg["model"] in args.skip:
            continue
        grid_points.append({
            **cfg,
            "total_tokens": args.total_tokens,
            "dtype": args.dtype,
            "lr": args.lr,
            "warmup": args.warmup,
            "wandb_project": args.wandb_project,
            "data_file": args.data_file,
            "compile": args.compile,
            "min_tok_s": args.min_tok_s,
        })

    # Run sequentially
    results = []
    interrupted = False
    for i, point in enumerate(grid_points):
        point["experiment_idx"] = i
        try:
            result = run_config(**point)
        except SystemExit:
            interrupted = True
            break
        results.append(result)
        print(f"\n[{i + 1}/{len(grid_points)}] {result['run_name']}: "
              f"exit={result['exit_code']}, loss={result['final_loss']}, "
              f"tok/s={result['throughput_tok_s']}, "
              f"time={result['elapsed_s']:.0f}s")

    if interrupted:
        print("\n\nGrid sweep interrupted by user (Ctrl-C).")

    # Print summary
    print(f"\n{'=' * 70}")
    print("SUMMARY")
    print(f"{'=' * 70}")
    print(f"{'Model':<25} {'Status':<8} {'Loss':<10} {'Tok/s':<10} {'Time':<10}")
    print("-" * 65)
    for r in results:
        loss_str = f"{r['final_loss']:.4f}" if r["final_loss"] is not None else "N/A"
        tok_str = f"{r['throughput_tok_s']:.0f}" if r["throughput_tok_s"] is not None else "N/A"
        time_str = f"{r['elapsed_s']:.0f}s"
        print(f"{r['run_name']:<25} {r['status']:<8} {loss_str:<10} {tok_str:<10} {time_str:<10}")

    ok = sum(1 for r in results if r["status"] == "ok")
    fail = sum(1 for r in results if r["status"] == "failed")
    print(f"\nTotal: {len(results)} | OK: {ok} | Failed: {fail}")

    # Check for backward pass hang
    hung = [r for r in results if r["exit_code"] not in (0, None)]
    if hung:
        print(f"\n⚠️  {len(hung)} runs did not complete cleanly.")
        for r in hung:
            print(f"  - {r['run_name']}: exit={r['exit_code']}, log={r['log_file']}")
    else:
        print(f"\n✅ All {len(results)} runs completed successfully.")
        print("  The backward pass does NOT hang during actual training at 131k context.")
        print("  The hang seen in the benchmark harness is specific to the benchmark code path.")


if __name__ == "__main__":
    main()
