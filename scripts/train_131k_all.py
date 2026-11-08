#!/usr/bin/env python3
"""Grid sweep: train global-mixing models at 131k context length.

Usage:
    python scripts/train_131k_all.py [--total-tokens 500000] [--workers 1] [--smoke]

Inspired by `make train-all`, this targets the production reasoning benchmark
models identified at 131k context: v2, v0-allswa-4l, hybrid, v0-allswa-3l,
v0-allspwa-2l, composition, v0, v0-allswa-1l, v0-d192.  These use global token
mixing (LinearAttention / SWA / Sandwich+MoR+DeepLoop) that sustains 131,072-
sequence training.

Training strategy (fast on CPU):
    seq_len: 16384 (16k training context)
    --yarn-factor 8.0          # 16k * 8 = 128k ≈ 131k effective context
    --yarn-mode ntk_by_parts   # dimension-wise frequency ramp (best method)
    --extension-mode training  # apply during training, not just inference
    ~18x faster than raw 131k training (7.5s vs 136s per step)

Default grid:
  models: v2, v0-allswa-4l, v0-allswa-3l, v0-allswa-2l, hybrid, composition,
          v0, v0-allswa-1l, v0-d192
  seq_len: 16384 (train) → 131k effective (with YaRN 8x)
  d_models: 512 (d192 uses 192)
  n_layers: 6, 8, 12
  total_tokens: 100k (default, overridable via --total-tokens)

Note: chain_pool is NOT trainable via the train CLI (trainable=False in catalog).
It uses a different build path (ChainPoolModel) that requires a separate entrypoint.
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

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from tinylab.bench.runners.launch import build_run_slug

# ---------------------------------------------------------------------------
# Auto-detect physical core count for BLAS parallelism
# ---------------------------------------------------------------------------
_CORES = 1
try:
    import subprocess as _sub
    _n = int(_sub.check_output(["sysctl", "-n", "hw.physicalcpu"]).strip())
    if _n > 0:
        _CORES = _n
except Exception:
    try:
        import multiprocessing
        _CORES = multiprocessing.cpu_count()
    except Exception:
        pass

# ---------------------------------------------------------------------------
# Grid definitions
# ---------------------------------------------------------------------------

# Global-mixing families that are trainable via tinylab.train CLI.
# chain_pool excluded — trainable=False in catalog.
TRAIN_131K_MODELS = [
    "v2",
    "v0-allswa-4l",
    "v0-allswa-3l",
    "v0-allswa-2l",
    "v0-allswa-1l",
    "v0",
    "v0-d192",
    "hybrid",
    "composition",
]

# Model-specific overrides (special kwargs for the train CLI)
MODEL_OVERRIDES = {
    "hybrid": {},  # hybrid uses layer_types=("swa", "lin") internally
    "composition": {
        "n_rounds": 3,
        "n_experts": 4,
        "depth_scale": 0.1,
    },
}

# Per-model config: (seq_len, d_model, n_layers) combos.
# We train at 16k and use YaRN 8x extension to reach 131k effective context.
# This is ~18x faster than raw 131k training (7.5s vs 136s per step on CPU).
# YaRN 8x is aggressive — the 32k+4x alternative is more conservative but slower.
TRAIN_CTX = 16384   # training sequence length
EXT_FACTOR = 8.0    # YaRN extension factor (16k * 8 = 128k ≈ 131k)
MODEL_CONFIGS = {
    "v2": [(TRAIN_CTX, 512, 6), (TRAIN_CTX, 512, 8), (TRAIN_CTX, 512, 12)],
    "v0-allswa-4l": [(TRAIN_CTX, 512, 6), (TRAIN_CTX, 512, 8), (TRAIN_CTX, 512, 12)],
    "v0-allswa-3l": [(TRAIN_CTX, 512, 6), (TRAIN_CTX, 512, 8), (TRAIN_CTX, 512, 12)],
    "v0-allswa-2l": [(TRAIN_CTX, 512, 6), (TRAIN_CTX, 512, 8), (TRAIN_CTX, 512, 12)],
    "v0-allswa-1l": [(TRAIN_CTX, 512, 6), (TRAIN_CTX, 512, 8), (TRAIN_CTX, 512, 12)],
    "v0": [(TRAIN_CTX, 512, 6), (TRAIN_CTX, 512, 8), (TRAIN_CTX, 512, 12)],
    "v0-d192": [(TRAIN_CTX, 192, 6), (TRAIN_CTX, 192, 8), (TRAIN_CTX, 192, 12)],
    "hybrid": [(TRAIN_CTX, 512, 6), (TRAIN_CTX, 512, 8), (TRAIN_CTX, 512, 12)],
    "composition": [(TRAIN_CTX, 512, 6), (TRAIN_CTX, 512, 8), (TRAIN_CTX, 512, 12)],
}

# Default: smoke test (100K tokens, 1 config per model).
# Use --total-tokens N for longer runs.

# YaRN context extension defaults for 131k training.
# Train at 16k with 8x extension → 131k effective context.
# This is ~18x faster than raw 131k training on CPU.
# NTK-by-parts is the best method (dimension-wise frequency ramp).
YARN_FACTOR = 8.0  # 131k / 16k training context ≈ 8x extension
YARN_MODE = "ntk_by_parts"  # best: dimension-wise ramp (YaRN ICLR 2024)
EXTENSION_MODE = "training"  # apply during training, not just inference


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
    yarn_factor: float | None = None,
    yarn_mode: str | None = None,
    extension_mode: str | None = None,
    wandb_offline: bool = False,
) -> list[str]:
    """Build the CLI command for one grid point."""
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

    if wandb_offline:
        cmd.append("--wandb-offline")

    if compile:
        cmd.extend(["--compile"])

    if min_tok_s is not None:
        cmd.extend(["--min-tok-s", str(min_tok_s)])

    # YaRN context extension flags
    if yarn_factor is not None:
        cmd.extend(["--yarn-factor", str(yarn_factor)])
    if yarn_mode is not None:
        cmd.extend(["--yarn-mode", yarn_mode])
    if extension_mode is not None:
        cmd.extend(["--extension-mode", extension_mode])

    # Add model-specific overrides
    overrides = MODEL_OVERRIDES.get(model, {})
    for flag, val in overrides.items():
        arg_name = flag.replace("_", "-")
        if isinstance(val, bool) and val:
            cmd.append(f"--{arg_name}")
        elif isinstance(val, (int, float)):
            cmd.extend([f"--{arg_name}", str(val)])

    # Data source — default to 131k synthetic data
    if data_file:
        cmd.extend(["--data-source", "local", "--data-file", data_file])
    else:
        cmd.extend([
            "--data-source", "local",
            "--data-file",
            str(Path(__file__).resolve().parent.parent / "tinylab" / "data" / "synthetic_131k.jsonl"),
        ])

    # Disable epoch-based training; use total_tokens only
    cmd.extend(["--num-epochs", "0"])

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
    output_dir: str = "tinylab/logs",
    yarn_factor: float | None = None,
    yarn_mode: str | None = None,
    extension_mode: str | None = None,
    wandb_offline: bool = False,
) -> dict:
    """Run one config and return results."""
    cmd = build_command(
        model, total_tokens, seq_len, d_model, n_layers,
        dtype, lr, warmup, wandb_project, data_file,
        compile, experiment_idx, min_tok_s,
        yarn_factor=yarn_factor, yarn_mode=yarn_mode, extension_mode=extension_mode,
        wandb_offline=wandb_offline,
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

    log_file = f"{output_dir}/train_131k_{run_name}_{experiment_idx}.log"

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
            "OMP_NUM_THREADS": str(_CORES),
            "MKL_NUM_THREADS": str(_CORES),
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
                print(f"\n\u26a0\ufe0f  HANG DETECTED: no log output for {HANG_TIMEOUT}s after {time.time() - start:.0f}s")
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

    # Parse final loss and throughput from log
    final_loss = None
    throughput = None
    if os.path.exists(log_file):
        with open(log_file) as f:
            lines = f.readlines()
        for line in reversed(lines):
            if "Step" in line and "Loss" in line:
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
    parser = argparse.ArgumentParser(description="Train global-mixing models at 131k context")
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
    parser.add_argument("--yarn-factor", type=float, default=YARN_FACTOR,
                        help=f"YaRN context extension factor (default: {YARN_FACTOR})")
    parser.add_argument("--yarn-mode", type=str, default=YARN_MODE,
                        choices=["ntk", "ntk_by_parts"],
                        help=f"YaRN mode: ntk (simple) or ntk_by_parts (dimension-wise ramp) (default: {YARN_MODE})")
    parser.add_argument("--extension-mode", type=str, default=EXTENSION_MODE,
                        choices=["auto", "training", "inference", "both"],
                        help=f"When to apply extension: auto/training/inference/both (default: {EXTENSION_MODE})")
    parser.add_argument("--skip", nargs="+", default=[],
                        help="Models to skip")
    parser.add_argument("--smoke", action="store_true",
                        help="Quick smoke test: 100K tokens, 1 config per model")
    parser.add_argument("--output-dir", default=None,
                        help="Output directory for logs (default: tinylab/logs)")
    parser.add_argument("--wandb-offline", action="store_true",
                        help="Run W&B in offline mode (no network)")
    args = parser.parse_args()

    # Auto-generate wandb project
    if args.wandb_project is None:
        tokens_m = args.total_tokens // 1_000_000
        args.wandb_project = f"train-131k-{tokens_m}M" if tokens_m > 0 else f"train-131k-smoke"

    print(f"\n{'=' * 70}")
    print(f"TRAIN 131K CONTEXT: {len(TRAIN_131K_MODELS)} global-mixing models")
    print(f"Tokens per run: {args.total_tokens:,}")
    print(f"{'=' * 70}")

    # Build grid points
    output_dir = args.output_dir or "tinylab/logs"
    grid_points = []
    for cfg_model in TRAIN_131K_MODELS:
        if cfg_model in args.skip:
            continue
        configs = MODEL_CONFIGS.get(cfg_model, [(131072, 512, 6)])
        if args.smoke:
            # Smoke: one config per model
            configs = [configs[0]]
        for seq_len, d_model, n_layers in configs:
            grid_points.append({
                "model": cfg_model,
                "total_tokens": args.total_tokens,
                "seq_len": seq_len,
                "d_model": d_model,
                "n_layers": n_layers,
                "dtype": args.dtype,
                "lr": args.lr,
                "warmup": args.warmup,
                "wandb_project": args.wandb_project,
                "data_file": args.data_file,
                "compile": args.compile,
                "min_tok_s": args.min_tok_s,
                "yarn_factor": args.yarn_factor,
                "yarn_mode": args.yarn_mode,
                "extension_mode": args.extension_mode,
                "wandb_offline": args.wandb_offline,
                "output_dir": output_dir,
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
        print(f"\n\u26a0\ufe0f  {len(hung)} runs did not complete cleanly.")
        for r in hung:
            print(f"  - {r['run_name']}: exit={r['exit_code']}, log={r['log_file']}")
    else:
        print(f"\n\u2705 All {len(results)} runs completed successfully.")


if __name__ == "__main__":
    main()
