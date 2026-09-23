"""CPU training loop for M2R with W&B tracking.

Reads WANDB_API_KEY from .env at the repo root so it works inside the
sandboxed execution environment where host env vars are not inherited.

Usage::

    # Train v0 model
    python -m m2r.train --model v0 --wandb-project m2r-v0

    # Train v1 model
    python -m m2r.train --model v1 --wandb-project m2r-v1

    # Override defaults
    python -m m2r.train --lr 1e-3 --warmup 500 --total-tokens 1000000000

"""
from __future__ import annotations

import argparse
import math
import os
import random
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

import torch
import torch.nn.functional as F
import yaml

# ---------------------------------------------------------------------------
# Environment / .env loading
# ---------------------------------------------------------------------------

_ENV_PATH = Path(__file__).parents[2] / ".env"  # repo root .env


def _load_env(path: Path) -> dict[str, str]:
    """Parse a simple KEY=VALUE .env file (no quoting, no comments in values)."""
    env: dict[str, str] = {}
    if not path.exists():
        return env
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()
    return env


# Load .env before any wandb imports so WANDB_API_KEY is available.
_loaded_env = _load_env(_ENV_PATH)
for k, v in _loaded_env.items():
    if k not in os.environ:
        os.environ[k] = v

# ---------------------------------------------------------------------------
# Imports (after env loading so wandb can read the key)
# ---------------------------------------------------------------------------

import wandb  # noqa: E402


def _wandb_login() -> None:
    """Authenticate with W&B using the key from .env."""
    key = _loaded_env.get("WANDB_API_KEY", "")
    if key:
        wandb.login(key=key, anonymous="allow")
    else:
        print("WARNING: WANDB_API_KEY not found in .env — logging disabled")


# ---------------------------------------------------------------------------
# Model / config helpers
# ---------------------------------------------------------------------------

from m2r.config import Config, ModelConfig, OptimConfig, TrainConfig  # noqa: E402
from m2r.model.core import Model  # noqa: E402
from m2r.model.v1.core import V1Model, V1Config  # noqa: E402
from m2r.model.swa import swa_mask  # noqa: E402
from m2r.data.dataset import TokenizedDataset  # noqa: E402


def build_model(config: Config, model_type: str) -> torch.nn.Module:
    """Instantiate the requested model (v0 or v1)."""
    if model_type == "v0":
        return Model(config.model)
    elif model_type == "v1":
        v1_cfg = V1Config(
            d_model=config.model.d_model,
            n_layers=config.model.n_layers,
            layer_types=tuple("banded_swa" if t == "swa" else "vectorized_lin"
                              for t in config.model.layer_types),
            q_heads=config.model.q_heads,
            d_head=config.model.d_head,
            kv_heads=config.model.kv_heads,
            window=config.model.window,
            d_state=config.model.d_state,
            d_ff=config.model.d_ff,
            act=config.model.act,
            vocab_size=config.model.vocab_size,
            readout=config.model.readout,
            logit_bias=config.model.logit_bias,
            rms_eps=config.model.rms_eps,
            rope_base=config.model.rope_base,
        )
        return V1Model(v1_cfg)
    else:
        raise ValueError(f"Unknown model type: {model_type}")


def count_params(model: torch.nn.Module) -> tuple[int, int]:
    """Return (stored_params, trainable_params)."""
    total = sum(p.numel() for p in model.parameters())
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    return total, trainable


# ---------------------------------------------------------------------------
# LR scheduler
# ---------------------------------------------------------------------------


class CosineWarmupScheduler:
    """Cosine decay with linear warmup."""

    def __init__(self, warmup_steps: int, total_steps: int, base_lr: float):
        self.warmup_steps = warmup_steps
        self.total_steps = total_steps
        self.base_lr = base_lr

    def get_lr(self, step: int) -> float:
        if step < self.warmup_steps:
            # Linear warmup
            return self.base_lr * (step + 1) / self.warmup_steps
        # Cosine decay
        progress = (step - self.warmup_steps) / max(
            self.total_steps - self.warmup_steps, 1
        )
        return self.base_lr * 0.5 * (1 + math.cos(math.pi * progress))


# ---------------------------------------------------------------------------
# Evaluation
# ---------------------------------------------------------------------------


@torch.no_grad()
def evaluate(
    model: torch.nn.Module,
    dataset: TokenizedDataset,
    config: Config,
    val_tokens: int,
    device: torch.device,
) -> float:
    """Run validation: compute full_loss on val_tokens of data."""
    model.eval()
    total_loss = 0.0
    count = 0
    seq_len = config.data.sequence_length
    mask = None  # SWA mask is computed inside the model

    it = iter(dataset)
    while count * seq_len < val_tokens:
        try:
            seq = next(it)
        except StopIteration:
            break
        seq = seq.to(device)
        idx = seq[None, :seq_len]  # [1, seq_len]
        tgt = seq[None, 1:seq_len + 1]  # [1, seq_len]

        loss = model.full_loss(idx, tgt, mask)
        total_loss += loss.item() * idx.shape[1]
        count += idx.shape[1]

    model.train()
    return total_loss / max(count, 1)


# ---------------------------------------------------------------------------
# Main training loop
# ---------------------------------------------------------------------------


def train(args: argparse.Namespace) -> None:
    _wandb_login()

    # ------------------------------------------------------------------
    # Reproducibility
    # ------------------------------------------------------------------
    config = Config()
    # CLI overrides
    if args.lr is not None:
        config.optim.lr = args.lr
    if args.warmup is not None:
        config.optim.warmup_steps = args.warmup
    if args.weight_decay is not None:
        config.optim.weight_decay = args.weight_decay
    if args.grad_clip is not None:
        config.optim.grad_clip = args.grad_clip
    if args.total_tokens is not None:
        config.train.total_tokens = args.total_tokens
    if args.tokens_per_step is not None:
        config.train.tokens_per_step = args.tokens_per_step
    if args.wandb_project is not None:
        config.train.wandb_project = args.wandb_project
    if args.wandb_entity is not None:
        config.train.wandb_entity = args.wandb_entity

    torch.manual_seed(config.train.seed)
    random.seed(config.train.seed)

    device = torch.device("cpu")

    # ------------------------------------------------------------------
    # Model
    # ------------------------------------------------------------------
    model = build_model(config, args.model)
    model = model.to(device)
    stored, trainable = count_params(model)
    print(f"Model: {args.model} | stored={stored:,} | trainable={trainable:,}")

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
    total_steps = config.train.total_tokens // config.train.tokens_per_step
    scheduler = CosineWarmupScheduler(
        warmup_steps=config.optim.warmup_steps,
        total_steps=total_steps,
        base_lr=config.optim.lr,
    )

    # ------------------------------------------------------------------
    # Dataset
    # ------------------------------------------------------------------
    dataset = TokenizedDataset(
        seq_length=config.data.sequence_length,
    )
    print(f"Tokenizer vocab: {dataset.vocab_size:,}")
    print(f"Sequence length: {config.data.sequence_length:,}")
    print(f"Tokens per step: {config.train.tokens_per_step:,}")
    print(f"Total steps: {total_steps:,}")

    # ------------------------------------------------------------------
    # W&B run
    # ------------------------------------------------------------------
    run_name = f"{args.model}-{datetime.now().strftime('%Y%m%d-%H%M')}"
    run = wandb.init(
        project=args.wandb_project or config.train.wandb_project,
        name=args.wandb_run_name or run_name,
        config={
            "model_type": args.model,
            "stored_params": stored,
            "trainable_params": trainable,
            "d_model": config.model.d_model,
            "n_layers": config.model.n_layers,
            "layer_types": list(config.model.layer_types),
            "q_heads": config.model.q_heads,
            "d_head": config.model.d_head,
            "kv_heads": config.model.kv_heads,
            "window": config.model.window,
            "d_state": config.model.d_state,
            "d_ff": config.model.d_ff,
            "vocab_size": config.model.vocab_size,
            "act": config.model.act,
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
            "seed": config.train.seed,
            "dtype": config.train.dtype,
        },
    )

    # ------------------------------------------------------------------
    # Timing
    # ------------------------------------------------------------------
    train_start = time.time()

    # ------------------------------------------------------------------
    # Training loop
    # ------------------------------------------------------------------
    best_val_loss = float("inf")
    step = 0
    tokens_seen = 0
    batch_size = 1  # streaming always yields one sequence at a time

    try:
        for batch in dataset.create_dataloader(dataset):
            input_ids = batch["input_ids"].to(device)  # [1, seq_len]
            labels = batch["labels"].to(device)  # [1, seq_len]

            # Forward pass
            optimizer.zero_grad()
            loss = model.full_loss(input_ids, labels, None)

            # Backward pass
            loss.backward()

            # Gradient clipping
            if config.optim.grad_clip > 0:
                torch.nn.utils.clip_grad_norm_(
                    model.parameters(), config.optim.grad_clip
                )

            # Step
            lr = scheduler.get_lr(step)
            for param_group in optimizer.param_groups:
                param_group["lr"] = lr
            optimizer.step()

            # Logging
            if step % config.train.log_every == 0:
                wandb.log({
                    "loss": loss.item(),
                    "lr": lr,
                    "tokens_seen": tokens_seen,
                    "step": step,
                }, step=step)

                if step % (config.train.log_every * 10) == 0:
                    elapsed = time.time() - train_start
                    tok_per_sec = tokens_seen / elapsed if elapsed > 0 else 0
                    print(
                        f"Step {step:>8d} | "
                        f"Loss {loss.item():.4f} | "
                        f"LR {lr:.6e} | "
                        f"Toks {tokens_seen:>12d} | "
                        f"{tok_per_sec:.0f} tok/s | "
                        f"Elapsed {elapsed:.0f}s"
                    )

            # Validation
            if step > 0 and step % config.train.val_every == 0:
                val_loss = evaluate(
                    model, dataset, config,
                    config.train.val_tokens, device,
                )
                wandb.log({"val_loss": val_loss}, step=step)
                print(f"  Val loss: {val_loss:.4f} (best: {best_val_loss:.4f})")

                if val_loss < best_val_loss:
                    best_val_loss = val_loss
                    # Save checkpoint
                    ckpt_path = Path(args.ckpt_dir) / f"best_{args.model}.pt"
                    ckpt_path.parent.mkdir(parents=True, exist_ok=True)
                    torch.save({
                        "step": step,
                        "model_state": model.state_dict(),
                        "optimizer_state": optimizer.state_dict(),
                        "config": config.to_dict(),
                        "best_val_loss": best_val_loss,
                    }, str(ckpt_path))
                    print(f"  New best checkpoint saved to {ckpt_path}")

            # Regular checkpointing
            if step > 0 and step % config.train.ckpt_every == 0:
                ckpt_path = Path(args.ckpt_dir) / f"checkpoint_{step}.pt"
                ckpt_path.parent.mkdir(parents=True, exist_ok=True)
                torch.save({
                    "step": step,
                    "model_state": model.state_dict(),
                    "optimizer_state": optimizer.state_dict(),
                    "config": config.to_dict(),
                    "best_val_loss": best_val_loss,
                }, str(ckpt_path))
                print(f"  Checkpoint saved: {ckpt_path}")

            step += 1
            tokens_seen += config.train.tokens_per_step

            # Termination
            if tokens_seen >= config.train.total_tokens:
                print(f"Reached target tokens ({tokens_seen:,}). Stopping.")
                break

    except KeyboardInterrupt:
        print(f"\nInterrupted at step {step}, tokens_seen={tokens_seen:,}")

    # ------------------------------------------------------------------
    # Final
    # ------------------------------------------------------------------
    final_ckpt = Path(args.ckpt_dir) / f"final_{args.model}.pt"
    final_ckpt.parent.mkdir(parents=True, exist_ok=True)
    torch.save({
        "step": step,
        "model_state": model.state_dict(),
        "optimizer_state": optimizer.state_dict(),
        "config": config.to_dict(),
        "best_val_loss": best_val_loss,
        "tokens_seen": tokens_seen,
    }, str(final_ckpt))
    print(f"Final checkpoint: {final_ckpt}")

    run.finish()
    print(f"Done. {step} steps, {tokens_seen:,} tokens, best val_loss={best_val_loss:.4f}")


# ---------------------------------------------------------------------------
# CLI entrypoint
# ---------------------------------------------------------------------------

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="M2R training loop")
    p.add_argument(
        "--model", type=str, default="v1",
        choices=["v0", "v1"],
        help="Model variant (default: v1)",
    )
    p.add_argument("--lr", type=float, default=None, help="Override learning rate")
    p.add_argument("--warmup", type=int, default=None, help="Override warmup steps")
    p.add_argument("--weight-decay", type=float, default=None)
    p.add_argument("--grad-clip", type=float, default=None)
    p.add_argument("--total-tokens", type=int, default=None)
    p.add_argument("--tokens-per-step", type=int, default=None)
    p.add_argument("--wandb-project", type=str, default=None)
    p.add_argument("--wandb-run-name", type=str, default=None)
    p.add_argument("--wandb-entity", type=str, default=None)
    p.add_argument("--ckpt-dir", type=str, default="checkpoints")
    return p.parse_args()


if __name__ == "__main__":
    args = parse_args()
    train_start = time.time()
    train(args)
