"""Parallel grid runner for M2R experiments.

Launches experiments from a YAML config with a configurable concurrency
limit. Tracks results and writes grid_metrics.jsonl when done.

Usage::

    python -m tinylab.bench.runners.parallel_grid --config bench/experiments_grid_reduced.yaml --total-tokens 250000 --workers 4

"""

from __future__ import annotations

import argparse
import json
import os
import signal
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml


def run_single_experiment(
    exp: dict[str, Any],
    exp_index: int,
    wandb_project: str,
    global_data_source: str | None = None,
    global_data_file: str | None = None,
) -> dict[str, Any]:
    """Run a single experiment and return its result dict."""
    name = exp.get("name", f"exp-{exp_index}")
    model_type = exp.get("model", "unknown")

    # Build CLI args
    args: list[str] = []
    if exp.get("dtype"):
        args.extend(["--dtype", str(exp["dtype"])])
    if exp.get("use_checkpointing"):
        args.append("--use-checkpointing")
    if exp.get("compile"):
        args.append("--compile")
    if exp.get("wandb_offline"):
        args.append("--wandb-offline")
    if exp.get("seq_len_cap"):
        args.extend(["--seq-len-cap", str(exp["seq_len_cap"])])
    if exp.get("seq_len"):
        args.extend(["--seq-len", str(exp["seq_len"])])
    if exp.get("total_tokens"):
        args.extend(["--total-tokens", str(exp["total_tokens"])])
    if exp.get("tokens_per_step"):
        args.extend(["--tokens-per-step", str(exp["tokens_per_step"])])
    if exp.get("lr"):
        args.extend(["--lr", str(exp["lr"])])
    if exp.get("warmup"):
        args.extend(["--warmup", str(exp["warmup"])])
    if exp.get("weight_decay"):
        args.extend(["--weight-decay", str(exp["weight_decay"])])
    if exp.get("grad_clip"):
        args.extend(["--grad-clip", str(exp["grad_clip"])])
    if exp.get("tokenizer_type"):
        args.extend(["--tokenizer-type", str(exp["tokenizer_type"])])

    args.extend(["--model", str(model_type)])
    args.extend(["--wandb-project", wandb_project])
    args.extend(["--wandb-dir", "wandb-data"])

    # Build run slug from name + key params
    slug_parts = [name]
    for key in ("d_model", "n_layers", "window", "dff", "seq_len", "lr"):
        val = exp.get(key)
        if val is not None:
            slug_parts.append(f"{key}{val}")
    run_slug = "-".join(slug_parts)
    args.extend(["--wandb-run-name", run_slug])

    # Data
    data_source = global_data_source or exp.get("data_source") or "local"
    args.extend(["--data-source", data_source])
    data_file = global_data_file or exp.get("data_file")
    if data_file:
        args.extend(["--data-file", str(data_file)])

    # Model params
    for key in ("prelude_layers", "core_blocks", "loop_r", "coda_layers",
                 "encoder_layers", "decoder_layers", "readout", "dff",
                 "window", "d_state", "act", "layer_types"):
        val = exp.get(key)
        if val is not None:
            if isinstance(val, list):
                args.extend([f"--{key}", ",".join(str(v) for v in val)])
            else:
                args.extend([f"--{key}", str(val)])

    # Coconut
    if exp.get("coconut"):
        args.append("--coconut")
    if exp.get("latent_tokens"):
        args.extend(["--latent-tokens", str(exp["latent_tokens"])])

    # FPRM
    if exp.get("fprm"):
        args.append("--fprm")
    for key in ("fp_thresh", "max_iter"):
        if exp.get(key):
            args.extend([f"--{key}", str(exp[key])])
    for key in ("training_mode", "stepsize", "stepsize_decay", "decay_patience",
                 "init_std"):
        if exp.get(key) is not None:
            args.extend([f"--{key}", str(exp[key])])

    # Reasoning mode
    if exp.get("reasoning_mode"):
        args.append("--reasoning-mode")
    for key in ("thought_min_len", "thought_max_len", "thought_temperature",
                 "thought_top_p", "reinforce_baseline", "reinforce_baseline_alpha",
                 "reinforce_advantage_clip", "reinforce_lambda", "reinforcement_weight",
                 "thought_min_length", "thought_max_length", "top_p"):
        val = exp.get(key)
        if val is not None:
            arg_key = key.replace("_", "-")
            if "think" in key:
                arg_key = arg_key.replace("thought", "think")
            args.extend([f"--{arg_key}", str(val)])

    # Other
    if exp.get("moe_routing"):
        args.append("--moe-routing")
    if exp.get("moe_routes"):
        args.extend(["--moe-routes", str(exp["moe_routes"])])
    if exp.get("fixed_init"):
        args.append("--fixed-init")
    if exp.get("sliding_window"):
        args.extend(["--sliding-window", str(exp["sliding_window"])])

    # Throughput sampling
    if exp.get("throughput_sample_every") is not None:
        args.extend(["--throughput-sample-every", str(exp["throughput_sample_every"])])

    full_cmd = [sys.executable, "-m", "tinylab.train", *args]

    start = time.time()
    try:
        proc = subprocess.Popen(
            full_cmd,
            start_new_session=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env={
                **os.environ,
                "OMP_NUM_THREADS": str(os.cpu_count()),
                "MKL_NUM_THREADS": str(os.cpu_count()),
                "OPENBLAS_NUM_THREADS": str(os.cpu_count()),
                "NUMEXPR_NUM_THREADS": str(os.cpu_count()),
                "VECLIB_MAXIMUM_THREADS": str(os.cpu_count()),
                "PYTHONUNBUFFERED": "1",
            },
        )
        stdout_data, stderr_data = proc.communicate()
        exit_code = proc.returncode
    except Exception as exc:
        print(f"ERROR running {name}: {exc}", file=sys.stderr)
        exit_code = 1

    elapsed = time.time() - start

    # Harvest metrics
    metrics: dict[str, Any] | None = None
    if exit_code == 0:
        metrics_file = Path("wandb-data") / f"metrics-{run_slug}.json"
        if metrics_file.exists():
            try:
                with open(metrics_file) as f:
                    metrics = json.load(f)
                if metrics:
                    metrics["name"] = name
            except (json.JSONDecodeError, KeyError):
                pass

    return {
        "name": name,
        "model": model_type,
        "exit_code": exit_code,
        "elapsed_seconds": elapsed,
        "success": exit_code == 0,
        "metrics": metrics,
        "run_slug": run_slug,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Parallel M2R grid runner")
    parser.add_argument("--config", type=str, default="bench/experiments_grid_reduced.yaml")
    parser.add_argument("--mode", type=str, default="parallel", choices=["serial", "parallel"],
                        help="Run mode: serial (one at a time) or parallel (N concurrent)")
    parser.add_argument("--workers", type=int, default=4, help="Max concurrent experiments (parallel mode only)")
    parser.add_argument("--dry-run", action="store_true", default=False)
    parser.add_argument("--total-tokens", type=int, default=None)
    parser.add_argument("--throughput-sample-every", type=int, default=None, help="Sample throughput every N steps")
    parser.add_argument("--output-dir", type=str, default="bench/output", help="Output directory for metrics")
    args = parser.parse_args()

    config_path = Path(args.config)
    if not config_path.exists():
        print(f"ERROR: Config file not found: {config_path}")
        sys.exit(1)

    with open(config_path) as f:
        yaml_config = yaml.safe_load(f)

    experiments = yaml_config.get("experiments", [])
    global_data_source = yaml_config.get("data_source")
    global_data_file = yaml_config.get("data_file")

    if args.total_tokens:
        for exp in experiments:
            exp["total_tokens"] = args.total_tokens

    if not experiments:
        print(f"ERROR: No experiments in {config_path}")
        sys.exit(1)

    print(f"Loaded {len(experiments)} experiment(s) from {config_path}")
    print(f"Workers: {args.workers}")

    # W&B project
    utc_ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    actual_tokens = experiments[0].get("total_tokens") or 20_000_000
    token_label = f"{actual_tokens // 1_000_000}m" if actual_tokens >= 1_000_000 else f"{actual_tokens // 1_000}k"
    default_project = experiments[0].get("wandb_project") or "m2r-gridbench"
    grid_project = f"{default_project}-{token_label}-{utc_ts}"
    print(f"Grid W&B project: {grid_project}")
    print(f"Mode: {args.mode}, Workers: {args.workers}")

    if args.dry_run:
        for exp in experiments:
            print(f"\n--- {exp['name']} ---")
        return

    # Run in parallel using threads (each thread launches a subprocess)
    results: list[dict[str, Any]] = []
    log_path = Path(args.output_dir) / "grid_run.log"
    log_path.parent.mkdir(parents=True, exist_ok=True)

    # Clear previous log and metrics
    if log_path.exists():
        log_path.unlink()
    jsonl_path = Path(args.output_dir) / "grid_metrics.jsonl"
    if jsonl_path.exists():
        jsonl_path.unlink()

    start_time = time.time()

    def log_and_print(line: str) -> None:
        """Write to log file and print."""
        with open(log_path, "a") as lf:
            lf.write(line + "\n")
        print(line)

    if args.mode == "parallel":
        with ThreadPoolExecutor(max_workers=args.workers) as executor:
            future_to_exp = {}
            for i, exp in enumerate(experiments):
                if exp.get("disabled"):
                    log_and_print(f"[SKIPPED] {exp['name']} (disabled)")
                    results.append({
                        "name": exp["name"], "model": exp.get("model", "?"),
                        "exit_code": 0, "elapsed_seconds": 0, "success": True,
                        "metrics": None, "run_slug": exp["name"],
                    })
                    continue
                future = executor.submit(
                    run_single_experiment, exp, i, grid_project,
                    global_data_source, global_data_file,
                )
                future_to_exp[future] = exp

            for future in as_completed(future_to_exp):
                exp = future_to_exp[future]
                try:
                    result = future.result()
                except Exception as exc:
                    log_and_print(f"ERROR in {exp['name']}: {exc}")
                    result = {
                        "name": exp["name"], "model": exp.get("model", "?"),
                        "exit_code": 1, "elapsed_seconds": 0, "success": False,
                        "metrics": None, "run_slug": exp["name"],
                    }
                results.append(result)
                status = "PASS" if result["success"] else "FAIL"
                elapsed_str = f"{result['elapsed_seconds']:6.1f}s"
                log_and_print(f"Experiment {exp['name']} completed in {elapsed_str}")

    elif args.mode == "serial":
        for i, exp in enumerate(experiments):
            if exp.get("disabled"):
                log_and_print(f"[SKIPPED] {exp['name']} (disabled)")
                results.append({
                    "name": exp["name"], "model": exp.get("model", "?"),
                    "exit_code": 0, "elapsed_seconds": 0, "success": True,
                    "metrics": None, "run_slug": exp["name"],
                })
                continue
            result = run_single_experiment(exp, i, grid_project,
                                           global_data_source, global_data_file)
            results.append(result)
            status = "PASS" if result["success"] else "FAIL"
            elapsed_str = f"{result['elapsed_seconds']:6.1f}s"
            log_and_print(f"Experiment {exp['name']} {status} ({elapsed_str})")
    else:
        print(f"Unknown mode: {args.mode}")
        sys.exit(1)

    elapsed_total = time.time() - start_time
    print(f"\nTotal time: {elapsed_total:.0f}s")

    total_success = sum(1 for r in results if r["success"])
    total_run = len(results)
    print(f"\n{total_success}/{total_run} experiments succeeded")

    # Write grid_metrics.jsonl
    jsonl_path = Path(args.output_dir) / "grid_metrics.jsonl"
    existing_keys: set[str] = set()
    if jsonl_path.exists():
        with open(jsonl_path) as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        entry = json.loads(line)
                        existing_keys.add(entry.get("run_slug") or entry.get("name"))
                    except json.JSONDecodeError:
                        pass

    with open(jsonl_path, "a") as f:
        for r in results:
            slug = r.get("run_slug") or r["name"]
            if slug in existing_keys:
                continue
            entry = {
                "name": r["name"],
                "model": r["model"],
                "status": "success" if r["success"] else "failed",
                "elapsed_seconds": r["elapsed_seconds"],
            }
            if r["metrics"]:
                entry.update(r["metrics"])
            f.write(json.dumps(entry) + "\n")
            existing_keys.add(slug)

    new_count = sum(1 for r in results if (r.get("run_slug") or r["name"]) not in existing_keys)
    if new_count > 0:
        print(f"Wrote {new_count} new entry(s) to {jsonl_path}")
    else:
        print(f"Grid metrics written to {jsonl_path}")

    # Don't exit with error on failures
    if total_success != total_run:
        print(f"\nWARNING: {total_run - total_success}/{total_run} experiment(s) failed.")


if __name__ == "__main__":
    main()
