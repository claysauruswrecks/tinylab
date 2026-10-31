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
from typing import Any

import torch
import wandb

from .config import Config
from ..catalog import tokenizer_for, trainable_names
from ..data.dataset import TokenizedDataset
from .config import assemble_model_kwargs, apply_cli_overrides
from .models import build_model, count_params
from .scheduler import CosineWarmupScheduler
from .loop import training_loop
from .session import TrainingSession


def train(args: argparse.Namespace, dataset: Any = None) -> None:
    """Train the model.

    Args:
        args: Parsed CLI arguments.
        dataset: Optional custom dataset. When provided, replaces the
            auto-created TokenizedDataset. Useful for wrapped datasets
            like NemotronPretrainDataset that iterate multiple configs.
    """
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
    if args.model not in trainable_names():
        raise ValueError(f"Model {args.model!r} is not in the catalog. Add it to m2r/catalog.py before training.")
    required = tokenizer_for(args.model)
    if args.tokenizer_type is None:
        args.tokenizer_type = required
        print(f"Tokenizer: auto-selected {required!r} for model {args.model!r}")
    elif args.tokenizer_type != required:
        # Allow unicode tokenizer for fastsimcot (for banned tokens experiments)
        if args.model == "fastsimcot" and args.tokenizer_type == "unicode":
            print(f"Tokenizer: using {args.tokenizer_type!r} for model {args.model!r} (override)")
        elif args.model == "fastsimcot" and args.tokenizer_type == "amx_bpe":
            pass  # matches required
        elif args.model == "v1" and args.tokenizer_type == "amx_bpe":
            print(f"Tokenizer: using {args.tokenizer_type!r} for model {args.model!r} (override)")
        elif args.model == "hybrid" and args.tokenizer_type == "amx_bpe":
            print(f"Tokenizer: using {args.tokenizer_type!r} for model {args.model!r} (override)")
        else:
            raise ValueError(
                f"Model {args.model!r} requires {required!r} tokenizer, got {args.tokenizer_type!r}. See m2r/catalog.py."
            )

    torch.manual_seed(config.train.seed)
    random.seed(config.train.seed)

    device = torch.device("cpu")

    # ------------------------------------------------------------------
    # Debug dump: print first record and exit (before model/build)
    # ------------------------------------------------------------------
    if getattr(args, "debug_dump", False):
        if dataset is None:
            dataset = TokenizedDataset(
                seq_length=config.data.sequence_length,
                vocab_size=config.model.vocab_size,
                tokenizer_type=args.tokenizer_type,
                dataset_name=config.data.dataset_name,
                dataset_config=config.data.dataset_config,
                data_source=config.data.data_source,
                data_file=config.data.data_file,
            )
        _debug_dump_first_record(dataset, args.tokenizer_type)
        return

    # ------------------------------------------------------------------
    # Model
    # ------------------------------------------------------------------
    model = build_model(config, args.model, **model_kwargs)
    model = model.to(device)
    stored, trainable = count_params(model)

    # ------------------------------------------------------------------
    # Resume from checkpoint (model weights only — optimizer comes later)
    # ------------------------------------------------------------------
    start_step = 0
    ckpt_path = getattr(args, "resume_from", None)
    if ckpt_path:
        print(f"\nLoading checkpoint from: {ckpt_path}")
        ckpt = torch.load(ckpt_path, map_location="cpu")
        model.load_state_dict(ckpt["model_state"], strict=False)
        print(f"  Model weights loaded.")
        if "step" in ckpt:
            start_step = ckpt["step"]
            print(f"  Checkpoint step: {start_step}.")
        else:
            print(f"  No step info in checkpoint — starting from step 0.")

    # ------------------------------------------------------------------
    # Dataset — auto-select NemotronPretrainDataset for Nemotron HF datasets
    # ------------------------------------------------------------------
    from ..data.nemotron_datasets import (
        NemotronPretrainDataset,
        NemotronSFTDataset,
    )

    _NEMOTRON_PRETRAIN_NAME = "nvidia/Nemotron-Pretraining-Specialized-v1.1"
    _NEMOTRON_SFT_MATH_NAME = "nvidia/Nemotron-SFT-Math-v4"
    _NEMOTRON_OC_NAME = "nvidia/OpenCodeReasoning"

    if dataset is None:
        if args.data_source == "huggingface" and args.dataset_name == _NEMOTRON_PRETRAIN_NAME:
            print(f"Dataset: NemotronPretrainDataset (tokenizer={args.tokenizer_type})")
            dataset = NemotronPretrainDataset(
                tokenizer_type=args.tokenizer_type,
                seq_length=config.data.sequence_length,
                seed=config.train.seed,
                vocab_size=config.model.vocab_size,
            )
        elif args.data_source == "huggingface" and args.dataset_name in (_NEMOTRON_SFT_MATH_NAME, _NEMOTRON_OC_NAME):
            print(f"Dataset: NemotronSFTDataset (tokenizer={args.tokenizer_type})")
            dataset = NemotronSFTDataset(
                tokenizer_type=args.tokenizer_type,
                seq_length=config.data.sequence_length,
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

    # ------------------------------------------------------------------
    # Experiment header
    # ------------------------------------------------------------------
    print("\n" + "=" * 80)

    # If num_epochs is set, compute total_tokens from dataset size.
    # Otherwise use config.train.total_tokens as-is.
    num_epochs = getattr(args, "num_epochs", None)
    if num_epochs is not None and num_epochs > 0:
        num_samples = dataset.num_samples
        seq_len = config.data.sequence_length
        est_dataset_tokens = num_samples * seq_len
        total_tokens = num_epochs * est_dataset_tokens
        object.__setattr__(config.train, "total_tokens", total_tokens)
        print(f"  num_epochs={num_epochs} → total_tokens={total_tokens:,}")
    total_steps = config.train.total_tokens // config.train.tokens_per_step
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
    print(f"  Tokens/step: {config.train.tokens_per_step:,}")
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
    # Resume optimizer + scheduler state
    # ------------------------------------------------------------------
    if ckpt_path and "optimizer_state" in ckpt:
        optimizer.load_state_dict(ckpt["optimizer_state"])
        print(f"  Optimizer state loaded from checkpoint.")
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
    size_tag = f"{config.model.n_layers}l{config.model.d_model}"
    tok_tag = args.tokenizer_type
    seq_tag = str(config.data.sequence_length)
    lr_tag = f"lr{args.lr:g}".replace(".", "p")
    d_model_tag = f"d{config.model.d_model}"
    base_run_name = f"train__{args.model}__{d_model_tag}__{size_tag}__{lr_tag}__{tok_tag}__{seq_tag}__{utc_ts}"
    run_name = base_run_name if exp_idx is None else f"{base_run_name}-{exp_idx:04d}"

    tok_tag_abbrev = {"amx_bpe": "bpe", "unicode": "uni"}.get(tok_tag, tok_tag)
    lr_tag = f"lr{args.lr:g}".replace(".", "p")
    d_model_tag = f"d{config.model.d_model}"
    ckpt_slug = f"{args.model}__{d_model_tag}__{size_tag}__{lr_tag}__{tok_tag_abbrev}__{seq_tag}__{utc_ts}"
    if exp_idx is not None:
        ckpt_slug += f"-{exp_idx:04d}"

    _effective_depth = config.model.n_layers
    _loop_r = getattr(args, "loop_r", None) or model_kwargs.get("loop_r")
    if args.model == "v0-looped-sandwich" and _loop_r:
        _effective_depth = _loop_r * config.model.n_layers

    if args.wandb_project is None:
        args.wandb_project = config.train.wandb_project

    run = None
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
    print(f"Model vocab (actual): {model_vocab_size:,}")
    print(f"Vocab entropy baseline: {model_vocab_entropy:.4f} nats (log({model_vocab_size}))")
    print(f"Loss normalization: enabled (raw / {model_vocab_entropy:.4f})")

    # ------------------------------------------------------------------
    # torch.compile
    # ------------------------------------------------------------------
    if args.compile:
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
    try:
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
                label_smoothing=getattr(args, "label_smoothing", None),
                ckpt_slug=ckpt_slug,
                run_name=run_name,
                model_kwargs=model_kwargs,
                model_vocab_entropy=model_vocab_entropy,
                train_start=train_start,
            )
        )
    except RuntimeError as exc:
        if "EARLY_STOP_LOW_SCORE" in str(exc):
            print("\n" + "=" * 80)
            print("  TRAINING ABORTED: 5-axis composite score hasn't improved")
            print("  This indicates the model has stopped learning.")
            print("  Check val_loss and ICL accuracy trends for details.")
            print("=" * 80)
        elif "EARLY_STOP_LOW_THROUGHPUT" in str(exc):
            print("\n" + "=" * 80)
            print("  TRAINING ABORTED: training throughput below threshold")
            print("  This indicates model collapse or a serious issue.")
            print("=" * 80)
        else:
            raise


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
        print("WARNING: WANDB_API_KEY not found — logging disabled")


# ------------------------------------------------------------------
# Debug dump helpers
# ------------------------------------------------------------------

def _debug_dump_first_record(dataset, tokenizer_type: str) -> None:
    """Print the first raw text record and its tokenized form, then exit.

    This runs before any model creation or training setup.  It shows
    exactly what text the model sees and how the tokenizer converts it
    to token IDs.

    Works with both TokenizedDataset and wrapped datasets
    (e.g. NemotronPretrainDataset).
    """
    print("=" * 80)
    print("  DEBUG DUMP — first training record")
    print("=" * 80)

    # For wrapped datasets, get the first underlying dataset
    if hasattr(dataset, "_datasets") and len(dataset._datasets) > 0:
        base_ds = dataset._datasets[0]
    else:
        base_ds = dataset

    # Get raw text from the underlying dataset's stream
    stream = base_ds.dataset[base_ds._split_key]
    first_item = next(iter(stream))

    # Extract raw text (handle structured LC rows)
    if isinstance(first_item, dict) and "problem" in first_item and "solution" in first_item:
        raw_text = base_ds._format_lc_row(
            first_item["problem"],
            first_item.get("answer", ""),
            first_item.get("solution", ""),
        )
    elif isinstance(first_item, dict) and "text" in first_item:
        raw_text = first_item["text"]
    elif isinstance(first_item, dict):
        messages = first_item.get("messages", [])
        if messages:
            user_msg = next((m for m in messages if m.get("role") == "user"), None)
            if user_msg and "content" in user_msg:
                raw_text = user_msg["content"]
            else:
                raw_text = str(first_item)
        else:
            raw_text = str(first_item)
    else:
        raw_text = str(first_item)

    print(f"\n  [RAW TEXT]\n  {raw_text[:500]}")

    # Tokenize using the underlying dataset's tokenizer
    encoded = base_ds.tokenizer([raw_text], truncation=False, padding=False, return_tensors=None)
    token_ids = encoded["input_ids"][0]

    print(f"\n  Tokenizer type: {tokenizer_type}")
    print(f"  Tokenizer vocab size: {base_ds.tokenizer.vocab_size:,}")
    print(f"  Sequence length: {len(token_ids)} tokens")

    # Render tokenized text
    print(f"\n  [TOKENIZED TEXT]")
    if tokenizer_type == "unicode":
        from .snapshot import ids_to_text_unicode
        print(f"  {ids_to_text_unicode(torch.tensor(token_ids, dtype=torch.long))}")
    elif tokenizer_type == "amx_bpe":
        from .snapshot import ids_to_text_amx
        from pathlib import Path
        try:
            from tokenizers import Tokenizer
            amx_path = Path(__file__).parents[1] / "data" / "tokenizer" / "amx-v1-16k-bpe.json"
            amx_tok = Tokenizer.from_file(str(amx_path))
            print(f"  {ids_to_text_amx(torch.tensor(token_ids, dtype=torch.long), amx_tok)}")
        except Exception:
            print(f"  [AMX tokenizer unavailable — showing token IDs]")
            print(f"  First 50 IDs: {token_ids[:50]}")
            print(f"  Last 50 IDs:  {token_ids[-50:]}")
    else:
        from transformers import AutoTokenizer
        hf_tok = AutoTokenizer.from_pretrained("nvidia/NVIDIA-Nemotron-Nano-9B-v2")
        print(f"  {hf_tok.decode(token_ids)}")

    # Token ID summary
    print(f"\n  [TOKEN ID SUMMARY]")
    unique_ids = torch.unique(torch.tensor(token_ids, dtype=torch.long))
    print(f"  Unique token IDs: {len(unique_ids)} (of {len(token_ids)} total)")
    print(f"  First 50 IDs: {token_ids[:50]}")
    if len(token_ids) > 50:
        print(f"  Last 50 IDs:  {token_ids[-50:]}")

    # Show raw source data if available
    if base_ds.data_source == "local":
        try:
            if base_ds.data_file.endswith(".parquet"):
                import pandas as pd
                df = pd.read_parquet(base_ds.data_file).head(1)
                print(f"\n  [RAW SOURCE RECORD — first row of parquet file]")
                for k, v in df.iloc[0].items():
                    print(f"    {k}: {str(v)[:200]}")
            elif base_ds.data_file.endswith(".jsonl"):
                import json
                with open(base_ds.data_file, "r") as f:
                    raw = json.loads(f.readline())
                print(f"\n  [RAW SOURCE RECORD — first line of data file]")
                if isinstance(raw, dict):
                    for k, v in raw.items():
                        print(f"    {k}: {str(v)[:200]}")
                else:
                    print(f"    {str(raw)[:500]}")
            else:
                print(f"\n  [RAW SOURCE — unknown format: {base_ds.data_file}]")
        except Exception as e:
            print(f"\n  [RAW SOURCE — could not read: {e}]")

    print(f"\n  [END OF DUMP — exiting without training]")
    print("=" * 80)
    import sys
    sys.exit(0)
