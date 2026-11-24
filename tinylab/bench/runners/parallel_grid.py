"""Parallel grid runner for M2R experiments.

Launches experiments from a YAML config with a configurable concurrency
limit. Tracks results and writes grid_metrics.jsonl when done.

Usage::

    python -m tinylab.bench.runners.parallel_grid --config tinylab/bench/experiments_grid_reduced.yaml --total-tokens 250000 --workers 4

"""

from __future__ import annotations

import argparse
import json
import os
import signal
import subprocess
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

from .experiment_def import ExperimentDef
from .launch import build_run_slug


# Module-level list for signal handler to kill all child procs
_all_procs: list[subprocess.Popen] = []
_all_lock = threading.Lock()


def run_single_experiment(
    exp: ExperimentDef | dict[str, Any],
    exp_index: int,
    wandb_project: str,
    global_data_source: str | None = None,
    global_data_file: str | None = None,
) -> dict[str, Any]:
    """Run a single experiment and return its result dict."""
    name = exp.get("name") if isinstance(exp, dict) else exp.name
    model_type = exp.get("model", "unknown") if isinstance(exp, dict) else exp.model

    import sys as _sys
    _sys.stderr.flush()
    print(f"  [exp {exp_index}] Starting: {name}", file=sys.stderr, flush=True)

    # Convert dict to ExperimentDef if needed for build_run_slug
    if isinstance(exp, dict):
        exp_def = ExperimentDef.from_dict(exp)
    else:
        exp_def = exp

    # Build CLI args using launch.py's build_train_args for consistency
    from .launch import build_train_args
    cli_args = build_train_args(exp_def, wandb_project, global_data_source, global_data_file)
    print(f"  [exp {exp_index}] CLI args ({len(cli_args)} flags)", file=sys.stderr, flush=True)

    # Canonical run slug (same as what the training loop writes)
    run_slug = build_run_slug(exp_def)
    print(f"  [exp {exp_index}] Run slug: {run_slug}", file=sys.stderr, flush=True)

    full_cmd = [sys.executable, "-m", "tinylab.train", *cli_args]
    print(f"  [exp {exp_index}] Launching subprocess...", file=sys.stderr, flush=True)

    start = time.time()
    # Write each experiment's output to its own log file to avoid pipe buffer
    # deadlocks when subprocesses produce large stdout/stderr output.
    exp_log = Path("wandb-data") / f"log-{run_slug}.txt"
    exp_log.parent.mkdir(parents=True, exist_ok=True)
    try:
        with open(exp_log, "w") as log_fh:
            proc = subprocess.Popen(
                full_cmd,
                start_new_session=True,
                stdout=log_fh,
                stderr=subprocess.STDOUT,
                env={
                    **os.environ,
                    "OMP_NUM_THREADS": str(os.cpu_count()),
                    "MKL_NUM_THREADS": str(os.cpu_count()),
                    "OPENBLAS_NUM_THREADS": str(os.cpu_count()),
                    "NUMEXPR_NUM_THREADS": str(os.cpu_count()),
                    "VECLIB_MAXIMUM_THREADS": str(os.cpu_count()),
                    "PYTHONUNBUFFERED": "1",
                    "WANDB_MODE": "offline",
                },
            )
            with _all_lock:
                _all_procs.append(proc)
            stdout_data, stderr_data = proc.communicate(timeout=1800)
            exit_code = proc.returncode
            print(f"  [exp {exp_index}] Subprocess exited with code {exit_code} ({time.time() - start:.0f}s)", file=sys.stderr, flush=True)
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
    parser.add_argument("--config", type=str, default="tinylab/bench/experiments_grid_reduced.yaml")
    parser.add_argument("--mode", type=str, default="parallel", choices=["serial", "parallel"],
                        help="Run mode: serial (one at a time) or parallel (N concurrent)")
    parser.add_argument("--workers", type=int, default=4, help="Max concurrent experiments (parallel mode only)")
    parser.add_argument("--dry-run", action="store_true", default=False)
    parser.add_argument("--total-tokens", type=int, default=None)
    parser.add_argument("--throughput-sample-every", type=int, default=None, help="Sample throughput every N steps")
    parser.add_argument("--output-dir", type=str, default="bench/output", help="Output directory for metrics")
    args = parser.parse_args()

    # Signal handler: kill all child processes on ctrl-C
    def signal_handler(signum, frame):
        """Kill all child processes on SIGINT/SIGTERM."""
        print("\n\nReceived signal, killing all child processes...", flush=True)
        with _all_lock:
            for proc in _all_procs:
                try:
                    proc.terminate()
                except Exception:
                    pass
            for proc in _all_procs:
                try:
                    proc.wait(timeout=5)
                except Exception:
                    try:
                        proc.kill()
                    except Exception:
                        pass
        print("All children killed. Exiting.", flush=True)
        sys.exit(1)

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    config_path = Path(args.config)
    if not config_path.exists():
        print(f"ERROR: Config file not found: {config_path}")
        sys.exit(1)

    with open(config_path) as f:
        yaml_config = yaml.safe_load(f)

    experiments = [ExperimentDef.from_dict(e) for e in yaml_config.get("experiments", [])]
    global_data_source = yaml_config.get("data_source")
    global_data_file = yaml_config.get("data_file")
    global_compile = yaml_config.get("compile", False)
    global_compile_mode = yaml_config.get("compile_mode")
    global_wandb_offline = yaml_config.get("wandb_offline", False)
    global_wandb_project = yaml_config.get("wandb_project")
    global_min_tok_s = yaml_config.get("min_tok_s")

    # Apply global config overrides to all experiments
    if global_compile or global_compile_mode or global_wandb_offline or global_wandb_project or global_min_tok_s is not None:
        experiments = [
            ExperimentDef(**{
                **e.to_dict(),
                "compile": e.compile or bool(global_compile),
                "compile_mode": global_compile_mode or e.compile_mode,
                "wandb_offline": e.wandb_offline or bool(global_wandb_offline),
                "wandb_project": global_wandb_project or e.wandb_project,
                "min_tok_s": global_min_tok_s if global_min_tok_s is not None else e.min_tok_s,
            })
            for e in experiments
        ]

    if args.total_tokens:
        experiments = [
            ExperimentDef(**{**e.to_dict(), "total_tokens": args.total_tokens})
            for e in experiments
        ]

    if not experiments:
        print(f"ERROR: No experiments in {config_path}")
        sys.exit(1)

    print(f"Loaded {len(experiments)} experiment(s) from {config_path}", flush=True)
    print(f"Workers: {args.workers}", flush=True)

    # W&B project
    utc_ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    actual_tokens = experiments[0].total_tokens or 20_000_000
    token_label = f"{actual_tokens // 1_000_000}m" if actual_tokens >= 1_000_000 else f"{actual_tokens // 1_000}k"
    default_project = experiments[0].wandb_project or "m2r-gridbench"
    grid_project = f"{default_project}-{token_label}-{utc_ts}"
    print(f"Grid W&B project: {grid_project}", flush=True)
    print(f"Mode: {args.mode}, Workers: {args.workers}", flush=True)

    if args.dry_run:
        for exp in experiments:
            print(f"\n--- {exp.name} ---")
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

    log_lock = threading.Lock()

    def log_and_print(line: str) -> None:
        """Write to log file and print (thread-safe)."""
        with log_lock:
            with open(log_path, "a") as lf:
                lf.write(line + "\n")
                lf.flush()
        print(line, flush=True)

    if args.mode == "parallel":
        # Simple approach: run N experiments at a time in a loop
        # Each uses subprocess.Popen with 1 CPU thread to avoid contention
        worker_args_list = [
            (e.to_dict(), i, grid_project, global_data_source, global_data_file)
            for i, e in enumerate(experiments)
            if not e.disabled
        ]
        running = []  # list of (proc, wa, start_time)
        completed = 0
        log_and_print(f"Starting parallel run: {len(worker_args_list)} experiments, {args.workers} workers")

        for wa in worker_args_list:
            exp_dict, i, grid_project, global_data_source, global_data_file = wa
            exp = ExperimentDef.from_dict(exp_dict)
            from .launch import build_train_args
            cli_args = build_train_args(exp, grid_project, global_data_source, global_data_file)
            run_slug = build_run_slug(exp)
            full_cmd = [sys.executable, "-m", "tinylab.train", *cli_args]
            exp_log = Path("wandb-data") / f"log-{run_slug}.txt"
            exp_log.parent.mkdir(parents=True, exist_ok=True)

            # Launch subprocess with 1 CPU thread
            with open(exp_log, "w") as log_fh:
                proc = subprocess.Popen(
                    full_cmd,
                    start_new_session=True,
                    stdout=log_fh,
                    stderr=subprocess.STDOUT,
                    env={
                        **os.environ,
                        "OMP_NUM_THREADS": str(os.cpu_count()),
                        "MKL_NUM_THREADS": str(os.cpu_count()),
                        "OPENBLAS_NUM_THREADS": str(os.cpu_count()),
                        "NUMEXPR_NUM_THREADS": str(os.cpu_count()),
                        "VECLIB_MAXIMUM_THREADS": str(os.cpu_count()),
                        "PYTHONUNBUFFERED": "1",
                        "WANDB_MODE": "offline",
                    },
                )
                running.append((proc, wa, time.time()))
            with _all_lock:
                _all_procs.append(proc)

            # Check if we've hit the worker limit
            while len(running) >= args.workers:
                # Poll all running processes
                still_running = []
                for proc, wa, start_time in running:
                    ret = proc.poll()
                    if ret is not None:
                        # Process finished
                        elapsed = time.time() - start_time
                        exit_code = ret
                        metrics = None
                        if exit_code == 0:
                            metrics_file = Path("wandb-data") / f"metrics-{run_slug}.json"
                            if metrics_file.exists():
                                try:
                                    with open(metrics_file) as f:
                                        metrics = json.load(f)
                                    if metrics:
                                        metrics["name"] = exp_dict.get("name", exp.name)
                                except (json.JSONDecodeError, KeyError):
                                    pass
                        results.append({
                            "name": exp_dict.get("name", exp.name),
                            "model": exp_dict.get("model", "unknown"),
                            "exit_code": exit_code,
                            "elapsed_seconds": elapsed,
                            "success": exit_code == 0,
                            "metrics": metrics,
                            "run_slug": run_slug,
                        })
                        completed += 1
                        status = "PASS" if exit_code == 0 else "FAIL"
                        log_and_print(f"Experiment {exp_dict.get('name', exp.name)} {status} ({elapsed:6.1f}s)")
                    else:
                        still_running.append((proc, wa, start_time))
                running = still_running
                if len(running) >= args.workers:
                    time.sleep(0.5)

        # Drain remaining processes
        for proc, wa, start_time in running:
            proc.wait()
            elapsed = time.time() - start_time
            exit_code = proc.returncode
            exp_dict, i, grid_project, global_data_source, global_data_file = wa
            exp = ExperimentDef.from_dict(exp_dict)
            run_slug = build_run_slug(exp)
            metrics = None
            if exit_code == 0:
                metrics_file = Path("wandb-data") / f"metrics-{run_slug}.json"
                if metrics_file.exists():
                    try:
                        with open(metrics_file) as f:
                            metrics = json.load(f)
                        if metrics:
                            metrics["name"] = exp_dict.get("name", exp.name)
                    except (json.JSONDecodeError, KeyError):
                        pass
            results.append({
                "name": exp_dict.get("name", exp.name),
                "model": exp_dict.get("model", "unknown"),
                "exit_code": exit_code,
                "elapsed_seconds": elapsed,
                "success": exit_code == 0,
                "metrics": metrics,
                "run_slug": run_slug,
            })
            completed += 1
            status = "PASS" if exit_code == 0 else "FAIL"
            log_and_print(f"Experiment {exp_dict.get('name', exp.name)} {status} ({elapsed:6.1f}s)")

    elif args.mode == "serial":
        for i, exp in enumerate(experiments):
            if exp.disabled:
                log_and_print(f"[SKIPPED] {exp.name} (disabled)")
                results.append({
                    "name": exp.name, "model": exp.model or "?",
                    "exit_code": 0, "elapsed_seconds": 0, "success": True,
                    "metrics": None, "run_slug": exp.name,
                })
                continue
            log_and_print(f"STARTING experiment {i+1}/{len(experiments)}: {exp.name} (seq_len={exp.seq_len}, tokens={exp.total_tokens})")
            import sys as _sys
            _sys.stdout.flush()
            result = run_single_experiment(exp, i, grid_project,
                                           global_data_source, global_data_file)
            results.append(result)
            status = "PASS" if result["success"] else "FAIL"
            elapsed_str = f"{result['elapsed_seconds']:6.1f}s"
            log_and_print(f"Experiment {exp.name} {status} ({elapsed_str})")
            _sys.stdout.flush()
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
