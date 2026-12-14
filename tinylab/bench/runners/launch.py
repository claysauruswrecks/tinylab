"""Experiment launcher for M2R training runs.

Reads experiment definitions from YAML and runs each sequentially.
Sets up multi-core threading before torch imports.

Usage::

    # Run all experiments in the default config
    python -m tinylab.bench.runners.launch

    # Run a single experiment by name
    python -m tinylab.bench.runners.launch --name v0-bf16-cp

    # Use a custom experiment file
    python -m tinylab.bench.runners.launch --config experiments.yaml
"""

from __future__ import annotations

import argparse
import os
import signal
import subprocess
import sys
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

from ...catalog import (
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
from .experiment_def import ExperimentDef
from .experiment_structs import ExperimentResult

# ---------------------------------------------------------------------------
# Multi-core threading BEFORE any torch imports
# ---------------------------------------------------------------------------
os.environ.setdefault("OMP_NUM_THREADS", str(os.cpu_count()))
os.environ.setdefault("MKL_NUM_THREADS", str(os.cpu_count()))
os.environ.setdefault("OPENBLAS_NUM_THREADS", str(os.cpu_count()))
os.environ.setdefault("NUMEXPR_NUM_THREADS", str(os.cpu_count()))
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", str(os.cpu_count()))


def build_run_slug(experiment: ExperimentDef | dict[str, Any]) -> str:
    """Build a unique run slug from an experiment definition.

    Used by build_train_args() for the --wandb-run-name flag and by
    run_experiment() to locate the metrics JSON file.  Keeping this in
    one place prevents the two from diverging (which broke metrics
    harvesting when they did).
    """
    if isinstance(experiment, dict):
        model_type = experiment.get("model", "unknown")
    else:
        model_type = experiment.model
    slug_parts = [model_type]

    sweep_keys = (
        "d_model",
        "n_layers",
        "encoder_layers",
        "decoder_layers",
        "readout",
        "window",
        "dff",
        "seq_len",
        "lr",
        "latent_tokens",
        "fp_thresh",
        "max_iter",
        "prelude_layers",
        "core_blocks",
        "loop_r",
        "coda_layers",
        "moe_routes",
        "d_state",
        "act",
        "layer_types",
        "training_mode",
        "stepsize",
        "stepsize_decay",
        "decay_patience",
        "init_std",
        "warmup",
        "dtype",
        "seq_len_cap",
        "tokens_per_step",
        "yarn_factor",
        "extension_mode",
        "n_rounds",
        "n_experts",
    )

    # Helper to get value from either ExperimentDef or dict
    def _get(obj, attr, default=None):
        if isinstance(obj, dict):
            return obj.get(attr, default)
        return getattr(obj, attr, default)

    for key in sweep_keys:
        val = _get(experiment, key, None)
        if val is not None:
            if isinstance(val, bool):
                if val:
                    slug_parts.append(key)
            elif isinstance(val, list):
                slug_parts.append(key + "-".join(str(v) for v in val))
            else:
                slug_parts.append(key + str(val))

    # Flag fields (True = include suffix)
    if _get(experiment, "coconut"):
        lt = _get(experiment, "latent_tokens") or 4
        slug_parts.append("lat" + str(lt))
    if _get(experiment, "fprm"):
        if _get(experiment, "fp_thresh") is not None:
            slug_parts.append("q" + str(_get(experiment, "fp_thresh")))
        if _get(experiment, "max_iter") is not None:
            slug_parts.append("iter" + str(_get(experiment, "max_iter")))
    if _get(experiment, "reasoning_mode"):
        slug_parts.append("reason")
    if _get(experiment, "moe_routing"):
        slug_parts.append("moe")
    if _get(experiment, "fixed_init"):
        slug_parts.append("fixed_init")

    # Data file suffix for data swap experiments
    df = _get(experiment, "data_file")
    if df is not None and "synthetic" in str(df):
        slug_parts.append("synthetic")

    slug_parts = [p for p in slug_parts if p is not None]
    return "-".join(slug_parts)


def build_train_args(
    experiment: ExperimentDef,
    wandb_project: str,
    global_data_source: str | None = None,
    global_data_file: str | None = None,
) -> list[str]:
    """Convert an experiment definition into CLI-style args for train.py."""
    args: list[str] = []

    # Always use bf16 — it's the only stable dtype for CPU training
    # but allow override if explicitly set in experiment
    if experiment.dtype is not None:
        args.extend(["--dtype", str(experiment.dtype)])

    if experiment.use_checkpointing:
        args.append("--use-checkpointing")

    if experiment.compile:
        args.append("--compile")
    if experiment.compile_mode:
        args.extend(["--compile-mode", str(experiment.compile_mode).replace("_", "-")])

    if experiment.num_epochs is not None:
        args.extend(["--num-epochs", str(experiment.num_epochs)])

    if experiment.wandb_offline:
        args.append("--wandb-offline")

    if experiment.seq_len_cap is not None:
        args.extend(["--seq-len-cap", str(experiment.seq_len_cap)])

    if experiment.seq_len is not None:
        args.extend(["--seq-len", str(experiment.seq_len)])

    if experiment.total_tokens is not None:
        args.extend(["--total-tokens", str(experiment.total_tokens)])

    if experiment.tokens_per_step is not None:
        args.extend(["--tokens-per-step", str(experiment.tokens_per_step)])

    if experiment.batch_size is not None:
        args.extend(["--batch-size", str(experiment.batch_size)])

    if experiment.lr is not None:
        args.extend(["--lr", str(experiment.lr)])

    if experiment.warmup is not None:
        args.extend(["--warmup", str(experiment.warmup)])

    if experiment.weight_decay is not None:
        args.extend(["--weight-decay", str(experiment.weight_decay)])

    if experiment.grad_clip is not None:
        args.extend(["--grad-clip", str(experiment.grad_clip)])

    if experiment.tokenizer_type is not None:
        args.extend(["--tokenizer-type", str(experiment.tokenizer_type)])

    # W&B — project name is set once per grid run
    args.extend(["--model", str(experiment.model)])
    args.extend(["--wandb-project", wandb_project])
    # Local W&B output dir — keep cwd clean
    args.extend(["--wandb-dir", "wandb-data"])
    # Descriptive run slug: model + all sweep params (ensures unique W&B run names)
    args.extend(["--wandb-run-name", experiment.name])

    # Data overrides (optional)
    # Top-level config defaults, then experiment-level override
    data_source = global_data_source
    data_file = global_data_file
    if experiment.data_source is not None:
        data_source = experiment.data_source
    if experiment.data_file is not None:
        data_file = experiment.data_file
    if data_source is None:
        # No data_source specified anywhere — fail explicitly
        print("ERROR: No data_source configured. Set top-level or per-experiment data_source + data_file.")
        sys.exit(1)
    args.extend(["--data-source", str(data_source)])
    if data_file is not None:
        args.extend(["--data-file", str(data_file)])

    if experiment.prelude_layers is not None:
        args.extend(["--prelude-layers", str(experiment.prelude_layers)])
    if experiment.core_blocks is not None:
        args.extend(["--core-blocks", str(experiment.core_blocks)])
    if experiment.loop_r is not None:
        args.extend(["--loop-r", str(experiment.loop_r)])
    if experiment.coda_layers is not None:
        args.extend(["--coda-layers", str(experiment.coda_layers)])

    if experiment.moe_routing:
        args.append("--moe-routing")
    if experiment.moe_routes is not None:
        args.extend(["--moe-routes", str(experiment.moe_routes)])

    # Model dimension/depth overrides (Phase 7+8+9, gridbench)
    if experiment.d_model is not None:
        args.extend(["--d-model", str(experiment.d_model)])
    if experiment.n_layers is not None:
        args.extend(["--n-layers", str(experiment.n_layers)])
    if experiment.encoder_layers is not None:
        args.extend(["--encoder-layers", str(experiment.encoder_layers)])
    if experiment.decoder_layers is not None:
        args.extend(["--decoder-layers", str(experiment.decoder_layers)])
    if experiment.readout is not None:
        args.extend(["--readout", str(experiment.readout)])

    # Architecture params
    if experiment.dff is not None:
        args.extend(["--dff", str(experiment.dff)])
    if experiment.window is not None:
        args.extend(["--window", str(experiment.window)])
    if experiment.d_state is not None:
        args.extend(["--d-state", str(experiment.d_state)])
    if experiment.act is not None:
        args.extend(["--act", str(experiment.act)])
    if experiment.layer_types is not None:
        args.extend(["--layer-types", ",".join(experiment.layer_types)])

    # Coconut (v0-coconut)
    if experiment.coconut:
        args.append("--coconut")
    if experiment.latent_tokens is not None:
        args.extend(["--latent-tokens", str(experiment.latent_tokens)])

    # FPRM (v0-fprm)
    if experiment.fprm:
        args.append("--fprm")
    if experiment.fp_thresh is not None:
        args.extend(["--fp-thresh", str(experiment.fp_thresh)])
    if experiment.max_iter is not None:
        args.extend(["--max-iter", str(experiment.max_iter)])
    if experiment.training_mode is not None:
        args.extend(["--training-mode", str(experiment.training_mode)])
    if experiment.stepsize is not None:
        args.extend(["--stepsize", str(experiment.stepsize)])
    if experiment.stepsize_decay is not None:
        args.extend(["--stepsize-decay", str(experiment.stepsize_decay)])
    if experiment.decay_patience is not None:
        args.extend(["--decay-patience", str(experiment.decay_patience)])
    if experiment.init_std is not None:
        args.extend(["--init-std", str(experiment.init_std)])
    if experiment.fixed_init:
        args.append("--fixed-init")

    # Quiet-STaR-Lite reasoning mode
    if experiment.reasoning_mode:
        args.append("--reasoning-mode")
    # Handle both naming conventions: thought_min_len (new) and thought_min_length (grid)
    tml = experiment.thought_min_len or experiment.thought_min_length
    tml_max = experiment.thought_max_len or experiment.thought_max_length
    if tml is not None:
        args.extend(["--think-min-len", str(tml)])
    if tml_max is not None:
        args.extend(["--think-max-len", str(tml_max)])
    tt = experiment.thought_temperature or experiment.thought_temp
    if tt is not None:
        args.extend(["--think-temperature", str(tt)])
    tp = experiment.thought_top_p or experiment.top_p
    if tp is not None:
        args.extend(["--think-top-p", str(tp)])
    if experiment.reinforce_baseline is not None:
        args.extend(["--reinforce-baseline", str(experiment.reinforce_baseline)])
    if experiment.reinforce_baseline_alpha is not None:
        args.extend(["--reinforce-baseline-alpha", str(experiment.reinforce_baseline_alpha)])
    if experiment.reinforce_advantage_clip is not None:
        args.extend(["--reinforce-advantage-clip", str(experiment.reinforce_advantage_clip)])
    rl = experiment.reinforce_lambda or experiment.reinforcement_weight
    if rl is not None:
        args.extend(["--reinforce-lambda", str(rl)])

    if experiment.sliding_window is not None:
        args.extend(["--sliding-window", str(experiment.sliding_window)])

    # Throughput sampling
    if experiment.throughput_sample_every is not None:
        args.extend(["--throughput-sample-every", str(experiment.throughput_sample_every)])

    # YaRN context extension
    if experiment.yarn_factor is not None:
        args.extend(["--yarn-factor", str(experiment.yarn_factor)])
    if experiment.yarn_temp is not None:
        args.extend(["--yarn-temp", str(experiment.yarn_temp)])
    if experiment.yarn_mode is not None:
        args.extend(["--yarn-mode", str(experiment.yarn_mode)])
    if experiment.extension_mode is not None:
        args.extend(["--extension-mode", str(experiment.extension_mode)])

    # Composition model args
    if experiment.n_rounds is not None:
        args.extend(["--n-rounds", str(experiment.n_rounds)])
    if experiment.n_experts is not None:
        args.extend(["--n-experts", str(experiment.n_experts)])
    if experiment.re_inject:
        args.append("--re-inject")

    # AMX v1 training fixes for composition model
    if experiment.route_stat is not None:
        args.extend(["--route-stat", str(experiment.route_stat)])
    if experiment.imitation_lambda is not None:
        args.extend(["--imitation-lambda", str(experiment.imitation_lambda)])
    if experiment.imitation_use_hidden_mse:
        args.append("--imitation-use-hidden-mse")
    if experiment.adaptive_softmax:
        args.append("--adaptive-softmax")
    if experiment.sample_softmax:
        args.append("--adaptive-softmax-sample-softmax")
    if experiment.n_negatives is not None:
        args.extend(["--n-negatives", str(experiment.n_negatives)])
    if experiment.neg_power is not None:
        args.extend(["--neg-power", str(experiment.neg_power)])
    if experiment.neg_floor is not None:
        args.extend(["--neg-floor", str(experiment.neg_floor)])
    if experiment.unlikelihood_alpha is not None:
        args.extend(["--unlikelihood-alpha", str(experiment.unlikelihood_alpha)])
    if experiment.unlikelihood_level is not None:
        args.extend(["--unlikelihood-level", str(experiment.unlikelihood_level)])
    if experiment.unlikelihood_window is not None:
        args.extend(["--unlikelihood-window", str(experiment.unlikelihood_window)])
    if experiment.gating_type is not None:
        args.extend(["--gating-type", str(experiment.gating_type)])
    if experiment.spark_density is not None:
        args.extend(["--spark-density", str(experiment.spark_density)])
    if experiment.hapax:
        args.append("--hapax")
    if experiment.hapax_window is not None:
        args.extend(["--hapax-window", str(experiment.hapax_window)])
    if experiment.lookup_ffn:
        args.append("--lookup-ffn")
    if experiment.lookup_hash_bits is not None:
        args.extend(["--lookup-hash-bits", str(experiment.lookup_hash_bits)])
    if experiment.lookup_n_hashes is not None:
        args.extend(["--lookup-n-hashes", str(experiment.lookup_n_hashes)])
    if experiment.stochastic_act:
        args.append("--stochastic-act")
    if experiment.stochastic_sparsity is not None:
        args.extend(["--stochastic-sparsity", str(experiment.stochastic_sparsity)])
    if experiment.venom_sparsity is not None:
        args.extend(["--venom-sparsity", str(experiment.venom_sparsity)])
    if experiment.wasi_rank is not None:
        args.extend(["--wasi-rank", str(experiment.wasi_rank)])
    if experiment.n_shared is not None:
        args.extend(["--n-shared", str(experiment.n_shared)])
    if experiment.min_tok_s is not None:
        args.extend(["--min-tok-s", str(experiment.min_tok_s)])
    # Mixture of Layers (arXiv:2605.09516)
    if experiment.mol_enabled:
        args.append("--mol-enabled")
    if experiment.mol_d_thin is not None:
        args.extend(["--mol-d-thin", str(experiment.mol_d_thin)])
    if experiment.mol_n_blocks is not None:
        args.extend(["--mol-n-blocks", str(experiment.mol_n_blocks)])
    if experiment.mol_k_active is not None:
        args.extend(["--mol-k-active", str(experiment.mol_k_active)])
    if experiment.mol_d_ff is not None:
        args.extend(["--mol-d-ff", str(experiment.mol_d_ff)])
    if experiment.mol_n_shared is not None:
        args.extend(["--mol-n-shared", str(experiment.mol_n_shared)])
    if experiment.mol_load_balancing_coef is not None:
        args.extend(["--mol-lb-coef", str(experiment.mol_load_balancing_coef)])
    if experiment.mol_layers is not None and len(experiment.mol_layers) > 0:
        args.extend(["--mol-layers", ",".join(str(x) for x in experiment.mol_layers)])
    # LoGo attention (arXiv:2608.29539)
    if experiment.logo:
        args.append("--logo")
    if experiment.logo_pool_ratio is not None:
        args.extend(["--logo-pool-ratio", str(experiment.logo_pool_ratio)])
    if experiment.logo_local_mode is not None:
        args.extend(["--logo-local-mode", str(experiment.logo_local_mode)])
    if experiment.logo_gate:
        args.append("--logo-gate")
    if experiment.logo_ctx_norm:
        args.append("--logo-ctx-norm")
    if experiment.logo_hymba:
        args.append("--logo-hymba")
    if experiment.logo_window is not None:
        args.extend(["--logo-window", str(experiment.logo_window)])
    if experiment.logo_local_window is not None:
        args.extend(["--logo-local-window", str(experiment.logo_local_window)])
    if experiment.logo_local_chunk_size is not None:
        args.extend(["--logo-local-chunk-size", str(experiment.logo_local_chunk_size)])
    if experiment.logo_global_window is not None:
        args.extend(["--logo-global-window", str(experiment.logo_global_window)])
    if experiment.logo_global_chunk_size is not None:
        args.extend(["--logo-global-chunk-size", str(experiment.logo_global_chunk_size)])
    if experiment.chunk_size is not None:
        args.extend(["--chunk-size", str(experiment.chunk_size)])
    if experiment.logo_local_recurrent:
        args.append("--logo-local-recurrent")
    if experiment.logo_global_recurrent:
        args.append("--logo-global-recurrent")
    if experiment.logo_n_state is not None:
        args.extend(["--logo-n-state", str(experiment.logo_n_state)])
    if experiment.logo_dt_min is not None:
        args.extend(["--logo-dt-min", str(experiment.logo_dt_min)])
    if experiment.logo_dt_max is not None:
        args.extend(["--logo-dt-max", str(experiment.logo_dt_max)])
    if experiment.logo_reinject_chunk_size is not None:
        args.extend(["--logo-reinject-chunk-size", str(experiment.logo_reinject_chunk_size)])
    if experiment.logo_anchor_local_mode is not None:
        args.extend(["--logo-anchor-local-mode", str(experiment.logo_anchor_local_mode)])
    if experiment.logo_looped_local_mode is not None:
        args.extend(["--logo-looped-local-mode", str(experiment.logo_looped_local_mode)])
    if experiment.nope_layers is not None:
        args.extend(["--nope-layers", str(experiment.nope_layers)])
    if experiment.depth_scale is not None:
        args.extend(["--depth-scale", str(experiment.depth_scale)])

    # Attention config (GQA/MQA)
    if experiment.d_head is not None:
        args.extend(["--d-head", str(experiment.d_head)])
    if experiment.kv_heads is not None:
        args.extend(["--kv-heads", str(experiment.kv_heads)])
    if experiment.q_heads is not None:
        args.extend(["--q-heads", str(experiment.q_heads)])
    if experiment.vocab_size is not None:
        args.extend(["--vocab-size", str(experiment.vocab_size)])

    # Data / training budget (duplicate of seq_len/total_tokens check above — harmless)
    # Kept for backward compatibility with YAML experiments that only set these

    return args


def run_experiment(
    experiment: ExperimentDef,
    exp_index: int,
    wandb_project: str,
    global_data_source: str | None = None,
    global_data_file: str | None = None,
    log_file: Any | None = None,  # file handle for stdout/stderr capture
) -> ExperimentResult:
    """Run a single experiment and return its result summary."""
    name = experiment.name
    model_type = experiment.model

    print(f"\n{'=' * 60}")
    print(f"Experiment: {name}")
    print(f"Model: {model_type}")
    print(f"{'=' * 60}")

    # Build CLI args
    cli_args = build_train_args(experiment, wandb_project, global_data_source, global_data_file)
    full_cmd = [
        sys.executable,
        "-m",
        "tinylab.train",
        *cli_args,
    ]
    print(f"Command: {' '.join(full_cmd)}")

    start = time.time()

    # Capture stdout/stderr via PIPE, then write to log file in parent
    # This avoids pipe buffer deadlocks because the child writes to a PIPE
    # (which the parent reads and flushes to disk) rather than a shell redirect.
    stdout_pipe = subprocess.PIPE
    stderr_pipe = subprocess.PIPE

    proc = subprocess.Popen(
        full_cmd,
        start_new_session=True,
        stdout=stdout_pipe,
        stderr=stderr_pipe,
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
        stdout_data, stderr_data = proc.communicate()
        exit_code = proc.returncode
        # Write captured output to log file
        if log_file is not None and stdout_data:
            log_file.write(stdout_data.decode("utf-8", errors="replace"))
            log_file.flush()
        if log_file is not None and stderr_data:
            log_file.write(stderr_data.decode("utf-8", errors="replace"))
            log_file.flush()
    except Exception as exc:
        print(f"ERROR running experiment: {exc}")
        import traceback
        traceback.print_exc()
        exit_code = 1
    finally:
        signal.signal(signal.SIGINT, old_handler)

    elapsed = time.time() - start

    # Harvest metrics JSON from wandb/ output
    metrics: dict[str, Any] | None = None
    if exit_code == 0:
        import json as _json

        run_slug = build_run_slug(experiment)
        metrics_file = Path("wandb-data") / f"metrics-{run_slug}.json"
        if metrics_file.exists():
            try:
                with open(metrics_file) as _mf:
                    metrics = _json.load(_mf)
                if metrics is not None:
                    metrics["name"] = name
            except (_json.JSONDecodeError, KeyError):
                pass

    result = ExperimentResult(
        name=name,
        model=model_type,
        exit_code=exit_code,
        elapsed_seconds=elapsed,
        success=exit_code == 0,
        metrics=metrics,
    )

    if exit_code != 0:
        print(f"Experiment {name} FAILED (exit code {exit_code})")
    else:
        print(f"Experiment {name} completed in {elapsed:.1f}s")

    return result


_YAML_KEY = {"d_ff": "dff"}


def _yaml_key(axis: str) -> str:
    return _YAML_KEY.get(axis, axis)


def _is_flag(axis: str) -> bool:
    return AXES[axis] == (True,)


def _family_row(model: str, slug: str, overrides: dict[str, Any]) -> ExperimentDef:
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
    return ExperimentDef.from_dict(row)


def grid_rows() -> list[ExperimentDef]:
    """One row per axis value. Not the full cross product."""
    rows: list[ExperimentDef] = []
    swept = set(FAMILY_AXES)
    for model, axes in FAMILY_AXES.items():
        rows.append(_family_row(model, f"grid-{model}-base", {}))
        for axis in axes:
            values = AXES[axis]
            if _is_flag(axis):
                rows.append(_family_row(model, f"grid-{model}-{axis}", {axis: values[0]}))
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
        seen_lr.setdefault(row.model, set()).add(row.lr or 0)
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
    rows.append(_family_row("v0", "grid-v0-data-synthetic", {"data_file": DATA_FILES[1]}))
    return rows


@dataclass(frozen=True, slots=True)
class GridConfig:
    """Configuration for a grid benchmark run.

    Attributes:
        wandb_project: W&B project name.
        data_source: Top-level data source (e.g. 'local').
        data_file: Top-level data file path.
        experiments: List of experiment definitions.
    """

    wandb_project: str
    data_source: str
    data_file: str
    experiments: list[ExperimentDef]


def grid_config() -> GridConfig:
    return GridConfig(
        wandb_project="m2r-train-all",
        data_source="local",
        data_file=DATA_FILES[0],
        experiments=grid_rows(),
    )


def smoke_config() -> list[ExperimentDef]:
    rows: list[ExperimentDef] = []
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
        rows.append(ExperimentDef.from_dict(row))
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="M2R experiment launcher")
    parser.add_argument(
        "--config",
        type=str,
        default="tinylab/bench/experiments_grid_all.yaml",
        help="Path to experiment YAML file (default: tinylab/bench/experiments_grid_all.yaml)",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="bench/output",
        help="Directory for output files: grid_run.log, grid_metrics.jsonl (default: bench/output)",
    )
    parser.add_argument(
        "--profile",
        choices=("smoke", "grid"),
        default=None,
        help="Build rows from tinylab/catalog.py instead of a YAML file",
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
    parser.add_argument(
        "--wandb-project",
        type=str,
        default=None,
        help="Override W&B project name for this run",
    )
    args = parser.parse_args()

    experiments: list[ExperimentDef] = []
    config_path: Path
    global_data_source: str | None = None
    global_data_file: str | None = None

    if args.profile == "smoke":
        experiments = smoke_config()
        config_path = Path("<catalog:smoke>")
    elif args.profile == "grid":
        cfg = grid_config()
        experiments = cfg.experiments
        global_data_source = cfg.data_source
        global_data_file = cfg.data_file
        config_path = Path("<catalog:grid>")
    else:
        config_path = Path(args.config)
        if not config_path.exists():
            print(f"ERROR: Config file not found: {config_path}")
            print("Create a YAML file with experiment definitions and re-run.")
            sys.exit(1)
        with open(config_path) as f:
            yaml_config: dict[str, Any] = yaml.safe_load(f)

        experiments = [ExperimentDef.from_dict(e) for e in yaml_config.get("experiments", [])]
        global_data_source = yaml_config.get("data_source")
        global_data_file = yaml_config.get("data_file")
        global_compile = yaml_config.get("compile", False)
        global_compile_mode = yaml_config.get("compile_mode")
        global_wandb_offline = yaml_config.get("wandb_offline", False)
        global_total_tokens = yaml_config.get("total_tokens")
        global_wandb_project = yaml_config.get("wandb_project")

        if global_compile or global_compile_mode or global_wandb_offline or global_total_tokens or global_wandb_project:
            experiments = [
                ExperimentDef(**{
                    **e.to_dict(),
                    "compile": e.compile or bool(global_compile),
                    "compile_mode": global_compile_mode or e.compile_mode,
                    "wandb_offline": e.wandb_offline or bool(global_wandb_offline),
                    "total_tokens": global_total_tokens if global_total_tokens is not None else e.total_tokens,
                    "wandb_project": global_wandb_project or e.wandb_project,
                })
                for e in experiments
            ]

    if not experiments:
        print(f"ERROR: No experiments defined in {config_path}")
        sys.exit(1)

    # Filter to requested experiment
    if args.name:
        experiments = [e for e in experiments if e.name == args.name]
        if not experiments:
            print(f"ERROR: Experiment '{args.name}' not found in {config_path}")
            sys.exit(1)

    if args.model:
        experiments = [e for e in experiments if e.model == args.model]
        if not experiments:
            print(f"ERROR: Model '{args.model}' not found in {config_path}")
            sys.exit(1)

    # Override total_tokens across all experiments if specified
    if args.total_tokens is not None:
        experiments = [
            ExperimentDef(**{**exp.to_dict(), "total_tokens": args.total_tokens})
            if exp.total_tokens != args.total_tokens
            else exp
            for exp in experiments
        ]

    print(f"Loaded {len(experiments)} experiment(s) from {config_path}")

    # One W&B project for this entire grid run
    utc_ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    if args.profile == "grid":
        default_project = "m2r-train-all"
    elif args.profile == "fast":
        default_project = "m2r-train-fast"
    elif args.profile == "top":
        default_project = "m2r-train-top"
    elif args.wandb_project:
        default_project = args.wandb_project
    else:
        default_project = experiments[0].wandb_project or "m2r-train-all"
    actual_tokens = experiments[0].total_tokens or 20_000_000
    if actual_tokens >= 1_000_000_000:
        token_label = f"{actual_tokens // 1_000_000_000}b"
    elif actual_tokens >= 1_000_000:
        token_label = f"{actual_tokens // 1_000_000}m"
    else:
        token_label = f"{actual_tokens // 1_000}k"
    grid_project = f"{default_project}-{token_label}-{utc_ts}"
    print(f"Grid W&B project: {grid_project}")

    if args.dry_run:
        for exp in experiments:
            print(f"\n--- {exp.name} ---")
            print(" ".join(build_train_args(exp, grid_project, global_data_source, global_data_file)))
        return

    # Run experiments sequentially — write training output to a log file
    # so the parent process never blocks on a full pipe buffer
    results: list[ExperimentResult] = []
    skipped: list[str] = []
    interrupted = False

    log_path = Path(args.output_dir) / "grid_run.log"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with open(log_path, "w") as _log_fh:
        for i, exp in enumerate(experiments):
            if exp.disabled:
                print(f"\n[SKIPPED] {exp.name} (disabled)")
                skipped.append(exp.name)
                continue
            # All experiments in this grid run share the same W&B project
            try:
                result = run_experiment(
                    exp, i, grid_project, global_data_source, global_data_file,
                    log_file=_log_fh,
                )
            except SystemExit as _e:
                # Training main() calls sys.exit(0) on success — treat as completed
                # (should not happen with Popen, but catch it defensively)
                result = ExperimentResult(
                    name=exp.name,
                    model=exp.model,
                    exit_code=0,
                    elapsed_seconds=0,
                    success=True,
                    metrics=None,
                )
            results.append(result)

        # Print summary
        print(f"\n{'=' * 60}")
        print("SUMMARY")
        print(f"{'=' * 60}")
        for r in results:
            status = "PASS" if r.success else "FAIL"
            print(f"  {r.name:30s} {status} ({r.elapsed_seconds:6.1f}s)")
        for s in skipped:
            print(f"  {s:30s} SKIP")

        if interrupted:
            print("\n\nGrid sweep interrupted by user (Ctrl-C).")

        total_success = sum(1 for r in results if r.success)
        total_run = len(results)
        print(f"\n{total_success}/{total_run} experiments succeeded ({len(skipped)} skipped)")

        # ------------------------------------------------------------------
        # Write grid_metrics.jsonl — aggregate per-experiment metrics
        # ------------------------------------------------------------------
        try:
            jsonl_dir = Path(args.output_dir)
            jsonl_dir.mkdir(parents=True, exist_ok=True)
            jsonl_path = jsonl_dir / "grid_metrics.jsonl"

            import json as _json

            # Read existing entries (if any) to avoid duplicates
            existing_keys: set[str] = set()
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
                    slug = r.metrics.get("run_slug") if r.metrics else None
                    slug = slug or r.name
                    if slug in existing_keys:
                        continue  # skip duplicates
                    entry = {
                        "name": r.name,
                        "model": r.model,
                        "status": "success" if r.success else "failed",
                        "elapsed_seconds": r.elapsed_seconds,
                    }
                    if r.metrics is not None:
                        entry.update(r.metrics)
                    _jf.write(_json.dumps(entry) + "\n")
                    existing_keys.add(slug)

            # Count new entries written
            new_count = 0
            for r in results:
                slug = r.metrics.get("run_slug") if r.metrics else None
                slug = slug or r.name
                if slug not in existing_keys:
                    new_count += 1

            if new_count > 0:
                print(f"\nWrote {new_count} new entry(s) to {jsonl_path}")
            else:
                print(f"\nGrid metrics written to {jsonl_path}")
        except Exception as _exc:
            import traceback
            print(f"\nERROR writing grid metrics: {_exc}")
            traceback.print_exc()

        # Don't exit with non-zero on failures — let the Makefile handle it.
        # The grid completes ALL experiments and writes metrics regardless.
        if total_success != len(results):
            print(f"\nWARNING: {len(results) - total_success}/{total_run} experiment(s) failed.")
            print(f"Grid metrics still written. Check {args.output_dir}/grid_metrics.jsonl for details.")


if __name__ == "__main__":
    main()
