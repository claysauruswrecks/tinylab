#!/usr/bin/env python3
"""Grid sweep: train ALL registered model variants across a param grid.

Usage:
    python tinylab/scripts/train_all.py [--total-tokens 50000000] [--workers 1]

Spawns one subprocess per config, waits for each to finish, then prints
a summary table.

Default grid:
  models: v0, v1, v2, hybrid, lotus, codi, simcot, composition,
           v0-coconut, v0-fprm, v0-rlt, v0-looped-sandwich,
           v0-allswa, v0-d192, v0-allswa-1l, v0-allswa-2l,
           v0-allswa-2l-d128, v0-allswa-2l-d192, v0-allswa-2l-w64,
           v0-allswa-2l-w128, v0-allswa-2l-w128-f1024,
           v0-allswa-2l-f1024, v0-allswa-3l, v0-allswa-3l-w128,
           v0-allswa-4l, v0-allswa-6l-d192
  tokenizers: auto-selected per model from catalog
  seq_lens: 4096, 16384
  d_models: 128, 256
  n_layers: 1, 2, 6
  total_tokens: 50M (default, overridable via --total-tokens)
"""

from __future__ import annotations

import argparse
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

from ..bench.runners.launch import build_run_slug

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

# All model types registered in train.py MODEL_REGISTRY + LAYER_VARIANTS
ALL_MODELS = [
    "v0",
    "v1",
    "v2",
    "hybrid",
    "lotus",
    "codi",
    "simcot",
    "composition",
    "v0-coconut",
    "v0-fprm",
    "v0-rlt",
    "v0-looped-sandwich",
    "v0-allswa",
    "v0-d192",
    "v0-allswa-1l",
    "v0-allswa-2l",
    "v0-allswa-3l",
    "v0-allswa-4l",
    "v0-allswa-2l-d128",
    "v0-allswa-2l-d192",
    "v0-allswa-2l-w64",
    "v0-allswa-2l-w128",
    "v0-allswa-2l-w128-f1024",
    "v0-allswa-2l-f1024",
    "v0-allswa-3l-w128",
    "v0-allswa-6l-d192",
]

# Model-specific overrides (special kwargs)
MODEL_OVERRIDES = {
    "v0-coconut": {"coconut": True, "latent_tokens": 8},
    "v0-fprm": {
        "fprm": True,
        "max_iter": 64,
        "fp_thresh": 1e-4,
        "stepsize": 0.01,
        "stepsize_decay": 0.99,
        "init_std": 0.02,
        "decay_patience": 3,
    },
    "v0-rlt": {},
    "v0-looped-sandwich": {
        "prelude_layers": 2,
        "core_blocks": 4,
        "loop_r": 4,
        "coda_layers": 2,
    },
    "lotus": {"n_chains": 4},
    "codi": {"discovery_lambda": 0.1},
    "simcot": {"d_mem": 256},
    "composition": {"n_rounds": 3, "n_experts": 4, "depth_scale": 0.1},
}

# Models that should NOT be in the grid (too expensive or experimental)
SKIP_MODELS = {
    "v0-fprm",  # FPRM is slow, manual tuning
    "v0-looped-sandwich",  # Sandwich is very expensive
}

# Per-model grid overrides: which (seq_len, d_model, n_layers) combos are valid
# Key: model name -> list of (seq_len, d_model, n_layers) tuples
# If a model is not in this dict, it uses the default grid params
MODEL_CONFIGS = {
    "v0": [(4096, 128, 1), (4096, 256, 1), (4096, 128, 2), (4096, 128, 6)],
    "v1": [(4096, 128, 1)],  # v1 needs specific layer config, only 1 layer works
    "v2": [(4096, 128, 1)],  # v2 needs specific layer config
    "hybrid": [(4096, 128, 1)],  # hybrid needs specific layer config
    "lotus": [(4096, 128, 1)],  # lotus needs specific layer config
    "codi": [(4096, 128, 1)],  # codi needs specific layer config
    "simcot": [(4096, 128, 1)],  # simcot needs specific layer config
    "composition": [(4096, 128, 1)],  # composition needs specific layer config
    "v0-coconut": [(4096, 128, 1), (4096, 256, 1), (4096, 128, 2)],  # coconut variants
    "v0-allswa": [(4096, 128, 1), (4096, 256, 2)],  # allswa variants
    "v0-allswa-1l": [(4096, 128, 1)],
    "v0-allswa-2l": [(4096, 128, 2), (4096, 256, 2)],
    "v0-allswa-3l": [(4096, 128, 3)],
    "v0-allswa-4l": [(4096, 128, 4)],
    "v0-allswa-2l-d128": [(4096, 128, 2)],
    "v0-allswa-2l-d192": [(4096, 192, 2)],
    "v0-allswa-2l-w64": [(4096, 64, 2)],
    "v0-allswa-2l-w128": [(4096, 128, 2)],
    "v0-allswa-2l-w128-f1024": [(4096, 128, 2)],
    "v0-allswa-2l-f1024": [(4096, 128, 2)],
    "v0-allswa-3l-w128": [(4096, 128, 3)],
    "v0-allswa-6l-d192": [(4096, 192, 6)],
    "v0-d192": [(4096, 192, 1)],
    "v0-rlt": [(4096, 128, 1)],  # RLT needs specific config
}

# 100M train-all: only v0-coconut is fast enough on CPU (~321K tok/s)
# Standard v0 is ~1500x slower (~209 tok/s) and would take ~93 hours for 100M
TRAIN_ALL_MODEL = "v0-coconut"

# Coconut-focused grid for rapid iteration (all fast models)
COCONUT_GRID = [
    {"model": "v0-coconut", "d_model": 128, "n_layers": 1, "latent_tokens": 8},
    {"model": "v0-coconut", "d_model": 256, "n_layers": 1, "latent_tokens": 8},
    {"model": "v0-coconut", "d_model": 128, "n_layers": 2, "latent_tokens": 8},
    {"model": "v0-coconut", "d_model": 128, "n_layers": 1, "latent_tokens": 4},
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

    if compile:
        cmd.extend(["--compile"])

    if min_tok_s is not None:
        cmd.extend(["--min-tok-s", str(min_tok_s)])

    # Add model-specific overrides
    overrides = MODEL_OVERRIDES.get(model, {})
    for flag, val in overrides.items():
        arg_name = flag.replace("_", "-")
        if isinstance(val, bool) and val:
            cmd.append(f"--{arg_name}")
        elif isinstance(val, (int, float)):
            cmd.extend([f"--{arg_name}", str(val)])

    # Data source — default to Nemotron pretrain pipeline
    # Legacy: LC-Chat is available via --dataset-name littlelearner/LittleCurriculum-Chat
    if data_file:
        cmd.extend(["--data-source", "local", "--data-file", data_file])
    else:
        cmd.extend(
            [
                "--data-source",
                "huggingface",
                "--dataset-name",
                "nvidia/Nemotron-Pretraining-Specialized-v1.1",
                "--dataset-config",
                "Nemotron-Pretraining-Formal-Logic",
            ]
        )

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
        model,
        total_tokens,
        seq_len,
        d_model,
        n_layers,
        dtype,
        lr,
        warmup,
        wandb_project,
        data_file,
        compile,
        experiment_idx,
        min_tok_s,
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
    log_file = f"tinylab/logs/train_grid_{run_name}_{experiment_idx}.log"

    print(f"\n{'=' * 70}")
    print(f"RUN: {run_name} (idx={experiment_idx})")
    print(f"{'=' * 70}")
    print(f"CMD: {' '.join(cmd)}")
    print(f"LOG: {log_file}")

    start = time.time()
    # Open log file unbuffered so child process output appears in real time
    log_fh = open(log_file, "w", buffering=1)  # line-buffered

    # Use process groups so we can kill the entire child tree on Ctrl-C.
    # This is critical on macOS where child processes (PyTorch/BLAS) spend
    # long periods in C-level code that doesn't check Python signals.
    proc = subprocess.Popen(
        cmd,
        stdout=log_fh,
        stderr=subprocess.STDOUT,
        cwd=str(Path(__file__).resolve().parent.parent.parent),
        env={
            **os.environ,
            "OMP_NUM_THREADS": "16",
            "MKL_NUM_THREADS": "16",
            "PYTHONUNBUFFERED": "1",
        },
        start_new_session=True,  # new process group
    )

    def _handle_sigint(signum, frame):
        """Kill the entire child process group on Ctrl-C."""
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
        exit_code = proc.wait()
    finally:
        log_fh.close()
        signal.signal(signal.SIGINT, old_handler)

    elapsed = time.time() - start

    # Parse final loss from log
    final_loss = None
    if os.path.exists(log_file):
        with open(log_file) as f:
            lines = f.readlines()
        for line in reversed(lines):
            if "Step" in line and "Loss" in line:
                # Extract loss value
                import re

                m = re.search(r"Loss\s+([\d.]+)", line)
                if m:
                    final_loss = float(m.group(1))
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
        "status": "ok" if exit_code == 0 else "failed",
    }


def main():
    parser = argparse.ArgumentParser(description="Grid sweep all models")
    parser.add_argument(
        "--total-tokens",
        type=int,
        default=50_000_000,
        help="Total training tokens per run",
    )
    parser.add_argument("--workers", type=int, default=1, help="Number of parallel workers (default: 1)")
    parser.add_argument(
        "--models",
        nargs="+",
        default=None,
        help="Specific models to run (default: all)",
    )
    parser.add_argument(
        "--seq-lens",
        nargs="+",
        type=int,
        default=[4096, 16384],
        help="Sequence lengths to sweep",
    )
    parser.add_argument(
        "--d-models",
        nargs="+",
        type=int,
        default=[128, 256],
        help="d_model values to sweep",
    )
    parser.add_argument(
        "--n-layers",
        nargs="+",
        type=int,
        default=[1, 2, 6],
        help="n_layers values to sweep",
    )
    parser.add_argument("--dtype", default="bf16", choices=["bf16", "fp32"], help="Training dtype")
    parser.add_argument("--lr", type=float, default=3e-4, help="Learning rate")
    parser.add_argument("--warmup", type=int, default=2000, help="Warmup steps")
    parser.add_argument(
        "--wandb-project",
        default=None,
        help="W&B project name (auto-generated from total_tokens if omitted)",
    )
    parser.add_argument("--data-file", default=None, help="Local parquet file path")
    parser.add_argument("--compile", action="store_true", help="Enable torch.compile")
    parser.add_argument(
        "--min-tok-s",
        type=float,
        default=None,
        help="Stop training if throughput drops below this tok/s threshold",
    )
    parser.add_argument("--skip", nargs="+", default=[], help="Models to skip")
    parser.add_argument(
        "--coconut-grid",
        action="store_true",
        help="Use focused coconut grid (d_model, n_layers, latent_tokens)",
    )
    parser.add_argument(
        "--smoke",
        action="store_true",
        help="Quick smoke test: 100K tokens, all models, single config",
    )
    args = parser.parse_args()

    # Auto-generate wandb project from total_tokens if not specified
    if args.wandb_project is None:
        tokens_m = args.total_tokens // 1_000_000
        args.wandb_project = f"m2r-{tokens_m}M"
    wandb_project = args.wandb_project

    # Determine models to run
    if args.smoke:
        # Quick smoke test: all models, single config, 100K tokens
        print(f"\n{'=' * 70}")
        print(f"SMOKE TEST: {len(ALL_MODELS) - len(SKIP_MODELS)} models, 100K tokens each")
        print(f"{'=' * 70}")
        grid_points = []
        models = [m for m in ALL_MODELS if m not in SKIP_MODELS and m not in args.skip]
        for model in models:
            grid_points.append(
                {
                    "model": model,
                    "total_tokens": 100_000,
                    "seq_len": 4096,
                    "d_model": 128,
                    "n_layers": 1,
                    "dtype": args.dtype,
                    "lr": args.lr,
                    "warmup": args.warmup,
                    "wandb_project": wandb_project,
                    "data_file": args.data_file,
                    "compile": args.compile,
                    "min_tok_s": args.min_tok_s,
                }
            )
    elif args.coconut_grid:
        # Use focused coconut grid with specific hyperparameters
        print(f"\n{'=' * 70}")
        print(f"COCONUT GRID: {len(COCONUT_GRID)} configurations")
        print(f"{'=' * 70}")
        grid_points = []
        models = [cfg["model"] for cfg in COCONUT_GRID]
        for cfg in COCONUT_GRID:
            grid_points.append(
                {
                    "model": cfg["model"],
                    "total_tokens": args.total_tokens,
                    "seq_len": args.seq_lens[0],  # Use first seq_len
                    "d_model": cfg["d_model"],
                    "n_layers": cfg["n_layers"],
                    "dtype": args.dtype,
                    "lr": args.lr,
                    "warmup": args.warmup,
                    "wandb_project": wandb_project,
                    "data_file": args.data_file,
                    "compile": args.compile,
                    "min_tok_s": args.min_tok_s,
                }
            )
    elif args.models:
        models = args.models
        grid_points = []
        for model in models:
            if model in SKIP_MODELS or model in args.skip:
                continue
            # Use model-specific configs if available, otherwise use defaults
            if model in MODEL_CONFIGS:
                configs = MODEL_CONFIGS[model]
                for seq_len, d_model, n_layers in configs:
                    grid_points.append(
                        {
                            "model": model,
                            "total_tokens": args.total_tokens,
                            "seq_len": seq_len,
                            "d_model": d_model,
                            "n_layers": n_layers,
                            "dtype": args.dtype,
                            "lr": args.lr,
                            "warmup": args.warmup,
                            "wandb_project": wandb_project,
                            "data_file": args.data_file,
                            "compile": args.compile,
                            "min_tok_s": args.min_tok_s,
                        }
                    )
            else:
                for seq_len in args.seq_lens:
                    for d_model in args.d_models:
                        for n_layers in args.n_layers:
                            grid_points.append(
                                {
                                    "model": model,
                                    "total_tokens": args.total_tokens,
                                    "seq_len": seq_len,
                                    "d_model": d_model,
                                    "n_layers": n_layers,
                                    "dtype": args.dtype,
                                    "lr": args.lr,
                                    "warmup": args.warmup,
                                    "wandb_project": wandb_project,
                                    "data_file": args.data_file,
                                    "compile": args.compile,
                                    "min_tok_s": args.min_tok_s,
                                }
                            )
    else:
        # Default: sweep ALL models (not just v0-coconut)
        models = ALL_MODELS
        models = [m for m in models if m not in SKIP_MODELS and m not in args.skip]
        grid_points = []
        for model in models:
            # Use model-specific configs if available, otherwise use defaults
            if model in MODEL_CONFIGS:
                configs = MODEL_CONFIGS[model]
                for seq_len, d_model, n_layers in configs:
                    grid_points.append(
                        {
                            "model": model,
                            "total_tokens": args.total_tokens,
                            "seq_len": seq_len,
                            "d_model": d_model,
                            "n_layers": n_layers,
                            "dtype": args.dtype,
                            "lr": args.lr,
                            "warmup": args.warmup,
                            "wandb_project": wandb_project,
                            "data_file": args.data_file,
                            "compile": args.compile,
                            "min_tok_s": args.min_tok_s,
                        }
                    )
            else:
                for seq_len in args.seq_lens:
                    for d_model in args.d_models:
                        for n_layers in args.n_layers:
                            grid_points.append(
                                {
                                    "model": model,
                                    "total_tokens": args.total_tokens,
                                    "seq_len": seq_len,
                                    "d_model": d_model,
                                    "n_layers": n_layers,
                                    "dtype": args.dtype,
                                    "lr": args.lr,
                                    "warmup": args.warmup,
                                    "wandb_project": wandb_project,
                                    "data_file": args.data_file,
                                    "compile": args.compile,
                                    "min_tok_s": args.min_tok_s,
                                }
                            )

    print(f"\n{'=' * 70}")
    if args.smoke:
        print(f"SMOKE SWEEP: {len(grid_points)} configurations (100K tokens each)")
    else:
        print(f"GRID SWEEP: {len(grid_points)} configurations")
    print(f"Models: {len(models)}")
    if args.smoke:
        print("Tokens per run: 100,000")
    else:
        print(f"Total tokens: {args.total_tokens:,}")
    print(f"{'=' * 70}")

    # Run sequentially (workers=1) or in parallel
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
        print(
            f"\n[{i + 1}/{len(grid_points)}] {result['run_name']}: "
            f"exit={result['exit_code']}, loss={result['final_loss']}, "
            f"time={result['elapsed_s']:.0f}s"
        )

    if interrupted:
        print("\n\nGrid sweep interrupted by user (Ctrl-C).")

    # Print summary table
    print(f"\n{'=' * 70}")
    print("SUMMARY")
    print(f"{'=' * 70}")
    print(f"{'Model':<30} {'Status':<8} {'Final Loss':<12} {'Time':<10}")
    print("-" * 60)
    for r in results:
        loss_str = f"{r['final_loss']:.4f}" if r["final_loss"] is not None else "N/A"
        time_str = f"{r['elapsed_s']:.0f}s"
        print(f"{r['run_name']:<30} {r['status']:<8} {loss_str:<12} {time_str:<10}")

    ok = sum(1 for r in results if r["status"] == "ok")
    fail = sum(1 for r in results if r["status"] == "failed")
    print(f"\nTotal: {len(results)} | OK: {ok} | Failed: {fail}")

    # Save results to JSON
    import json

    results_file = "tinylab/logs/grid_results.json"
    with open(results_file, "w") as f:
        json.dump(results, f, indent=2, default=str)
    print(f"Results saved to {results_file}")


if __name__ == "__main__":
    main()
