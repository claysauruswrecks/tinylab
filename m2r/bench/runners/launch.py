"""Experiment launcher for M2R training runs.

Reads experiment definitions from YAML and runs each sequentially.
Sets up multi-core threading before torch imports.

Usage::

    # Run all experiments in the default config
    python -m m2r.bench.runners.launch

    # Run a single experiment by name
    python -m m2r.bench.runners.launch --name v0-bf16-cp

    # Use a custom experiment file
    python -m m2r.bench.runners.launch --config experiments.yaml
"""
from __future__ import annotations

import argparse
import os
import signal
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

from m2r.catalog import (
    AXES,
    COMBOS,
    DATA_FILES,
    FAMILY_AXES,
    FLAG_FIELDS,
    GRID_TOKENS,
    MODEL_FIELDS,
    SMOKE_SEQ_LEN,
    SMOKE_TOKENS,
    tokenizer_for,
    trainable_names,
)

# ---------------------------------------------------------------------------
# Multi-core threading BEFORE any torch imports
# ---------------------------------------------------------------------------
os.environ.setdefault("OMP_NUM_THREADS", str(os.cpu_count()))
os.environ.setdefault("MKL_NUM_THREADS", str(os.cpu_count()))
os.environ.setdefault("OPENBLAS_NUM_THREADS", str(os.cpu_count()))
os.environ.setdefault("NUMEXPR_NUM_THREADS", str(os.cpu_count()))
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", str(os.cpu_count()))


def build_train_args(
    experiment: dict[str, Any],
    wandb_project: str,
    global_data_source: str | None = None,
    global_data_file: str | None = None,
) -> list[str]:
    """Convert an experiment dict into CLI-style args for train.py."""
    args: list[str] = []

    # Always use bf16 — it's the only stable dtype for CPU training
    # but allow override if explicitly set in experiment
    if "dtype" in experiment:
        args.extend(["--dtype", str(experiment["dtype"])])

    if experiment.get("use_checkpointing"):
        args.append("--use-checkpointing")

    if "seq_len_cap" in experiment and experiment["seq_len_cap"] is not None:
        args.extend(["--seq-len-cap", str(experiment["seq_len_cap"])])

    if "seq_len" in experiment:
        args.extend(["--seq-len", str(experiment["seq_len"])])

    if "total_tokens" in experiment:
        args.extend(["--total-tokens", str(experiment["total_tokens"])])

    if "tokens_per_step" in experiment:
        args.extend(["--tokens-per-step", str(experiment["tokens_per_step"])])

    if "lr" in experiment:
        args.extend(["--lr", str(experiment["lr"])])

    if "warmup" in experiment:
        args.extend(["--warmup", str(experiment["warmup"])])

    if "weight_decay" in experiment:
        args.extend(["--weight-decay", str(experiment["weight_decay"])])

    if "grad_clip" in experiment:
        args.extend(["--grad-clip", str(experiment["grad_clip"])])

    if "tokenizer_type" in experiment:
        args.extend(["--tokenizer-type", str(experiment["tokenizer_type"])])

    # W&B — project name is set once per grid run
    args.extend(["--model", str(experiment["model"])])
    args.extend(["--wandb-project", wandb_project])
    # Local W&B output dir — keep cwd clean
    args.extend(["--wandb-dir", "wandb"])
    # Descriptive run slug: model + all sweep params (ensures unique W&B run names)
    model_type = experiment["model"]
    slug_parts = [model_type]

    # Fields that uniquely identify a sweep dimension
    sweep_keys = {
        "d_model", "n_layers", "encoder_layers", "decoder_layers", "readout",
        "window", "dff", "seq_len", "lr", "latent_tokens", "fp_thresh",
        "max_iter", "prelude_layers", "core_blocks", "loop_r", "coda_layers",
        "moe_routes", "d_state", "act", "layer_types", "training_mode",
        "stepsize", "stepsize_decay", "decay_patience", "init_std",
        "warmup", "dtype", "seq_len_cap", "tokens_per_step",
    }

    for key in sorted(sweep_keys):
        if key in experiment:
            val = experiment[key]
            if isinstance(val, bool):
                slug_parts.append(f"{key}" if val else None)
            elif isinstance(val, list):
                slug_parts.append(f"{key}{'-'.join(str(v) for v in val)}")
            else:
                slug_parts.append(f"{key}{val}")

    # Flag fields (True = include suffix)
    if experiment.get("coconut"):
        lt = experiment.get("latent_tokens", 4)
        slug_parts.append(f"lat{lt}")
    if experiment.get("fprm"):
        if "fp_thresh" in experiment:
            slug_parts.append(f"q{experiment['fp_thresh']}")
        if "max_iter" in experiment:
            slug_parts.append(f"iter{experiment['max_iter']}")
    if experiment.get("reasoning_mode"):
        slug_parts.append("reason")
    if experiment.get("moe_routing"):
        slug_parts.append("moe")
    if experiment.get("fixed_init"):
        slug_parts.append("fixed_init")

    # Data file hash for data swap experiments
    if "data_file" in experiment:
        df = experiment["data_file"]
        if "synthetic" in str(df):
            slug_parts.append("synthetic")

    slug_parts = [p for p in slug_parts if p is not None]
    args.extend(["--wandb-run-name", "-".join(slug_parts)])

    # Data overrides (optional)
    # Top-level config defaults, then experiment-level override
    data_source = global_data_source
    data_file = global_data_file
    if "data_source" in experiment:
        data_source = experiment["data_source"]
    if "data_file" in experiment:
        data_file = experiment["data_file"]
    if data_source is None:
        # No data_source specified anywhere — fail explicitly
        print("ERROR: No data_source configured. Set top-level or per-experiment data_source + data_file.")
        sys.exit(1)
    args.extend(["--data-source", str(data_source)])
    if data_file:
        args.extend(["--data-file", str(data_file)])

    if "prelude_layers" in experiment:
        args.extend(["--prelude-layers", str(experiment["prelude_layers"])])
    if "core_blocks" in experiment:
        args.extend(["--core-blocks", str(experiment["core_blocks"])])
    if "loop_r" in experiment:
        args.extend(["--loop-r", str(experiment["loop_r"])])
    if "coda_layers" in experiment:
        args.extend(["--coda-layers", str(experiment["coda_layers"])])

    if experiment.get("moe_routing"):
        args.append("--moe-routing")
    if "moe_routes" in experiment:
        args.extend(["--moe-routes", str(experiment["moe_routes"])])

    # Model dimension/depth overrides (Phase 7+8+9, gridbench)
    if "d_model" in experiment:
        args.extend(["--d-model", str(experiment["d_model"])])
    if "n_layers" in experiment:
        args.extend(["--n-layers", str(experiment["n_layers"])])
    if "encoder_layers" in experiment:
        args.extend(["--encoder-layers", str(experiment["encoder_layers"])])
    if "decoder_layers" in experiment:
        args.extend(["--decoder-layers", str(experiment["decoder_layers"])])
    if "readout" in experiment:
        args.extend(["--readout", str(experiment["readout"])])

    # Architecture params
    if "dff" in experiment:
        args.extend(["--dff", str(experiment["dff"])])
    if "window" in experiment:
        args.extend(["--window", str(experiment["window"])])
    if "d_state" in experiment:
        args.extend(["--d-state", str(experiment["d_state"])])
    if "act" in experiment:
        args.extend(["--act", str(experiment["act"])])
    if "layer_types" in experiment:
        args.extend(["--layer-types", ",".join(experiment["layer_types"])])

    # Coconut (v0-coconut)
    if experiment.get("coconut"):
        args.append("--coconut")
    if "latent_tokens" in experiment:
        args.extend(["--latent-tokens", str(experiment["latent_tokens"])])

    # FPRM (v0-fprm)
    if experiment.get("fprm"):
        args.append("--fprm")
    if "fp_thresh" in experiment:
        args.extend(["--fp-thresh", str(experiment["fp_thresh"])])
    if "max_iter" in experiment:
        args.extend(["--max-iter", str(experiment["max_iter"])])
    if "training_mode" in experiment:
        args.extend(["--training-mode", str(experiment["training_mode"])])
    if "stepsize" in experiment:
        args.extend(["--stepsize", str(experiment["stepsize"])])
    if "stepsize_decay" in experiment:
        args.extend(["--stepsize-decay", str(experiment["stepsize_decay"])])
    if "decay_patience" in experiment:
        args.extend(["--decay-patience", str(experiment["decay_patience"])])
    if "init_std" in experiment:
        args.extend(["--init-std", str(experiment["init_std"])])
    if experiment.get("fixed_init"):
        args.append("--fixed-init")

    # Quiet-STaR-Lite reasoning mode
    if experiment.get("reasoning_mode"):
        args.append("--reasoning-mode")
    # Handle both naming conventions: thought_min_len (new) and thought_min_length (grid)
    tml = experiment.get("thought_min_len") or experiment.get("thought_min_length")
    tml_max = experiment.get("thought_max_len") or experiment.get("thought_max_length")
    if tml is not None:
        args.extend(["--think-min-len", str(tml)])
    if tml_max is not None:
        args.extend(["--think-max-len", str(tml_max)])
    tt = experiment.get("thought_temperature") or experiment.get("thought_temp")
    if tt is not None:
        args.extend(["--think-temperature", str(tt)])
    tp = experiment.get("thought_top_p") or experiment.get("top_p")
    if tp is not None:
        args.extend(["--think-top-p", str(tp)])
    if "reinforce_baseline" in experiment:
        args.extend(["--reinforce-baseline", str(experiment["reinforce_baseline"])])
    if "reinforce_baseline_alpha" in experiment:
        args.extend(["--reinforce-baseline-alpha", str(experiment["reinforce_baseline_alpha"])])
    if "reinforce_advantage_clip" in experiment:
        args.extend(["--reinforce-advantage-clip", str(experiment["reinforce_advantage_clip"])])
    rl = experiment.get("reinforce_lambda") or experiment.get("reinforcement_weight")
    if rl is not None:
        args.extend(["--reinforce-lambda", str(rl)])

    if "sliding_window" in experiment:
        args.extend(["--sliding-window", str(experiment["sliding_window"])])

    # Data / training budget
    if "seq_len" in experiment:
        args.extend(["--seq-len", str(experiment["seq_len"])])
    if "total_tokens" in experiment:
        args.extend(["--total-tokens", str(experiment["total_tokens"])])

    return args


def run_experiment(
    experiment: dict[str, Any],
    exp_index: int,
    wandb_project: str,
    global_data_source: str | None = None,
    global_data_file: str | None = None,
) -> dict[str, Any]:
    """Run a single experiment and return its result summary."""
    name = experiment["name"]
    model_type = experiment["model"]

    print(f"\n{'=' * 60}")
    print(f"Experiment: {name}")
    print(f"Model: {model_type}")
    print(f"{'=' * 60}")

    # Build CLI args
    cli_args = build_train_args(experiment, wandb_project, global_data_source, global_data_file)
    full_cmd = [
        sys.executable,
        "-m", "m2r.train",
        *cli_args,
    ]
    print(f"Command: {' '.join(full_cmd)}")

    start = time.time()

    # Use Popen with process groups so Ctrl-C kills the child instantly.
    # os.system() blocks in C-level wait and doesn't respond to Python signals.
    proc = subprocess.Popen(
        full_cmd,
        start_new_session=True,  # new process group for instant kill
        env={**os.environ,
             "OMP_NUM_THREADS": str(os.cpu_count()),
             "MKL_NUM_THREADS": str(os.cpu_count()),
             "OPENBLAS_NUM_THREADS": str(os.cpu_count()),
             "NUMEXPR_NUM_THREADS": str(os.cpu_count()),
             "VECLIB_MAXIMUM_THREADS": str(os.cpu_count()),
             "PYTHONUNBUFFERED": "1"},
    )

    def _handle_sigint(signum, frame):
        """Kill the entire child process group on Ctrl-C."""
        print(f"\nINTERRUPT: killing process group (pgid={proc.pid})")
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        sys.exit(1)

    old_handler = signal.signal(signal.SIGINT, _handle_sigint)

    try:
        exit_code = proc.wait()
    finally:
        signal.signal(signal.SIGINT, old_handler)

    elapsed = time.time() - start

    result = {
        "name": name,
        "model": model_type,
        "exit_code": exit_code,
        "elapsed_seconds": elapsed,
        "success": exit_code == 0,
    }

    if exit_code != 0:
        print(f"Experiment {name} FAILED (exit code {exit_code})")
    else:
        print(f"Experiment {name} completed in {elapsed:.1f}s")

    # ------------------------------------------------------------------
    # Harvest metrics JSON from wandb/ output
    # ------------------------------------------------------------------
    # Rebuild the run_slug the same way build_train_args does it
    slug_parts = [model_type]
    sweep_keys = {
        "d_model", "n_layers", "encoder_layers", "decoder_layers", "readout",
        "window", "dff", "seq_len", "lr", "latent_tokens", "fp_thresh",
        "max_iter", "prelude_layers", "core_blocks", "loop_r", "coda_layers",
        "moe_routes", "d_state", "act", "layer_types", "training_mode",
        "stepsize", "stepsize_decay", "decay_patience", "init_std",
        "warmup", "dtype", "seq_len_cap", "tokens_per_step",
    }
    for key in sorted(sweep_keys):
        if key in experiment:
            val = experiment[key]
            if isinstance(val, bool):
                slug_parts.append(f"{key}" if val else None)
            elif isinstance(val, list):
                slug_parts.append(f"{key}{'-'.join(str(v) for v in val)}")
            else:
                slug_parts.append(f"{key}{val}")
    if experiment.get("coconut"):
        lt = experiment.get("latent_tokens", 4)
        slug_parts.append(f"lat{lt}")
    if experiment.get("fprm"):
        if "fp_thresh" in experiment:
            slug_parts.append(f"q{experiment['fp_thresh']}")
        if "max_iter" in experiment:
            slug_parts.append(f"iter{experiment['max_iter']}")
    if experiment.get("reasoning_mode"):
        slug_parts.append("reason")
    if experiment.get("moe_routing"):
        slug_parts.append("moe")
    if experiment.get("fixed_init"):
        slug_parts.append("fixed_init")
    if "data_file" in experiment and "synthetic" in str(experiment["data_file"]):
        slug_parts.append("synthetic")
    slug_parts = [p for p in slug_parts if p is not None]
    run_slug = "-".join(slug_parts)

    metrics_file = Path("wandb") / f"metrics-{run_slug}.json"
    if metrics_file.exists():
        try:
            import json
            with open(metrics_file) as _mf:
                harvested = json.load(_mf)
            harvested["name"] = name
            result["metrics"] = harvested
        except (json.JSONDecodeError, KeyError):
            pass

    return result



_YAML_KEY = {"d_ff": "dff"}


def _yaml_key(axis: str) -> str:
    return _YAML_KEY.get(axis, axis)


def _is_flag(axis: str) -> bool:
    return AXES[axis] == (True,)


def _family_row(model: str, slug: str, overrides: dict[str, Any]) -> dict[str, Any]:
    """One grid row. Tokenizer always comes from the catalog."""
    row: dict[str, Any] = {
        "name": slug,
        "model": model,
        "total_tokens": GRID_TOKENS,
        "tokenizer_type": tokenizer_for(model),
        "lr": AXES["lr"][0],
        "warmup": 2000,
        "weight_decay": 0.1,
        "grad_clip": 1.0,
        "seq_len": AXES["seq_len"][0],
    }
    for axis in FAMILY_AXES.get(model, ()):
        if _is_flag(axis):
            continue
        row[_yaml_key(axis)] = AXES[axis][0]
    row.update(MODEL_FIELDS.get(model, {}))
    for key, value in overrides.items():
        row[_yaml_key(key)] = value
        if value is True and key in FLAG_FIELDS:
            row.update(FLAG_FIELDS[key])
    return row


def grid_rows() -> list[dict[str, Any]]:
    """One row per axis value. Not the full cross product."""
    rows: list[dict[str, Any]] = []
    swept = set(FAMILY_AXES)
    for model, axes in FAMILY_AXES.items():
        rows.append(_family_row(model, f"grid-{model}-base", {}))
        for axis in axes:
            values = AXES[axis]
            if _is_flag(axis):
                rows.append(
                    _family_row(model, f"grid-{model}-{axis}", {axis: values[0]})
                )
                continue
            for value in values[1:]:
                slug = f"grid-{model}-{axis}-{value}".replace(".", "p")
                rows.append(_family_row(model, slug, {axis: value}))
    for model in trainable_names():
        if model in swept:
            continue
        rows.append(_family_row(model, f"grid-{model}", {}))
    seen_lr: dict[str, set] = {}
    for row in rows:
        seen_lr.setdefault(row["model"], set()).add(row["lr"])
    for model in trainable_names():
        for value in AXES["lr"]:
            if value in seen_lr.get(model, set()):
                continue
            slug = f"grid-{model}-lr-{value}".replace(".", "p")
            rows.append(_family_row(model, slug, {"lr": value}))
    for combo in COMBOS:
        fields = dict(combo)
        name = fields.pop("name")
        model = fields.pop("model")
        rows.append(_family_row(model, name, fields))
    rows.append(
        _family_row("v0", "grid-v0-data-synthetic", {"data_file": DATA_FILES[1]})
    )
    return rows


def grid_config() -> dict[str, Any]:
    return {
        "wandb_project": "m2r-gridbench",
        "data_source": "local",
        "data_file": DATA_FILES[0],
        "experiments": grid_rows(),
    }


def smoke_config() -> dict[str, Any]:
    rows = []
    for name in trainable_names():
        row: dict[str, Any] = {
            "name": f"smoke-{name}",
            "model": name,
            "total_tokens": SMOKE_TOKENS,
            "seq_len": SMOKE_SEQ_LEN,
            "tokenizer_type": tokenizer_for(name),
            "lr": 0.0003,
            "warmup": 100,
        }
        row.update(MODEL_FIELDS.get(name, {}))
        if name == "v0-rlt":
            row["encoder_layers"] = 2
            row["decoder_layers"] = 2
            row["sliding_window"] = AXES["sliding_window"][0]
        rows.append(row)
    return {
        "wandb_project": "m2r-smoke",
        "data_source": "local",
        "data_file": DATA_FILES[0],
        "experiments": rows,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="M2R experiment launcher")
    parser.add_argument(
        "--config",
        type=str,
        default="bench/experiments_grid_all.yaml",
        help="Path to experiment YAML file (default: bench/experiments_grid_all.yaml)",
    )
    parser.add_argument(
        "--profile",
        choices=("smoke", "grid"),
        default=None,
        help="Build rows from m2r/catalog.py instead of a YAML file",
    )
    parser.add_argument(
        "--name",
        type=str,
        default=None,
        help="Run only this experiment by name (default: all)",
    )
    parser.add_argument(
        "--model",
        type=str,
        default=None,
        help="Run only experiments with this model name",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        default=False,
        help="Print commands without executing",
    )
    parser.add_argument(
        "--total-tokens",
        type=int,
        default=None,
        help="Override total_tokens for all experiments (default: use config value)",
    )
    args = parser.parse_args()

    if args.profile == "smoke":
        config = smoke_config()
        config_path = Path("<catalog:smoke>")
    elif args.profile == "grid":
        config = grid_config()
        config_path = Path("<catalog:grid>")
    else:
        config_path = Path(args.config)
        if not config_path.exists():
            print(f"ERROR: Config file not found: {config_path}")
            print("Create a YAML file with experiment definitions and re-run.")
            sys.exit(1)
        with open(config_path) as f:
            config = yaml.safe_load(f)

    experiments: list[dict[str, Any]] = config.get("experiments", [])
    if not experiments:
        print(f"ERROR: No experiments defined in {config_path}")
        sys.exit(1)

    # Top-level data defaults (applied to experiments that don't override)
    global_data_source = config.get("data_source")
    global_data_file = config.get("data_file")

    # Filter to requested experiment
    if args.name:
        experiments = [e for e in experiments if e["name"] == args.name]
        if not experiments:
            print(f"ERROR: Experiment '{args.name}' not found in {config_path}")
            sys.exit(1)

    if args.model:
        experiments = [e for e in experiments if e["model"] == args.model]
        if not experiments:
            print(f"ERROR: Model '{args.model}' not found in {config_path}")
            sys.exit(1)

    # Override total_tokens across all experiments if specified
    if args.total_tokens is not None:
        for exp in experiments:
            exp["total_tokens"] = args.total_tokens

    print(f"Loaded {len(experiments)} experiment(s) from {config_path}")

    # One W&B project for this entire grid run
    utc_ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    default_project = config.get("wandb_project") or experiments[0].get("wandb_project", "m2r-gridbench")
    actual_tokens = experiments[0].get("total_tokens", 20000000)
    if actual_tokens >= 1_000_000:
        token_label = f"{actual_tokens // 1_000_000}m"
    else:
        token_label = f"{actual_tokens // 1_000}k"
    grid_project = f"{default_project}-{token_label}-{utc_ts}"
    print(f"Grid W&B project: {grid_project}")

    if args.dry_run:
        for exp in experiments:
            print(f"\n--- {exp['name']} ---")
            # Per-experiment wandb_project override
            exp_project = exp.get("wandb_project")
            if exp_project:
                actual_tokens = exp.get("total_tokens", 20000000)
                if actual_tokens >= 1_000_000:
                    token_label = f"{actual_tokens // 1_000_000}m"
                else:
                    token_label = f"{actual_tokens // 1_000}k"
                utc_ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
                exp_project = f"{exp_project}-{token_label}-{utc_ts}"
            else:
                exp_project = grid_project
            print(" ".join(build_train_args(exp, exp_project, global_data_source, global_data_file)))
        return

    # Run experiments sequentially
    results = []
    skipped = []
    interrupted = False
    for i, exp in enumerate(experiments):
        if exp.get("disabled"):
            print(f"\n[SKIPPED] {exp.get('name', 'unnamed')} (disabled)")
            skipped.append(exp.get("name", f"exp-{i}"))
            continue
        # Per-experiment wandb_project override
        exp_project = exp.get("wandb_project")
        if exp_project:
            actual_tokens = exp.get("total_tokens", 20000000)
            if actual_tokens >= 1_000_000:
                token_label = f"{actual_tokens // 1_000_000}m"
            else:
                token_label = f"{actual_tokens // 1_000}k"
            utc_ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
            exp_project = f"{exp_project}-{token_label}-{utc_ts}"
        else:
            exp_project = grid_project
        try:
            result = run_experiment(exp, i, exp_project, global_data_source, global_data_file)
        except SystemExit:
            interrupted = True
            break
        results.append(result)

    # Print summary
    print(f"\n{'=' * 60}")
    print("SUMMARY")
    print(f"{'=' * 60}")
    for r in results:
        status = "PASS" if r["success"] else "FAIL"
        print(f"  {r['name']:30s} {status} ({r['elapsed_seconds']:6.1f}s)")
    for s in skipped:
        print(f"  {s:30s} SKIP")

    if interrupted:
        print("\n\nGrid sweep interrupted by user (Ctrl-C).")

    total_success = sum(1 for r in results if r["success"])
    total_run = len(results)
    print(f"\n{total_success}/{total_run} experiments succeeded ({len(skipped)} skipped)")

    # ------------------------------------------------------------------
    # Write grid_metrics.jsonl — aggregate per-experiment metrics
    # ------------------------------------------------------------------
    jsonl_dir = Path("bench/output")
    jsonl_dir.mkdir(parents=True, exist_ok=True)
    jsonl_path = jsonl_dir / "grid_metrics.jsonl"

    import json as _json

    # Read existing entries (if any) to avoid duplicates
    existing_keys = set()
    if jsonl_path.exists():
        with open(jsonl_path) as _ef:
            for line in _ef:
                line = line.strip()
                if line:
                    try:
                        entry = _json.loads(line)
                        existing_keys.add(entry.get("run_slug") or entry.get("name"))
                    except _json.JSONDecodeError:
                        pass

    # Append new results
    with open(jsonl_path, "a") as _jf:
        for r in results:
            slug = r.get("metrics", {}).get("run_slug") or r.get("name", "")
            if slug in existing_keys:
                continue  # skip duplicates
            entry = {
                "name": r.get("name", ""),
                "model": r.get("model", ""),
                "status": "success" if r.get("success") else "failed",
                "elapsed_seconds": r.get("elapsed_seconds", 0),
            }
            if "metrics" in r:
                entry.update(r["metrics"])
            _jf.write(_json.dumps(entry) + "\n")
            existing_keys.add(slug)

    # Count new entries written
    new_count = 0
    for r in results:
        slug = r.get("metrics", {}).get("run_slug") or r.get("name", "")
        if slug not in existing_keys:
            new_count += 1

    if new_count > 0:
        print(f"\nWrote {new_count} new entry(s) to {jsonl_path}")
    else:
        print(f"\nGrid metrics written to {jsonl_path}")

    # Exit with non-zero if any failed
    if total_success != len(results):
        sys.exit(1)


if __name__ == "__main__":
    main()
