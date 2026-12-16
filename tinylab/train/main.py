"""Main training entrypoint for M2R.

Orchestrates setup, config, model creation, optimizer, W&B init,
and delegates the training loop to ``loop.py``.
"""

from __future__ import annotations

import argparse
import contextlib
import math
import os
import random
import time
from datetime import datetime
from pathlib import Path

# Apply Inductor env vars from YAML config before torch imports,
# because TORCHINDUCTOR_* vars are read at import time.
# This is needed for compile.env settings like
# TORCHINDUCTOR_MAX_AUTOTUNE_GEMM_BACKENDS to take effect.
import sys as _sys_check  # noqa: F401 — needed for sys.argv check below

_preload_compile_env: dict[str, str] = {}


def _preload_inductor_env() -> None:
    """Load TORCHINDUCTOR_* env vars from YAML compile.env before torch import."""
    import sys as _sys
    import yaml as _yaml

    config_path = None
    _args = _sys.argv[1:]
    for _i, _arg in enumerate(_args):
        if _arg.startswith("--config="):
            config_path = _arg.split("=", 1)[1]
        elif _arg in ("--config",) and _i + 1 < len(_args):
            config_path = _args[_i + 1]

    if config_path and os.path.isfile(config_path):
        try:
            _exp = _yaml.safe_load(Path(config_path).read_text())
            _compile_env = _exp.get("compile", {}).get("env", {})
            for _k, _v in _compile_env.items():
                if _k.startswith("TORCHINDUCTOR_"):
                    os.environ[_k] = str(_v)
        except Exception:
            pass  # Non-fatal; torch will use defaults


_preload_inductor_env()

import torch
import wandb
import yaml

from .config import Config
from ..config import DatasetEntry
from ..catalog import tokenizer_for, trainable_names
from ..data.dataset import TokenizedDataset
from ..data.nemotron_datasets import (
    NemotronPretrainDataset,
    NemotronSFTDataset,
    is_nemotron_pretrain,
    is_nemotron_sft,
)
from ..data.datasets_config import get_dataset_config
from ..data.mixed_dataset import MixedDataset
from .config import assemble_model_kwargs, apply_cli_overrides
from .models import build_model, count_params
from .scheduler import CosineWarmupScheduler
from .loop import training_loop
from .session import TrainingSession
from ..bench.runners.launch import build_run_slug


def _load_experiment_config(path: str) -> dict:
    """Load a YAML experiment config file.

    Expected structure:
        model: {type, d_model, n_layers, n_rounds, n_experts, window, ...}
        train: {total_tokens, lr, warmup_steps, ...}
        data: {sequence_length, data_source, tokenizer, ...}
        datasets: [{key, tokens, mix}, ...]  # optional, enables MixedDataset
        pipeline: [{name, dataset, total_tokens, lr, warmup_steps, weight_decay, ...}, ...]

    Returns the raw dict.
    """
    data = yaml.safe_load(Path(path).read_text())
    for section in ("model", "train", "data"):
        if section not in data:
            raise ValueError(f"YAML config missing required section: '{section}'")
    return data


def _parse_datasets_section(datasets_yaml: list[dict] | None) -> list:
    """Parse a top-level 'datasets:' section into DatasetEntry objects.

    Each entry in the YAML must have a 'key' matching a dataset in
    datasets.yaml.  'tokens' and 'mix' are optional (defaults: 0, 1.0).

    Returns a list of DatasetEntry instances, or an empty list if the
    section is missing or empty.  Raises ValueError for unknown keys.
    """
    if not datasets_yaml:
        return []

    from ..data.datasets_config import get_dataset_config as _get_cfg

    entries: list = []
    for raw in datasets_yaml:
        key = raw.get("key", "")
        if not key:
            raise ValueError("datasets entry missing required 'key' field")
        resolved = _get_cfg(key)
        if resolved is None:
            raise ValueError(
                f"Unknown dataset key {key!r} in top-level 'datasets:' section. "
                f"Check spelling against tinylab/data/datasets.yaml."
            )
        entries.append(
            DatasetEntry(
                key=key,
                tokens=raw.get("tokens", 0),
                mix=raw.get("mix", 1.0),
            )
        )
    return entries


def _apply_experiment_config(args: argparse.Namespace, config: Config, exp: dict) -> None:
    """Apply YAML experiment config overrides to the Config object.

    Only sets fields that are not already overridden by CLI args.
    """
    # Model overrides
    if args.model == "composition":
        exp_model = exp.get("model", {})
        for key in ("d_model", "n_layers", "window", "d_state", "d_ff", "act", "readout", "d_head", "q_heads", "kv_heads", "vocab_size"):
            if key in exp_model and getattr(args, key, None) is None:
                val = exp_model[key]
                object.__setattr__(config.model, key, val)
                if key == "d_ff":
                    object.__setattr__(config.model, "d_ff_override", val)
        # Composition-specific args — write to both args AND config.model
        # so they survive into the checkpoint config.
        if args.n_rounds is None and "n_rounds" in exp_model:
            args.n_rounds = exp_model["n_rounds"]
        if args.n_experts is None and "n_experts" in exp_model:
            args.n_experts = exp_model["n_experts"]
        if args.n_rounds is not None:
            object.__setattr__(config.model, "n_rounds", args.n_rounds)
        if args.n_experts is not None:
            object.__setattr__(config.model, "n_experts", args.n_experts)
        # MoL (Mixture of Layers)
        if "mol_enabled" in exp_model:
            object.__setattr__(config.model, "mol_enabled", exp_model["mol_enabled"])
        if "mol_d_thin" in exp_model:
            object.__setattr__(config.model, "mol_d_thin", exp_model["mol_d_thin"])
        if "mol_n_blocks" in exp_model:
            object.__setattr__(config.model, "mol_n_blocks", exp_model["mol_n_blocks"])
        if "mol_k_active" in exp_model:
            object.__setattr__(config.model, "mol_k_active", exp_model["mol_k_active"])
        if "mol_d_ff" in exp_model:
            object.__setattr__(config.model, "mol_d_ff", exp_model["mol_d_ff"])
        if "mol_n_shared" in exp_model:
            object.__setattr__(config.model, "mol_n_shared", exp_model["mol_n_shared"])
        if "mol_load_balancing_coef" in exp_model:
            object.__setattr__(config.model, "mol_load_balancing_coef", exp_model["mol_load_balancing_coef"])
        if "mol_layers" in exp_model:
            mol_layers = exp_model["mol_layers"]
            if isinstance(mol_layers, list):
                mol_layers = tuple(mol_layers)
            elif isinstance(mol_layers, str) and mol_layers.strip():
                mol_layers = tuple(int(x) for x in mol_layers.split(","))
            object.__setattr__(config.model, "mol_layers", mol_layers if mol_layers else ())
        # Mamba-3 alignment (arXiv:2603.15569)
        if "mamba3_mimo_rank" in exp_model:
            object.__setattr__(config.model, "mamba3_mimo_rank", exp_model["mamba3_mimo_rank"])
        if "mamba3_trapezoidal" in exp_model:
            object.__setattr__(config.model, "mamba3_trapezoidal", exp_model["mamba3_trapezoidal"])
        if "mamba3_bc_norm" in exp_model:
            object.__setattr__(config.model, "mamba3_bc_norm", exp_model["mamba3_bc_norm"])
        # re_inject: control cross-attention reinjection layer
        if "re_inject" in exp_model:
            object.__setattr__(config.model, "re_inject", exp_model["re_inject"])
        # LoGo attention
        if "logo" in exp_model:
            object.__setattr__(config.model, "logo", exp_model["logo"])
        if "logo_pool_ratio" in exp_model:
            object.__setattr__(config.model, "logo_pool_ratio", exp_model["logo_pool_ratio"])
        if "logo_local_mode" in exp_model:
            object.__setattr__(config.model, "logo_local_mode", exp_model["logo_local_mode"])
        if "logo_local_window" in exp_model:
            object.__setattr__(config.model, "logo_local_window", exp_model["logo_local_window"])
        if "logo_local_chunk_size" in exp_model:
            object.__setattr__(config.model, "logo_local_chunk_size", exp_model["logo_local_chunk_size"])
        if "logo_global_window" in exp_model:
            object.__setattr__(config.model, "logo_global_window", exp_model["logo_global_window"])
        if "logo_global_chunk_size" in exp_model:
            object.__setattr__(config.model, "logo_global_chunk_size", exp_model["logo_global_chunk_size"])
        if "chunk_size" in exp_model:
            object.__setattr__(config.model, "chunk_size", exp_model["chunk_size"])
        if "logo_n_state" in exp_model:
            object.__setattr__(config.model, "logo_n_state", exp_model["logo_n_state"])
        if "logo_dt_min" in exp_model:
            object.__setattr__(config.model, "logo_dt_min", exp_model["logo_dt_min"])
        if "logo_dt_max" in exp_model:
            object.__setattr__(config.model, "logo_dt_max", exp_model["logo_dt_max"])
        if "logo_local_recurrent" in exp_model:
            object.__setattr__(config.model, "logo_local_recurrent", exp_model["logo_local_recurrent"])
        if "logo_global_recurrent" in exp_model:
            object.__setattr__(config.model, "logo_global_recurrent", exp_model["logo_global_recurrent"])
        if "logo_reinject_chunk_size" in exp_model:
            object.__setattr__(config.model, "logo_reinject_chunk_size", exp_model["logo_reinject_chunk_size"])
        if "logo_anchor_local_mode" in exp_model:
            object.__setattr__(config.model, "logo_anchor_local_mode", exp_model["logo_anchor_local_mode"])
        if "logo_looped_local_mode" in exp_model:
            object.__setattr__(config.model, "logo_looped_local_mode", exp_model["logo_looped_local_mode"])
        # LoGo gate and context norm — must be set on config.model so they
        # survive into the checkpoint config dict (assemble_model_kwargs
        # reads from config.model, not from kwargs).
        if "logo_gate" in exp_model:
            object.__setattr__(config.model, "logo_gate", exp_model["logo_gate"])
        if "logo_ctx_norm" in exp_model:
            object.__setattr__(config.model, "logo_ctx_norm", exp_model["logo_ctx_norm"])
        if "logo_hymba" in exp_model:
            object.__setattr__(config.model, "logo_hymba", exp_model["logo_hymba"])
        # AMX v1 fixes: adaptive softmax, routing stat, imitation loss
        if args.adaptive_softmax is None and exp_model.get("adaptive_softmax"):
            args.adaptive_softmax = True
            object.__setattr__(config.model, "adaptive_softmax", True)
        if getattr(args, "route_stat", None) is None and "route_stat" in exp_model:
            object.__setattr__(args, "route_stat", exp_model["route_stat"])
            object.__setattr__(config.model, "route_stat", exp_model["route_stat"])
        if getattr(args, "imitation_lambda", None) is None and "imitation_lambda" in exp_model:
            object.__setattr__(args, "imitation_lambda", exp_model["imitation_lambda"])
            object.__setattr__(config.model, "imitation_lambda", exp_model["imitation_lambda"])
        if getattr(args, "imitation_use_hidden_mse", False) is False and exp_model.get("imitation_use_hidden_mse"):
            object.__setattr__(args, "imitation_use_hidden_mse", True)
            object.__setattr__(config.model, "imitation_use_hidden_mse", True)

    # Train overrides
    exp_train = exp.get("train", {})
    for key in ("total_tokens", "lr", "warmup_steps", "warmup_pct", "weight_decay", "grad_clip", "seed", "log_every", "ckpt_every", "val_every", "min_tok_s", "dtype"):
        if key not in exp_train:
            continue
        val = exp_train[key]
        # Only apply if not overridden by CLI
        if key == "total_tokens" and args.total_tokens is not None:
            continue
        if key == "lr" and args.lr is not None:
            continue
        if key == "warmup_steps" and args.warmup is not None:
            continue
        if key == "warmup_pct" and getattr(args, "warmup_pct", None) is not None:
            continue
        if key == "weight_decay" and args.weight_decay is not None:
            continue
        if key == "grad_clip" and args.grad_clip is not None:
            continue
        if key == "min_tok_s" and args.min_tok_s is not None:
            continue
        if key == "seed":
            object.__setattr__(config.train, "seed", val)
        elif key == "lr":
            object.__setattr__(config.optim, "lr", val)
        elif key == "warmup_steps":
            object.__setattr__(config.optim, "warmup_steps", val)
        elif key == "warmup_pct":
            object.__setattr__(config.train, "warmup_pct", val)
        elif key == "weight_decay":
            object.__setattr__(config.optim, "weight_decay", val)
        elif key == "grad_clip":
            object.__setattr__(config.optim, "grad_clip", val)
        elif key == "total_tokens":
            object.__setattr__(config.train, "total_tokens", val)
        elif key == "min_tok_s":
            object.__setattr__(config.train, "min_tok_s", val)
        elif key == "log_every":
            object.__setattr__(config.train, "log_every", val)
        elif key == "ckpt_every":
            object.__setattr__(config.train, "ckpt_every", val)
        elif key == "val_every":
            object.__setattr__(config.train, "val_every", val)
        elif key == "dtype":
            object.__setattr__(config.train, "dtype", val)

    # Compile overrides
    exp_compile = exp.get("compile", {})
    if "mode" in exp_compile:
        mode = exp_compile["mode"]
        if mode in ("default", "reduce-overhead", "max-autotune"):
            args.compile = True
            args.compile_mode = mode
    # Apply compile-time env vars from config (max-autotune, CPU optimization).
    # NOTE: TORCHINDUCTOR_* vars are also preloaded at module import time
    # (before torch imports) via _preload_inductor_env(). This block handles
    # non-TorchInductor compile env vars and any vars set after import.
    compile_env = exp_compile.get("env", {})
    for k, v in compile_env.items():
        os.environ[k] = str(v)

    # Data overrides
    exp_data = exp.get("data", {})
    if args.seq_len is None and "sequence_length" in exp_data:
        object.__setattr__(config.data, "sequence_length", exp_data["sequence_length"])
    if args.data_source is None and "data_source" in exp_data:
        object.__setattr__(config.data, "data_source", exp_data["data_source"])

    # Fix layer_types to match n_layers (object.__setattr__ bypasses model_post_init)
    if len(config.model.layer_types) != config.model.n_layers:
        object.__setattr__(
            config.model,
            "layer_types",
            tuple(("lin", "swa")[(i % 2)] for i in range(config.model.n_layers)),
        )


def _resume_checkpoint(args: argparse.Namespace, config: Config, model, optimizer, scheduler, step_offset: int = 0) -> tuple:
    """Load a checkpoint and return (step, tokens_seen, best_val_loss).

    Returns the step counter and tokens seen so far from the checkpoint.
    If resume fails (file not found or incompatible), returns (0, 0, inf).
    """
    ckpt_path = Path(args.resume_from)
    if not ckpt_path.exists():
        print(f"WARNING: Resume checkpoint not found: {ckpt_path}")
        return (0, 0, float("inf"))

    print(f"Resuming from checkpoint: {ckpt_path}")
    ckpt = torch.load(ckpt_path, map_location="cpu", weights_only=False)

    # Load model state
    model.load_state_dict(ckpt["model_state"])
    print(f"  Model state loaded")

    # Load optimizer state
    optimizer.load_state_dict(ckpt["optimizer_state"])
    print(f"  Optimizer state loaded")

    # Load config from checkpoint (verify compatibility)
    ckpt_config = ckpt.get("config", {})
    if ckpt_config:
        ckpt_model = ckpt_config.get("model", {})
        if ckpt_model.get("d_model") != config.model.d_model:
            print(f"  WARNING: d_model mismatch (ckpt={ckpt_model.get('d_model')}, current={config.model.d_model})")
        if ckpt_model.get("n_layers") != config.model.n_layers:
            print(f"  WARNING: n_layers mismatch (ckpt={ckpt_model.get('n_layers')}, current={config.model.n_layers})")

    # Load training state
    step = ckpt.get("step", 0) + step_offset
    tokens_seen = ckpt.get("tokens_seen", 0)
    best_val_loss = ckpt.get("best_val_loss", float("inf"))

    # Update scheduler to continue from checkpoint step
    scheduler.total_steps = config.train.total_tokens // (config.data.sequence_length or 16384)
    scheduler.warmup_steps = config.optim.warmup_steps
    scheduler.base_lr = config.optim.lr

    print(f"  Resumed at step {step}, tokens_seen={tokens_seen:,}, best_val_loss={best_val_loss:.4f}")
    return (step, tokens_seen, best_val_loss)


def train(args: argparse.Namespace) -> None:
    """Single-stage or YAML-driven multi-stage training entrypoint.

    If ``--config`` is set, loads the YAML experiment config, iterates over
    the ``pipeline`` section, and runs each stage sequentially (resuming
    checkpoints between stages).

    Otherwise runs a single training stage using CLI args + defaults.
    """
    # ------------------------------------------------------------------
    # YAML experiment config → multi-stage pipeline
    # ------------------------------------------------------------------
    if args.config is not None:
        _train_pipeline(args)
        return

    _wandb_login(offline=args.wandb_offline)

    # ------------------------------------------------------------------
    # Reproducibility
    # ------------------------------------------------------------------
    config = Config()

    # Maximize CPU utilization for training (only if not already set)
    if torch.get_num_threads() < os.cpu_count():
        torch.set_num_threads(os.cpu_count())
        torch.set_num_interop_threads(os.cpu_count())

    # ------------------------------------------------------------------
    # CLI overrides (apply after Config() is built)
    # ------------------------------------------------------------------
    apply_cli_overrides(args, config)

    # ------------------------------------------------------------------
    # Model kwargs assembly
    # ------------------------------------------------------------------
    model_kwargs = assemble_model_kwargs(args, config)

    # Tokenizer comes from the catalog. Do not keep a second name list here.
    print("Phase 1: Tokenizer")
    if args.model not in trainable_names():
        raise ValueError(f"Model {args.model!r} is not in the catalog. Add it to tinylab/catalog.py before training.")
    required = tokenizer_for(args.model)
    if args.tokenizer_type is None:
        args.tokenizer_type = required
        print(f"Tokenizer: auto-selected {required!r} for model {args.model!r}")
    elif args.tokenizer_type != required:
        raise ValueError(
            f"Model {args.model!r} requires {required!r} tokenizer, got {args.tokenizer_type!r}. See tinylab/catalog.py."
        )
    # Persist tokenizer type to config so it survives into the checkpoint
    object.__setattr__(config.data, "tokenizer", args.tokenizer_type)

    torch.manual_seed(config.train.seed)
    random.seed(config.train.seed)

    # ------------------------------------------------------------------
    # Device (default: cpu, override with --device=mps on Apple Silicon)
    # ------------------------------------------------------------------
    device_name = getattr(args, "device", "cpu") or "cpu"
    if device_name == "mps" and not torch.backends.mps.is_available():
        print("WARNING: MPS not available, falling back to CPU")
        device_name = "cpu"
    device = torch.device(device_name)
    print(f"  Device: {device_name}")

    # ------------------------------------------------------------------
    # Model
    # ------------------------------------------------------------------
    print("Phase 2: Model build")
    model = build_model(config, args.model, **model_kwargs)
    model = model.to(device)
    stored, trainable = count_params(model)
    print(f"Phase 2 done: {stored:,} stored params")

    # ------------------------------------------------------------------
    # Experiment header
    # ------------------------------------------------------------------
    print("Phase 3: Dataset")
    # Local data always uses TokenizedDataset directly — skip Nemotron wrappers
    # that trigger HF network calls regardless of --data-source override.
    if config.data.data_source == "local" and config.data.data_file:
        print("  Loading TokenizedDataset (local)...")
        dataset = TokenizedDataset(
            seq_length=config.data.sequence_length,
            vocab_size=config.model.vocab_size,
            tokenizer_type=args.tokenizer_type,
            dataset_name=config.data.dataset_name,
            dataset_config=config.data.dataset_config,
            data_source=config.data.data_source,
            data_file=config.data.data_file,
        )
        print(f"Phase 3 done: {config.data.data_source} {config.data.data_file}")
    elif is_nemotron_pretrain(config.data.dataset_name):
        dataset = NemotronPretrainDataset(
            tokenizer_type=args.tokenizer_type,
            seq_length=config.data.sequence_length,
            cache_dir=None,
            seed=config.train.seed,
            vocab_size=config.model.vocab_size,
            dataset_config=config.data.dataset_config,
        )
        print(f"  Data source:  Nemotron Pretrain (config={config.data.dataset_config})")
    elif is_nemotron_sft(config.data.dataset_name):
        dataset = NemotronSFTDataset(
            tokenizer_type=args.tokenizer_type,
            seq_length=config.data.sequence_length,
            cache_dir=None,
            seed=config.train.seed,
            vocab_size=config.model.vocab_size,
        )
        print(f"  Data source:  Nemotron SFT (auto-detected from {config.data.dataset_name})")
    else:
        print("  Loading TokenizedDataset...")
        dataset = TokenizedDataset(
            seq_length=config.data.sequence_length,
            vocab_size=config.model.vocab_size,
            tokenizer_type=args.tokenizer_type,
            dataset_name=config.data.dataset_name,
            dataset_config=config.data.dataset_config,
            data_source=config.data.data_source,
            data_file=config.data.data_file,
        )
        print(f"Phase 3 done: {config.data.data_source} {config.data.data_file}")

    # If num_epochs is set, compute total_tokens from dataset size.
    # Priority: CLI --num-epochs > config.data.num_epochs > default (1).
    # Otherwise use config.train.total_tokens as-is.
    #
    # For streaming HF datasets, dataset.num_samples is a meaningless
    # hardcoded default (8192). Use dataset.num_rows instead, which
    # counts actual rows from cached parquet metadata.
    num_epochs = getattr(args, "num_epochs", None)
    if num_epochs is None:
        num_epochs = config.data.num_epochs
    if num_epochs is not None and num_epochs > 0:
        num_tokens = dataset.num_rows
        if num_tokens > 0:
            total_tokens = int(num_epochs * num_tokens)
            object.__setattr__(config.train, "total_tokens", total_tokens)
            print(f"  num_epochs={num_epochs} -> total_tokens={total_tokens:,} (dataset_tokens={num_tokens:,})")
        else:
            raise ValueError(
                f"num_epochs={num_epochs} is set but dataset.num_rows=0. "
                "Cannot compute total_tokens from epochs. "
                "Set total_tokens explicitly in the config or CLI, or "
                "run the dataset once with internet access to cache parquet files."
            )
    # Compute actual tokens per step (batch_size × seq_length).
    actual_tokens_per_step = config.data.batch_size * config.data.sequence_length
    total_steps = config.train.total_tokens // actual_tokens_per_step
    effective_log_every = min(config.train.log_every, max(1, total_steps // 4))

    print("\n" + "=" * 80)
    run_label = args.wandb_run_name or args.model
    print(f"  EXPERIMENT: {run_label}")
    print(f"  Model:      {args.model}  (stored={stored:,} | trainable={trainable:,})")
    print(f"  Data:       {args.data_source}")
    if args.data_file:
        print(f"  Data file:  {args.data_file}")
    print(f"  Dataset:    {config.data.dataset_name} (config={config.data.dataset_config})")
    print(f"  Tokenizer:  {args.tokenizer_type} (vocab={dataset.tokenizer.vocab_size:,})")
    print(f"  Seq len:    {config.data.sequence_length:,}")
    print(f"  Tokens/step: {actual_tokens_per_step:,} (batch_size={config.data.batch_size} x seq_len={config.data.sequence_length:,})")
    print(f"  Total steps: {total_steps:,}  (total tokens: {config.train.total_tokens:,})")
    print(
        f"  Log every:   {effective_log_every} steps | Eval every: {config.train.val_every} steps | Snapshot every: {effective_log_every * 2} steps"
    )
    print(f"  Seed:        {config.train.seed}")
    # Sync args.dtype from config when not set on CLI — ensures headers,
    # W&B config, and amp logic all see the same value.
    if args.dtype is None:
        args.dtype = getattr(config.train, "dtype", None) or "fp32"
    use_amp = args.dtype is not None and args.dtype != "fp32"
    use_cp = args.use_checkpointing
    amp_dtype = torch.bfloat16 if args.dtype == "bf16" else torch.float16
    if use_amp:
        model = model.to(amp_dtype)
        print(f"  Mixed precision: {args.dtype}")
    if use_cp:
        print("  Gradient checkpointing: ON")
    print("=" * 80)

    # Make all parameters trainable
    for p in model.parameters():
        p.requires_grad = True

    # ------------------------------------------------------------------
    # Optimizer (factory — supports adamw, lion, sophia, muon)
    # ------------------------------------------------------------------
    from tinylab.train.optimizers import (
        AdamW,
        Lion,
        SophiaG,
        Muon,
        MuonWithAuxAdam,
    )

    optimizer_name = config.optim.name.lower()

    if optimizer_name == "muon":
        # Muon: 2D-only (SSD mimo_B_expand is 3D, goes to AdamW)
        muon_params = [p for p in model.parameters() if p.ndim == 2]
        other_params = [p for p in model.parameters() if p.ndim != 2]
        ns_coefficients = tuple(float(x) for x in config.optim.muon_ns_coefficients.split(","))
        optimizer = MuonWithAuxAdam([
            dict(
                params=muon_params,
                lr=config.optim.lr,
                weight_decay=config.optim.weight_decay,
                momentum=config.optim.muon_momentum,
                ns_steps=config.optim.muon_ns_steps,
                ns_coefficients=ns_coefficients,
                adjust_lr_fn=config.optim.muon_adjust_lr_fn,
            ),
            dict(
                params=other_params,
                lr=config.optim.lr * 0.1,
                weight_decay=config.optim.weight_decay,
                betas=(config.optim.beta1, config.optim.beta2),
            ),
        ])
    elif optimizer_name == "sophia":
        optimizer = SophiaG(
            model.parameters(),
            lr=config.optim.lr,
            betas=(config.optim.beta1, config.optim.beta2),
            weight_decay=config.optim.weight_decay,
            rho=config.optim.sophia_rho,
            update_interval=config.optim.sophia_update_interval,
        )
        optimizer.set_batch_tokens(config.optim.sophia_batch_tokens)
    elif optimizer_name == "lion":
        optimizer = Lion(
            model.parameters(),
            lr=config.optim.lr,
            betas=(config.optim.beta1, config.optim.beta2),
            weight_decay=config.optim.weight_decay,
        )
    elif optimizer_name == "ademamix":
        from tinylab.train.optimizers import AdEMAMix
        optimizer = AdEMAMix(
            model.parameters(),
            lr=config.optim.lr,
            betas=(config.optim.beta1, config.optim.beta2, 0.9999),
            weight_decay=config.optim.weight_decay,
            alpha=config.optim.ademamix_alpha,
            beta3_warmup=config.optim.ademamix_beta3_warmup,
            alpha_warmup=config.optim.ademamix_alpha_warmup,
        )
    elif optimizer_name == "ademp":
        from tinylab.train.optimizers import AdamP
        optimizer = AdamP(
            model.parameters(),
            lr=config.optim.lr,
            betas=(config.optim.beta1, config.optim.beta2),
            weight_decay=config.optim.weight_decay,
            delta=config.optim.ademp_delta,
            wd_ratio=config.optim.ademp_wd_ratio,
        )
    else:
        # AdamW: eps must be dtype-aware for fp16 training.
        # eps=1e-8 underflows to 0.0 in fp16, causing division by zero.
        # fp16-safe minimum: 1e-3 (fp16 denormal floor).
        adamw_eps = 1e-3 if use_amp and amp_dtype == torch.float16 else 1e-8
        optimizer = AdamW(
            model.parameters(),
            lr=config.optim.lr,
            betas=(config.optim.beta1, config.optim.beta2),
            weight_decay=config.optim.weight_decay,
            eps=adamw_eps,
        )

    # ------------------------------------------------------------------
    # LR scheduler
    # ------------------------------------------------------------------
    scheduler = CosineWarmupScheduler(
        warmup_steps=config.optim.warmup_steps,
        total_steps=total_steps,
        base_lr=config.optim.lr,
    )

    # ------------------------------------------------------------------
    # W&B run
    # ------------------------------------------------------------------
    utc_ts = datetime.now().strftime("%Y%m%d_%H%M")
    exp_idx = getattr(args, "experiment_idx", None)

    # Build canonical slug from launch.py's build_run_slug() for consistency.
    slug_dict = {
        "model": args.model,
        "d_model": config.model.d_model,
        "n_layers": config.model.n_layers,
        "seq_len": config.data.sequence_length,
        "lr": args.lr,
        "total_tokens": config.train.total_tokens,
        "window": config.model.window if hasattr(config.model, "window") else None,
        "dff": config.model.dff if hasattr(config.model, "dff") else None,
        "latent_tokens": config.model.latent_tokens if hasattr(config.model, "latent_tokens") else None,
        "fp_thresh": args.fp_thresh if hasattr(args, "fp_thresh") and args.fp_thresh is not None else None,
        "max_iter": args.max_iter if hasattr(args, "max_iter") and args.max_iter is not None else None,
        "layer_types": config.model.layer_types if hasattr(config.model, "layer_types") and config.model.layer_types else None,
        "act": config.model.act if hasattr(config.model, "act") and config.model.act else None,
        "n_experts": config.model.n_experts if hasattr(config.model, "n_experts") else None,
        "k_experts": config.model.k_experts if hasattr(config.model, "k_experts") else None,
        "d_state": config.model.d_state if hasattr(config.model, "d_state") else None,
        "training_mode": config.model.training_mode if hasattr(config.model, "training_mode") else None,
        "dtype": config.model.dtype if hasattr(config.model, "dtype") else None,
        "init_std": config.model.init_std if hasattr(config.model, "init_std") else None,
        "warmup": config.train.warmup if hasattr(config.train, "warmup") else None,
        "stepsize": config.model.stepsize if hasattr(config.model, "stepsize") else None,
        "stepsize_decay": config.model.stepsize_decay if hasattr(config.model, "stepsize_decay") else None,
        "decay_patience": config.model.decay_patience if hasattr(config.model, "decay_patience") else None,
        "seq_len_cap": config.data.seq_len_cap if hasattr(config.data, "seq_len_cap") else None,
    }
    slug = build_run_slug(slug_dict) + f"_{utc_ts}"

    base_run_name = f"train__{args.model}__d{config.model.d_model}__{config.model.n_layers}l{config.model.d_model}__lr{args.lr:g}__{args.tokenizer_type}__{config.data.sequence_length}__{utc_ts}"
    run_name = base_run_name if exp_idx is None else f"{base_run_name}-{exp_idx:04d}"

    tok_tag_abbrev = {"amx_bpe": "bpe", "unicode": "uni"}.get(args.tokenizer_type, args.tokenizer_type)
    lr_tag = f"lr{args.lr:g}".replace(".", "p")
    d_model_tag = f"d{config.model.d_model}"
    ckpt_slug = f"{args.model}__{d_model_tag}__{config.model.n_layers}l{config.model.d_model}__{lr_tag}__{tok_tag_abbrev}__{config.data.sequence_length}__{utc_ts}"
    if exp_idx is not None:
        ckpt_slug += f"-{exp_idx:04d}"

    _effective_depth = config.model.n_layers
    _loop_r = getattr(args, "loop_r", None) or model_kwargs.get("loop_r")
    if args.model == "v0-looped-sandwich" and _loop_r:
        _effective_depth = _loop_r * config.model.n_layers

    if args.wandb_project is None:
        args.wandb_project = config.train.wandb_project

    run = None
    if os.environ.get("WANDB_MODE") == "disabled":
        print("W&B: disabled (using noop run)", flush=True)
        run = wandb.init(mode="disabled", project=args.wandb_project, name=args.wandb_run_name or run_name)
    else:
        for _attempt in range(3):
            try:
                run = wandb.init(
                    project=args.wandb_project,
                    name=args.wandb_run_name or run_name,
                    config={
                        "model_type": args.model,
                        "stored_params": stored,
                        "trainable_params": trainable,
                        "d_model": config.model.d_model,
                        "n_layers": config.model.n_layers,
                        "loop_r": _loop_r,
                        "effective_depth": _effective_depth,
                        "layer_types": list(config.model.layer_types),
                        "q_heads": config.model.q_heads,
                        "d_head": config.model.d_head,
                        "kv_heads": config.model.kv_heads,
                        "window": config.model.window,
                        "d_state": config.model.d_state,
                        "d_ff": config.model.d_ff,
                        "vocab_size": config.model.vocab_size,
                        "act": config.model.act,
                        "adaptive_softmax": config.model.adaptive_softmax,
                        "chunks": config.model.chunks,
                        "learning_rate": config.optim.lr,
                        "min_lr_ratio": config.optim.min_lr_ratio,
                        "warmup_steps": config.optim.warmup_steps,
                        "weight_decay": config.optim.weight_decay,
                        "beta1": config.optim.beta1,
                        "beta2": config.optim.beta2,
                        "grad_clip": config.optim.grad_clip,
                        "sequence_length": config.data.sequence_length,
                        "tokens_per_step": config.train.tokens_per_step,
                        "total_tokens": config.train.total_tokens,
                        "total_steps": total_steps,
                        "num_epochs": getattr(args, "num_epochs", None),
                        "seed": config.train.seed,
                        "dtype": config.train.dtype,
                        "tokenizer_type": args.tokenizer_type,
                    },
                    dir=args.wandb_dir,
                    settings=wandb.Settings(),
                )
                break
            except Exception as exc:
                print(f"W&B init attempt {_attempt + 1}/3 failed: {exc}, retrying in 5s...")
                time.sleep(5)
        if run is None:
            print("W&B: all init attempts failed, running offline")
            run = wandb.init(
                mode="offline",
                project=args.wandb_project,
                name=args.wandb_run_name or run_name,
            )

    # ------------------------------------------------------------------
    # Model vocab size
    # ------------------------------------------------------------------
    model_vocab_size = model.emb.shape[0]
    model_vocab_entropy = math.log(model_vocab_size)
    print(f"Model vocab (actual): {model_vocab_size:,}", flush=True)
    print(f"Vocab entropy baseline: {model_vocab_entropy:.4f} nats (log({model_vocab_size}))", flush=True)
    print(f"Loss normalization: enabled (raw / {model_vocab_entropy:.4f})", flush=True)

    # ------------------------------------------------------------------
    # torch.compile
    # ------------------------------------------------------------------
    # torch.compile on MPS is broken in PyTorch 2.15: Inductor's Metal
    # backend fails to compile shaders for the backward pass
    # ("failed to compile c10/metal/atomic.h"). The Metal kernels are
    # already highly optimized, so there is no performance benefit to
    # compiling on MPS. Disable compile when device is mps.
    compile_enabled = args.compile and device_name != "mps"
    if args.compile and device_name == "mps":
        print("torch.compile: OFF (disabled on MPS — Metal kernels already optimized)")
    elif compile_enabled:
        # compiled_loss chunks the vocab projection at 512 tokens,
        # giving ~7.7x speedup over naive tied_logits+CE.
        # enable_compile() wraps compiled_loss with torch.compile so
        # both forward and backward run inside a single compiled graph.
        # Warmup uses the actual training sequence length so the graph
        # is valid for the full context size.
        compile_mode = getattr(args, "compile_mode", "reduce-overhead")
        print(f"torch.compile: ON (mode={compile_mode})")
        model.enable_compile(mode=compile_mode)
        warmup_seq = int(config.data.sequence_length)
        warmup_input = torch.randint(
            0,
            model_vocab_size,
            (1, warmup_seq),
            device=device,
        )
        warmup_target = torch.randint(
            0,
            model_vocab_size,
            (1, warmup_seq),
            device=device,
        )
        with torch.autocast(device_type=device_name, dtype=amp_dtype) if use_amp else contextlib.nullcontext():
            loss = model.compiled_loss(warmup_input, warmup_target, None, use_checkpointing=use_cp)
            loss.backward()
        print(f"torch.compile warmup: done (seq_len={warmup_seq}, batch=1)")
        # Second warmup with actual batch_size to avoid re-trace on first training batch
        warmup_batch = int(config.data.batch_size)
        vocab_sz = int(model_vocab_size)
        warmup_input_bs = torch.randint(0, vocab_sz, (warmup_batch, warmup_seq), device=device)
        warmup_target_bs = torch.randint(0, vocab_sz, (warmup_batch, warmup_seq), device=device)
        with torch.autocast(device_type=device_name, dtype=amp_dtype) if use_amp else contextlib.nullcontext():
            loss_bs = model.compiled_loss(warmup_input_bs, warmup_target_bs, None, use_checkpointing=use_cp)
            loss_bs.backward()
        print(f"torch.compile warmup: done (seq_len={warmup_seq}, batch={warmup_batch})")
    else:
        print("torch.compile: OFF")

    # ------------------------------------------------------------------
    # Quiet-STaR-Lite: reasoning mode setup
    # ------------------------------------------------------------------
    reasoning_mode = getattr(args, "reasoning_mode", False)
    THINK_TOKEN = getattr(args, "think_token_id", None)
    THINK_END_TOKEN = getattr(args, "think_end_token_id", None)
    ANSWER_TOKEN = getattr(args, "answer_token_id", None)
    ANSWER_END_TOKEN = getattr(args, "answer_end_token_id", None)

    if reasoning_mode:
        print("=" * 60)
        print("Quiet-STaR-Lite: REASONING MODE ENABLED")
        print("=" * 60)
        print(f"  Thought length: {args.think_min_len}-{args.think_max_len} tokens")
        print(f"  Temperature: {args.think_temperature}")
        print(f"  Top-p: {args.think_top_p}")
        print(f"  REINFORCE baseline: {args.reinforce_baseline} (alpha={args.reinforce_baseline_alpha})")
        print(f"  Advantage clip: {args.reinforce_advantage_clip}")
        print(f"  REINFORCE lambda: {args.reinforce_lambda}")

        reasoning_log_every = args.reasoning_mode_log_every or effective_log_every
        effective_log_every = min(effective_log_every, reasoning_log_every)

        reinforce_baseline_value = model_vocab_entropy
        reinforce_ema_alpha = args.reinforce_baseline_alpha
    else:
        reasoning_log_every = effective_log_every
        reinforce_baseline_value = None
        reinforce_ema_alpha = 0.99  # default

    # ------------------------------------------------------------------
    # Timing
    # ------------------------------------------------------------------
    train_start = time.time()

    # ------------------------------------------------------------------
    # Training loop
    # ------------------------------------------------------------------
    training_loop(
        TrainingSession(
            model=model,
            optimizer=optimizer,
            scheduler=scheduler,
            dataset=dataset,
            config=config,
            args=args,
            device=device,
            run=run,
            stored=stored,
            trainable=trainable,
            total_steps=total_steps,
            effective_log_every=effective_log_every,
            reasoning_mode=reasoning_mode,
            reasoning_log_every=reasoning_log_every,
            reinforce_baseline_value=reinforce_baseline_value if reasoning_mode else None,
            reinforce_ema_alpha=reinforce_ema_alpha if reasoning_mode else None,
            amp_dtype=amp_dtype if use_amp else None,
            use_cp=use_cp,
            ckpt_slug=ckpt_slug,
            run_name=run_name,
            model_kwargs=model_kwargs,
            model_vocab_entropy=model_vocab_entropy,
            train_start=train_start,
        )
    )


def _train_pipeline(args: argparse.Namespace) -> None:
    """Run a YAML experiment config's pipeline stages sequentially.

    Each pipeline stage gets its own W&B run, its own dataset, and resumes
    from the previous stage's checkpoint.
    """
    import copy as copy_mod

    exp = _load_experiment_config(args.config)
    pipeline = exp.get("pipeline", [])
    if not pipeline:
        raise ValueError(f"YAML config '{args.config}' has no 'pipeline' section")

    config = Config()
    base_ckpt_dir = args.ckpt_dir if args.ckpt_dir else "checkpoints"
    ckpt_dir = Path(base_ckpt_dir)
    ckpt_dir.mkdir(parents=True, exist_ok=True)

    # Parse top-level 'datasets:' section → MixedDataset (Issue 0.6/0.14)
    datasets_yaml = exp.get("datasets")
    object.__setattr__(config.data, "datasets", _parse_datasets_section(datasets_yaml))
    if config.data.datasets:
        print(f"  Top-level 'datasets:' section: {len(config.data.datasets)} datasets → MixedDataset")

    # Track the latest checkpoint path for resume
    latest_ckpt = None
    overall_start = time.time()

    for stage_idx, stage in enumerate(pipeline):
        stage_name = stage.get("name", f"stage-{stage_idx}")
        dataset_key = stage.get("dataset", "")

        print("\n" + "=" * 80)
        print(f"  STAGE {stage_idx + 1}/{len(pipeline)}: {stage_name}")
        print(f"  Dataset: {dataset_key}")
        print("=" * 80)

        # Build a copy of args for this stage
        stage_args = copy_mod.copy(args)
        stage_config = Config()

        # Apply base YAML config (model/train/data sections)
        _apply_experiment_config(stage_args, stage_config, exp)

        # Apply stage-specific overrides
        if "total_tokens" in stage:
            object.__setattr__(stage_config.train, "total_tokens", stage["total_tokens"])
        if "lr" in stage:
            object.__setattr__(stage_config.optim, "lr", stage["lr"])
        if "warmup_steps" in stage:
            object.__setattr__(stage_config.optim, "warmup_steps", stage["warmup_steps"])
            object.__setattr__(stage_config.train, "_warmup_explicit", True)
        if "warmup_pct" in stage:
            pct = stage["warmup_pct"]
            # total_steps not known yet; defer to _train_stage
            object.__setattr__(stage_config.train, "_warmup_pct_stage", pct)
        if "weight_decay" in stage:
            object.__setattr__(stage_config.optim, "weight_decay", stage["weight_decay"])
        if "sequence_length" in stage:
            object.__setattr__(stage_config.data, "sequence_length", stage["sequence_length"])
        if "batch_size" in stage:
            object.__setattr__(stage_config.data, "batch_size", stage["batch_size"])
        if "rope_base" in stage:
            object.__setattr__(stage_config.model, "rope_base", stage["rope_base"])
        if "seed" in stage:
            object.__setattr__(stage_config.train, "seed", stage["seed"])
        # Accept both "num_epochs" (explicit) and "epoch" (shorthand) keys.
        for _key in ("num_epochs", "epoch"):
            if _key in stage:
                object.__setattr__(stage_config.data, "num_epochs", stage[_key])
                break

        # Stage-level AMX feature overrides (for grid smoketest)
        if args.model == "composition":
            if "adaptive_softmax" in stage:
                object.__setattr__(stage_config.model, "adaptive_softmax", stage["adaptive_softmax"])
                object.__setattr__(stage_args, "adaptive_softmax", stage["adaptive_softmax"])
            if "adaptive_softmax_sample_softmax" in stage:
                object.__setattr__(stage_config.model, "adaptive_softmax_sample_softmax", stage["adaptive_softmax_sample_softmax"])
                object.__setattr__(stage_args, "adaptive_softmax_sample_softmax", stage["adaptive_softmax_sample_softmax"])
            if "n_negatives" in stage:
                object.__setattr__(stage_config.model, "n_negatives", stage["n_negatives"])
                object.__setattr__(stage_args, "n_negatives", stage["n_negatives"])
            if "neg_power" in stage:
                object.__setattr__(stage_config.model, "neg_power", stage["neg_power"])
                object.__setattr__(stage_args, "neg_power", stage["neg_power"])
            if "neg_floor" in stage:
                object.__setattr__(stage_config.model, "neg_floor", stage["neg_floor"])
                object.__setattr__(stage_args, "neg_floor", stage["neg_floor"])
            if "route_stat" in stage:
                val = stage["route_stat"]
                if val is None:
                    object.__setattr__(stage_config.model, "route_stat", None)
                    object.__setattr__(stage_args, "route_stat", None)
                else:
                    object.__setattr__(stage_config.model, "route_stat", val)
                    object.__setattr__(stage_args, "route_stat", val)
            if "imitation_lambda" in stage:
                object.__setattr__(stage_config.model, "imitation_lambda", stage["imitation_lambda"])
                object.__setattr__(stage_args, "imitation_lambda", stage["imitation_lambda"])
            if "imitation_use_hidden_mse" in stage:
                object.__setattr__(stage_config.model, "imitation_use_hidden_mse", stage["imitation_use_hidden_mse"])
                object.__setattr__(stage_args, "imitation_use_hidden_mse", stage["imitation_use_hidden_mse"])

        # Check for stage-level 'datasets:' → MixedDataset (stage overrides)
        stage_datasets_yaml = stage.get("datasets")
        if stage_datasets_yaml:
            # Use MixedDataset for this stage
            stage_config.data.datasets = _parse_datasets_section(stage_datasets_yaml)
            print(f"  Stage-level 'datasets:': {len(stage_config.data.datasets)} datasets → MixedDataset")
        elif dataset_key:
            # Single dataset resolution from datasets.yaml via get_dataset_config
            resolved = get_dataset_config(dataset_key)
            if resolved is not None:
                source = resolved.get("source", "")
                if source == "local":
                    # Local data source: use data_file from the resolved config
                    data_file = resolved.get("data_file", "")
                    if not data_file:
                        raise ValueError(
                            f"Dataset key {dataset_key!r} has source 'local' but no 'data_file' field."
                        )
                    # Expand ~ in data_file path
                    data_file = os.path.expanduser(data_file)
                    if not os.path.isfile(data_file):
                        raise FileNotFoundError(
                            f"Local data file not found: {data_file}"
                        )
                    object.__setattr__(stage_config.data, "data_source", "local")
                    object.__setattr__(stage_config.data, "data_file", data_file)
                    object.__setattr__(stage_config.data, "dataset_name", dataset_key)
                    print(f"  Resolved: {dataset_key} -> local ({data_file})")
                else:
                    # HuggingFace dataset source
                    object.__setattr__(stage_config.data, "data_source", "huggingface")
                    object.__setattr__(stage_config.data, "dataset_name", resolved["source"])
                    if resolved.get("dataset_config"):
                        object.__setattr__(stage_config.data, "dataset_config", resolved["dataset_config"])
                    print(f"  Resolved: {dataset_key} -> {resolved['source']} (config={resolved.get('dataset_config', 'N/A')})")
            else:
                raise ValueError(
                    f"Unknown dataset key {dataset_key!r} in pipeline stage "
                    f"'{stage_name}'. Check spelling against tinylab/data/datasets.yaml."
                )

        # Set W&B run name for this stage
        utc_ts = datetime.now().strftime("%Y%m%d_%H%M")
        stage_args.wandb_run_name = f"{stage_name}_{utc_ts}"
        if args.wandb_project:
            stage_args.wandb_project = args.wandb_project

        # Set resume checkpoint for stages after the first
        if latest_ckpt is not None:
            stage_args.resume_from = str(latest_ckpt)

        # Execute this stage
        _train_stage(stage_args, stage_config)

        # Find the latest checkpoint for the next stage
        ckpt_files = sorted(ckpt_dir.glob("ckpt_composition__*.pt"), key=lambda p: p.stat().st_mtime)
        final_ckpt = ckpt_dir / f"final_composition__*.pt"
        final_ckpts = sorted(ckpt_dir.glob("final_composition__*.pt"), key=lambda p: p.stat().st_mtime)
        if final_ckpts:
            latest_ckpt = final_ckpts[-1]
        elif ckpt_files:
            latest_ckpt = ckpt_files[-1]
        else:
            # Fallback: look for any recent .pt in checkpoints
            all_ckpts = sorted(ckpt_dir.glob("*.pt"), key=lambda p: p.stat().st_mtime)
            if all_ckpts:
                latest_ckpt = all_ckpts[-1]

        print(f"\n  Stage {stage_name} complete. Checkpoint: {latest_ckpt}")

    total_elapsed = time.time() - overall_start
    print("\n" + "=" * 80)
    print(f"  PIPELINE COMPLETE — {len(pipeline)} stages in {total_elapsed:.0f}s")
    print(f"  Final checkpoint: {latest_ckpt}")
    print("=" * 80)


def _train_stage(args: argparse.Namespace, config: Config) -> None:
    """Execute a single training stage (one pipeline step).

    This is the core training logic extracted from train() so it can be
    called per-stage from _train_pipeline().
    """
    _wandb_login(offline=args.wandb_offline)

    model_kwargs = assemble_model_kwargs(args, config)

    # Tokenizer
    print("Phase 1: Tokenizer")
    if args.model not in trainable_names():
        raise ValueError(f"Model {args.model!r} is not in the catalog.")
    required = tokenizer_for(args.model)
    if args.tokenizer_type is None:
        args.tokenizer_type = required
    elif args.tokenizer_type != required:
        raise ValueError(f"Model {args.model!r} requires {required!r} tokenizer, got {args.tokenizer_type!r}.")
    # Persist tokenizer type to config so it survives into the checkpoint
    object.__setattr__(config.data, "tokenizer", args.tokenizer_type)

    torch.manual_seed(config.train.seed)
    random.seed(config.train.seed)

    # ------------------------------------------------------------------
    # Device (default: cpu, override with --device=mps on Apple Silicon)
    # ------------------------------------------------------------------
    device_name = getattr(args, "device", "cpu") or "cpu"
    if device_name == "mps" and not torch.backends.mps.is_available():
        print("WARNING: MPS not available, falling back to CPU")
        device_name = "cpu"
    device = torch.device(device_name)

    # Maximize CPU utilization for training (only if not already set)
    if torch.get_num_threads() < os.cpu_count():
        torch.set_num_threads(os.cpu_count())
        torch.set_num_interop_threads(os.cpu_count())

    # Model
    print("Phase 2: Model build")
    model = build_model(config, args.model, **model_kwargs)
    model = model.to(device)
    stored, trainable = count_params(model)
    print(f"Phase 2 done: {stored:,} stored params")

    # Compute negative sampling proposal distribution from data.
    # This is the Word2Vec count^0.75 distribution — down-weights frequent
    # tokens so negative sampling is more informative (Mikolov et al., 2013).
    # Moved here (after dataset creation in Phase 3) because the original
    # Phase 2 block referenced 'dataset' which did not exist until Phase 3.

    # Resume: load model state, optimizer state, and training state from checkpoint if available
    # Use strict=False to allow missing keys (e.g., adaptive_head when switching from CE to adaptive softmax)
    resume_step = 0
    resume_tokens_seen = 0
    resume_best_val_loss = float("inf")
    if args.resume_from is not None:
        ckpt_path = Path(args.resume_from)
        if ckpt_path.exists():
            ckpt = torch.load(ckpt_path, map_location="cpu", weights_only=False)
            if "model_state" in ckpt:
                missing, unexpected = model.load_state_dict(ckpt["model_state"], strict=False)
                if missing:
                    print(f"  WARNING: missing keys (expected if switching loss type): {missing[:5]}")
                if unexpected:
                    print(f"  WARNING: unexpected keys: {unexpected[:5]}")
                print(f"  Model state resumed from {ckpt_path}")
            else:
                print(f"  WARNING: checkpoint {ckpt_path} has no model_state")
            if "optimizer_state" in ckpt:
                print(f"  Checkpoint contains optimizer_state (loaded below)")
            else:
                print(f"  WARNING: checkpoint {ckpt_path} has no optimizer_state")
            # Extract training state for logging and scheduler alignment
            resume_step = ckpt.get("step", 0)
            resume_tokens_seen = ckpt.get("tokens_seen", 0)
            resume_best_val_loss = ckpt.get("best_val_loss", float("inf"))
            print(f"  Checkpoint training state: step={resume_step}, tokens_seen={resume_tokens_seen:,}, best_val_loss={resume_best_val_loss:.4f}")
        else:
            print(f"  WARNING: resume checkpoint not found: {ckpt_path}")

    # Dataset
    print("Phase 3: Dataset")
    # Multi-dataset mode: use MixedDataset when config.data.datasets is populated
    if config.data.datasets:
        entries = config.data.datasets
        print(f"  MixedDataset: {len(entries)} datasets")
        for entry in entries:
            print(f"    - {entry.key} (tokens={entry.tokens}, mix={entry.mix})")
        dataset = MixedDataset(
            entries=entries,
            seed=config.train.seed,
            seq_length=config.data.sequence_length,
            tokenizer_type=args.tokenizer_type,
            vocab_size=config.model.vocab_size,
        )
        print(f"  Data source:  MixedDataset ({len(entries)} datasets)")
    elif config.data.data_source == "local" and config.data.data_file:
        dataset = TokenizedDataset(
            seq_length=config.data.sequence_length,
            vocab_size=config.model.vocab_size,
            tokenizer_type=args.tokenizer_type,
            dataset_name=config.data.dataset_name,
            dataset_config=config.data.dataset_config,
            data_source=config.data.data_source,
            data_file=config.data.data_file,
        )
    elif is_nemotron_pretrain(config.data.dataset_name):
        dataset = NemotronPretrainDataset(
            tokenizer_type=args.tokenizer_type,
            seq_length=config.data.sequence_length,
            cache_dir=None,
            seed=config.train.seed,
            vocab_size=config.model.vocab_size,
            dataset_config=config.data.dataset_config,
        )
        print(f"  Data source:  Nemotron Pretrain (config={config.data.dataset_config})")
    elif is_nemotron_sft(config.data.dataset_name):
        dataset = NemotronSFTDataset(
            tokenizer_type=args.tokenizer_type,
            seq_length=config.data.sequence_length,
            cache_dir=None,
            seed=config.train.seed,
            vocab_size=config.model.vocab_size,
        )
    else:
        dataset = TokenizedDataset(
            seq_length=config.data.sequence_length,
            vocab_size=config.model.vocab_size,
            tokenizer_type=args.tokenizer_type,
            dataset_name=config.data.dataset_name,
            dataset_config=config.data.dataset_config,
            data_source=config.data.data_source,
            data_file=config.data.data_file,
        )

    # Compute negative sampling proposal distribution from data.
    # This is the Word2Vec count^0.75 distribution — down-weights frequent
    # tokens so negative sampling is more informative (Mikolov et al., 2013).
    # Placed after dataset creation because the original Phase 2 block
    # referenced 'dataset' which did not exist until Phase 3.
    if hasattr(model, "adaptive_softmax") and model.adaptive_softmax:
        sample_softmax = getattr(args, "adaptive_softmax_sample_softmax", False)
        if sample_softmax:
            print("Phase 3.5: Computing neg_prob from data...")
            model_vocab_size = model.emb.shape[0]
            neg_power = getattr(args, "neg_power", None) or getattr(config.model, "neg_power", 0.75)
            neg_floor = getattr(args, "neg_floor", None) or getattr(config.model, "neg_floor", 0)
            neg_smoothing = 1.0
            neg_prob = dataset.create_neg_prob(
                vocab_size=model_vocab_size,
                sample_steps=10000,
                power=neg_power,
                smoothing=neg_smoothing,
                floor=neg_floor,
            )
            model.set_neg_prob(neg_prob)
            nonzero = int((neg_prob > 0).sum())
            print(f"  neg_prob: {nonzero:,}/{model_vocab_size:,} nonzero (power={neg_power}, floor={neg_floor})")

    # Compute steps
    num_epochs = getattr(args, "num_epochs", None)
    if num_epochs is None:
        num_epochs = config.data.num_epochs
    if num_epochs is not None and num_epochs > 0:
        num_tokens = dataset.num_rows
        if num_tokens > 0:
            total_tokens = int(num_epochs * num_tokens)
            object.__setattr__(config.train, "total_tokens", total_tokens)
            print(f"  num_epochs={num_epochs} -> total_tokens={total_tokens:,} (dataset_tokens={num_tokens:,})")
        else:
            raise ValueError(
                f"num_epochs={num_epochs} is set but dataset.num_rows=0. "
                "Cannot compute total_tokens from epochs. "
                "Set total_tokens explicitly in the config or CLI."
            )
    actual_tokens_per_step = config.data.batch_size * config.data.sequence_length
    total_steps = config.train.total_tokens // actual_tokens_per_step
    effective_log_every = min(config.train.log_every, max(1, total_steps // 4))

    # Convert warmup_pct → warmup_steps if percentage-based warmup is set
    # Only apply if warmup_steps was not already set by a stage-level override
    warmup_explicit = getattr(config.train, "_warmup_explicit", False)
    if not warmup_explicit:
        pct = getattr(config.train, "_warmup_pct_stage", None) or getattr(config.train, "warmup_pct", None)
        if pct is not None:
            object.__setattr__(config.optim, "warmup_steps", int(pct * total_steps))
            print(f"  Warmup: {pct*100:.0f}% of {total_steps:,} steps = {config.optim.warmup_steps:,} steps")

    # Print header
    print("\n" + "=" * 80)
    run_label = args.wandb_run_name or args.model
    print(f"  EXPERIMENT: {run_label}")
    print(f"  Model:      {args.model}  (stored={stored:,} | trainable={trainable:,})")
    print(f"  Data:       {config.data.data_source}")
    print(f"  Dataset:    {config.data.dataset_name} (config={config.data.dataset_config})")
    print(f"  Tokenizer:  {args.tokenizer_type} (vocab={dataset.tokenizer.vocab_size:,})")
    print(f"  Seq len:    {config.data.sequence_length:,}")
    print(f"  Tokens/step: {actual_tokens_per_step:,}")
    print(f"  Total steps: {total_steps:,}  (total tokens: {config.train.total_tokens:,})")
    print(f"  Log every:   {effective_log_every} steps")
    print(f"  Seed:        {config.train.seed}")
    # Sync args.dtype from config when not set on CLI — ensures headers,
    # W&B config, and amp logic all see the same value.
    if args.dtype is None:
        args.dtype = getattr(config.train, "dtype", None) or "fp32"
    use_amp = args.dtype is not None and args.dtype != "fp32"
    use_cp = args.use_checkpointing
    amp_dtype = torch.bfloat16 if args.dtype == "bf16" else torch.float16
    if use_amp:
        model = model.to(amp_dtype)
        print(f"  Mixed precision: {args.dtype}")
    if use_cp:
        print("  Gradient checkpointing: ON")
    print("=" * 80)

    # Make all parameters trainable
    for p in model.parameters():
        p.requires_grad = True

    # ------------------------------------------------------------------
    # Optimizer (factory — supports adamw, lion, sophia, muon)
    # ------------------------------------------------------------------
    from tinylab.train.optimizers import (
        AdamW,
        Lion,
        SophiaG,
        Muon,
        MuonWithAuxAdam,
        get_optimizer,
    )

    optimizer_name = config.optim.name.lower()

    if optimizer_name == "muon":
        # Muon handles 2D params; AdamW handles 1D params (embeddings, biases)
        # Muon: 2D-only (SSD mimo_B_expand is 3D, goes to AdamW)
        muon_params = [p for p in model.parameters() if p.ndim == 2]
        other_params = [p for p in model.parameters() if p.ndim != 2]
        # AdamW: eps must be dtype-aware for fp16 training.
        adamw_eps = 1e-3 if use_amp and amp_dtype == torch.float16 else 1e-8
        ns_coefficients = tuple(float(x) for x in config.optim.muon_ns_coefficients.split(","))
        optimizer = MuonWithAuxAdam([
            dict(
                params=muon_params,
                lr=config.optim.lr,
                weight_decay=config.optim.weight_decay,
                momentum=config.optim.muon_momentum,
                ns_steps=config.optim.muon_ns_steps,
                ns_coefficients=ns_coefficients,
                adjust_lr_fn=config.optim.muon_adjust_lr_fn,
            ),
            dict(
                params=other_params,
                lr=config.optim.lr * 0.1,  # 10x smaller for 1D params
                weight_decay=config.optim.weight_decay,
                betas=(config.optim.beta1, config.optim.beta2),
                eps=adamw_eps,
            ),
        ])
    elif optimizer_name == "sophia":
        optimizer = SophiaG(
            model.parameters(),
            lr=config.optim.lr,
            betas=(config.optim.beta1, config.optim.beta2),
            weight_decay=config.optim.weight_decay,
            rho=config.optim.sophia_rho,
            update_interval=config.optim.sophia_update_interval,
        )
        optimizer.set_batch_tokens(config.optim.sophia_batch_tokens)
    elif optimizer_name == "lion":
        optimizer = Lion(
            model.parameters(),
            lr=config.optim.lr,
            betas=(config.optim.beta1, config.optim.beta2),
            weight_decay=config.optim.weight_decay,
        )
    elif optimizer_name == "ademamix":
        from tinylab.train.optimizers import AdEMAMix
        optimizer = AdEMAMix(
            model.parameters(),
            lr=config.optim.lr,
            betas=(config.optim.beta1, config.optim.beta2, 0.9999),
            weight_decay=config.optim.weight_decay,
            alpha=config.optim.ademamix_alpha,
            beta3_warmup=config.optim.ademamix_beta3_warmup,
            alpha_warmup=config.optim.ademamix_alpha_warmup,
        )
    elif optimizer_name == "ademp":
        from tinylab.train.optimizers import AdamP
        optimizer = AdamP(
            model.parameters(),
            lr=config.optim.lr,
            betas=(config.optim.beta1, config.optim.beta2),
            weight_decay=config.optim.weight_decay,
            delta=config.optim.ademp_delta,
            wd_ratio=config.optim.ademp_wd_ratio,
        )
    else:
        # Default: AdamW (including torch.optim.AdamW compatibility)
        # AdamW: eps must be dtype-aware for fp16 training.
        # eps=1e-8 underflows to 0.0 in fp16, causing division by zero.
        # fp16-safe minimum: 1e-3 (fp16 denormal floor).
        adamw_eps = 1e-3 if use_amp and amp_dtype == torch.float16 else 1e-8
        optimizer = AdamW(
            model.parameters(),
            lr=config.optim.lr,
            betas=(config.optim.beta1, config.optim.beta2),
            weight_decay=config.optim.weight_decay,
            eps=adamw_eps,
        )

    # Resume: load optimizer state if available
    # Wrap in try/except because switching from CE to adaptive softmax
    # adds adaptive_head parameters that don't exist in the checkpoint's
    # optimizer state, causing a parameter group size mismatch.
    if args.resume_from is not None:
        ckpt_path = Path(args.resume_from)
        if ckpt_path.exists():
            ckpt = torch.load(ckpt_path, map_location="cpu", weights_only=False)
            if "optimizer_state" in ckpt:
                try:
                    optimizer.load_state_dict(ckpt["optimizer_state"])
                    print(f"  Optimizer state resumed from {ckpt_path}")
                except (ValueError, RuntimeError) as exc:
                    print(f"  WARNING: optimizer state mismatch ({exc}), starting fresh optimizer")
                    print(f"    (expected when switching loss type or architecture)")
            else:
                print(f"  WARNING: optimizer_state not in checkpoint, starting fresh")

    # LR scheduler
    if config.train.total_tokens <= 0:
        raise ValueError(f"Total tokens must be positive, got {config.train.total_tokens}")
    if total_steps <= 0:
        raise ValueError(f"Total steps must be positive, got {total_steps} (total_tokens={config.train.total_tokens}, seq_len={config.data.sequence_length})")
    scheduler = CosineWarmupScheduler(
        warmup_steps=config.optim.warmup_steps,
        total_steps=total_steps,
        base_lr=config.optim.lr,
    )

    # W&B
    utc_ts = datetime.now().strftime("%Y%m%d_%H%M")
    slug_dict = {
        "model": args.model,
        "d_model": config.model.d_model,
        "n_layers": config.model.n_layers,
        "seq_len": config.data.sequence_length,
        "lr": args.lr,
        "total_tokens": config.train.total_tokens,
        "window": config.model.window if hasattr(config.model, "window") else None,
        "dff": config.model.dff if hasattr(config.model, "dff") else None,
    }
    slug = build_run_slug(slug_dict) + f"_{utc_ts}"

    tok_tag_abbrev = {"amx_bpe": "bpe", "unicode": "uni"}.get(args.tokenizer_type, args.tokenizer_type)
    lr_tag = f"lr{args.lr:g}" if args.lr else f"lr{config.optim.lr:g}"
    lr_tag = lr_tag.replace(".", "p")
    ckpt_slug = f"{args.model}__d{config.model.d_model}__{config.model.n_layers}l{config.model.d_model}__{lr_tag}__{tok_tag_abbrev}__{config.data.sequence_length}__{utc_ts}"

    if args.wandb_project is None:
        args.wandb_project = config.train.wandb_project

    run = None
    if os.environ.get("WANDB_MODE") == "disabled":
        run = wandb.init(mode="disabled", project=args.wandb_project, name=args.wandb_run_name or slug)
    else:
        for _attempt in range(3):
            try:
                run = wandb.init(
                    project=args.wandb_project,
                    name=args.wandb_run_name or slug,
                    config={
                        "model_type": args.model,
                        "stored_params": stored,
                        "d_model": config.model.d_model,
                        "n_layers": config.model.n_layers,
                        "window": config.model.window,
                        "learning_rate": config.optim.lr,
                        "total_tokens": config.train.total_tokens,
                        "seed": config.train.seed,
                        "dtype": config.train.dtype,
                        "tokenizer_type": args.tokenizer_type,
                    },
                    dir=args.wandb_dir,
                    settings=wandb.Settings(),
                )
                break
            except Exception as exc:
                print(f"W&B init attempt {_attempt + 1}/3 failed: {exc}, retrying...")
                time.sleep(5)
        if run is None:
            run = wandb.init(mode="offline", project=args.wandb_project, name=args.wandb_run_name or slug)

    # Vocab
    model_vocab_size = model.emb.shape[0]
    model_vocab_entropy = math.log(model_vocab_size)
    print(f"Model vocab (actual): {model_vocab_size:,}")
    print(f"Loss normalization: enabled (raw / {model_vocab_entropy:.4f})")

    # torch.compile
    # torch.compile on MPS is broken in PyTorch 2.15: Inductor's Metal
    # backend fails to compile shaders for the backward pass.
    # The Metal kernels are already highly optimized, so there is no
    # performance benefit to compiling on MPS. Disable compile on mps.
    compile_enabled = args.compile and device_name != "mps"
    if args.compile and device_name == "mps":
        print("torch.compile: OFF (disabled on MPS — Metal kernels already optimized)")
    elif compile_enabled:
        compile_mode = getattr(args, "compile_mode", "reduce-overhead")
        print(f"torch.compile: ON (mode={compile_mode})")
        model.enable_compile(mode=compile_mode)
        # Use the actual sequence length for this stage, not fixed 256
        warmup_seq = int(config.data.sequence_length)
        # Warmup with batch_size=1 first (shape (1, seq_len))
        warmup_input = torch.randint(0, model_vocab_size, (1, warmup_seq), device=device)
        warmup_target = torch.randint(0, model_vocab_size, (1, warmup_seq), device=device)
        with torch.autocast(device_type=device_name, dtype=amp_dtype) if use_amp else contextlib.nullcontext():
            loss = model.compiled_loss(warmup_input, warmup_target, None, use_checkpointing=use_cp)
            loss.backward()
        print(f"torch.compile warmup: done (seq_len={warmup_seq}, batch=1)")
        # Second warmup with actual batch_size to avoid re-trace on first training batch
        warmup_batch = int(config.data.batch_size)
        vocab_sz = int(model_vocab_size)
        warmup_input_bs = torch.randint(0, vocab_sz, (warmup_batch, warmup_seq), device=device)
        warmup_target_bs = torch.randint(0, vocab_sz, (warmup_batch, warmup_seq), device=device)
        with torch.autocast(device_type=device_name, dtype=amp_dtype) if use_amp else contextlib.nullcontext():
            loss_bs = model.compiled_loss(warmup_input_bs, warmup_target_bs, None, use_checkpointing=use_cp)
            loss_bs.backward()
        print(f"torch.compile warmup: done (seq_len={warmup_seq}, batch={warmup_batch})")
    else:
        print("torch.compile: OFF")

    # Reasoning mode (skip for pipeline stages)
    reasoning_mode = False

    train_start = time.time()

    training_loop(
        TrainingSession(
            model=model,
            optimizer=optimizer,
            scheduler=scheduler,
            dataset=dataset,
            config=config,
            args=args,
            device=device,
            run=run,
            stored=stored,
            trainable=trainable,
            total_steps=total_steps,
            effective_log_every=effective_log_every,
            reasoning_mode=reasoning_mode,
            reasoning_log_every=effective_log_every,
            reinforce_baseline_value=None,
            reinforce_ema_alpha=0.99,
            amp_dtype=amp_dtype if use_amp else None,
            use_cp=use_cp,
            ckpt_slug=ckpt_slug,
            run_name=slug,
            model_kwargs=model_kwargs,
            model_vocab_entropy=model_vocab_entropy,
            train_start=train_start,
            resume_step=resume_step,
            resume_tokens_seen=resume_tokens_seen,
        )
    )


def _wandb_login(offline: bool = False) -> None:
    """Authenticate with W&B using the key from .env."""
    if offline:
        print("W&B: offline mode (no network)")
        return
    key = os.environ.get("WANDB_API_KEY", "")
    if key:
        try:
            wandb.login(key=key, anonymous="allow")
        except Exception:
            print("W&B: login API changed or unavailable, continuing without explicit login")
            import traceback
            traceback.print_exc()
    else:
        print("WARNING: WANDB_API_KEY not found -- logging disabled")
