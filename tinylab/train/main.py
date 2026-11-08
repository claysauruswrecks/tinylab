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

import torch
import wandb

from .config import Config
from ..catalog import tokenizer_for, trainable_names
from ..data.dataset import TokenizedDataset
from ..data.nemotron_datasets import (
    NemotronPretrainDataset,
    NemotronSFTDataset,
    is_nemotron_pretrain,
    is_nemotron_sft,
)
from .config import assemble_model_kwargs, apply_cli_overrides
from .models import build_model, count_params
from .scheduler import CosineWarmupScheduler
from .loop import training_loop
from .session import TrainingSession
from ..bench.runners.launch import build_run_slug


def train(args: argparse.Namespace) -> None:
    _wandb_login(offline=args.wandb_offline)

    # ------------------------------------------------------------------
    # Reproducibility
    # ------------------------------------------------------------------
    config = Config()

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

    torch.manual_seed(config.train.seed)
    random.seed(config.train.seed)

    device = torch.device("cpu")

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
        )
        print(f"  Data source:  Nemotron Pretrain (auto-detected from {config.data.dataset_name})")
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
    num_epochs = getattr(args, "num_epochs", None)
    if num_epochs is None:
        num_epochs = config.data.num_epochs
    if num_epochs is not None and num_epochs > 0:
        num_samples = dataset.num_samples
        seq_len = config.data.sequence_length
        est_dataset_tokens = num_samples * seq_len
        total_tokens = num_epochs * est_dataset_tokens
        object.__setattr__(config.train, "total_tokens", total_tokens)
        print(f"  num_epochs={num_epochs} -> total_tokens={total_tokens:,}")
    # Compute actual tokens per step (batch_size is always 1).
    actual_tokens_per_step = config.data.sequence_length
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
    print(f"  Tokens/step: {actual_tokens_per_step:,} (batch_size=1 x seq_len)")
    print(f"  Total steps: {total_steps:,}  (total tokens: {config.train.total_tokens:,})")
    print(
        f"  Log every:   {effective_log_every} steps | Eval every: {config.train.val_every} steps | Snapshot every: {effective_log_every * 2} steps"
    )
    print(f"  Seed:        {config.train.seed}")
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
    # Optimizer
    # ------------------------------------------------------------------
    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=config.optim.lr,
        weight_decay=config.optim.weight_decay,
        betas=(config.optim.beta1, config.optim.beta2),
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
    if args.compile:
        # On CPU, torch.compile(compiled_loss) is SLOWER than compiled_loss alone
        # and adds massive compilation overhead (15+ min for 131k context).
        # The compiled_loss method already chunks the vocab projection at 512 tokens,
        # giving 7.7x speedup over naive tied_logits+CE.
        # On GPU, torch.compile adds benefit; on CPU, skip it.
        is_cpu = str(device) == "cpu"
        if is_cpu:
            print("torch.compile: ON (using compiled_loss directly -- torch.compile skipped on CPU)")
        else:
            print("torch.compile: ON (mode=reduce-overhead)")
            model.enable_compile(mode="reduce-overhead")
            warmup_input = torch.randint(
                0,
                model_vocab_size,
                (1, 256),
                device=device,
            )
            warmup_target = torch.randint(
                0,
                model_vocab_size,
                (1, 256),
                device=device,
            )
            with torch.autocast(device_type="cpu", dtype=amp_dtype) if use_amp else contextlib.nullcontext():
                loss = model.compiled_loss(warmup_input, warmup_target, None, use_checkpointing=use_cp)
                loss.backward()
            print("torch.compile warmup: done")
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
