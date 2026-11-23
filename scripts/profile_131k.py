#!/usr/bin/env python3
# ============================================================================
# ARCHIVED — mark for archival
# ============================================================================
# This file is marked for archival in the tinylab cleanup (2026-11-23).
# It is dead weight: superseded by the modern training pipeline
# (``python -m tinylab.train``) and the golden on-ramps
# (``make train-composition-ramp`` / ``make bench-composition-*``).
#
# Reason: One-off profiling scripts for debugging throughput, memory, and data loading. They use hardcoded paths and ad-hoc logic.
#
# Future integration plan: If any profiling methodology is reusable, capture it as a bench suite in tinylab/bench/suites/bench_profile.py instead.
# ============================================================================
#
"""Profile 131k context training with per-phase timing.

Usage:
    python scripts/profile_131k.py --model v2 --total-tokens 500000

Calls the actual tinylab.train CLI entrypoint with timing instrumentation.
"""

from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path


def profile_train(args: argparse.Namespace) -> None:
    """Run training with per-phase timing."""
    t0 = time.monotonic()

    def _label(msg: str) -> None:
        elapsed = time.monotonic() - t0
        print(f"[{elapsed:7.1f}s] {msg}", flush=True)

    # Set up environment
    os.environ["PYTHONUNBUFFERED"] = "1"
    os.environ["OMP_NUM_THREADS"] = "16"
    os.environ["MKL_NUM_THREADS"] = "16"

    _label("Building CLI args for tinylab.train...")

    # Build CLI namespace matching tinylab.train.cli.parse_args()
    cli = argparse.Namespace()
    cli.model = args.model
    cli.total_tokens = args.total_tokens
    cli.seq_len = args.seq_len
    cli.d_model = args.d_model
    cli.n_layers = args.n_layers
    cli.dtype = args.dtype
    cli.lr = args.lr
    cli.warmup = args.warmup
    cli.weight_decay = args.weight_decay
    cli.grad_clip = args.grad_clip
    cli.data_source = "local"
    cli.data_file = str(Path(__file__).resolve().parent.parent / "tinylab" / "data" / "synthetic_worked.jsonl")
    cli.log_every = 10
    cli.eval_every = 50
    cli.bf16 = args.dtype == "bf16"
    cli.wandb_offline = True  # skip W&B for profiling
    cli.use_checkpointing = False
    cli.compile = False
    cli.wandb_project = None
    cli.wandb_run_name = None
    cli.wandb_entity = None
    cli.wandb_dir = None
    cli.ckpt_dir = "checkpoints"
    cli.tokenizer_type = None
    cli.dataset_name = "local/synthetic"  # Avoid Nemotron auto-detection
    cli.dataset_config = None
    cli.num_epochs = 0  # Disable epoch-based training; use total_tokens only
    cli.tokens_per_step = None
    cli.min_tok_s = None
    cli.adaptive_softmax = False
    cli.loss = "cross_entropy"
    cli.training_method = "standard"
    cli.reasoning_mode = False
    cli.dff = None
    cli.window = None
    cli.encoder_layers = None
    cli.decoder_layers = None
    cli.readout = None
    cli.sliding_window = None
    cli.d_state = None
    cli.act = None
    cli.layer_types = None
    cli.depth_mu = None
    cli.depth_sigma = None
    cli.depth_lambda = None
    cli.early_exit = False
    cli.exit_threshold = None
    cli.exit_patience = None
    cli.max_r = None
    cli.prelude_layers = None
    cli.core_blocks = None
    cli.loop_r = None
    cli.coda_layers = None
    cli.moe_routing = False
    cli.moe_routes = None
    cli.fprm = False
    cli.max_iter = 64
    cli.fp_thresh = 1e-4
    cli.training_mode = "det"
    cli.stepsize = 0.01
    cli.stepsize_decay = 0.99
    cli.decay_patience = 3
    cli.init_std = 0.02
    cli.fixed_init = False
    cli.yarn_factor = None
    cli.yarn_temp = None
    cli.yarn_mode = None
    cli.nope_layers = None
    cli.nope_log_a = None
    cli.extension_mode = None
    cli.coconut = False
    cli.latent_tokens = 4
    cli.seq_len_cap = None

    _label(f"Model={cli.model}, seq_len={cli.seq_len:,}, tokens={cli.total_tokens:,}")
    _label("Calling tinylab.train.main.train()...")

    from tinylab.train.main import train

    train(cli)

    _label("train() returned normally")
    print(f"\nTotal elapsed: {time.monotonic() - t0:.1f}s")


def main():
    parser = argparse.ArgumentParser(description="Profile 131k context training")
    parser.add_argument("--model", default="v2")
    parser.add_argument("--total-tokens", type=int, default=500_000)
    parser.add_argument("--seq-len", type=int, default=131072)
    parser.add_argument("--d-model", type=int, default=512)
    parser.add_argument("--n-layers", type=int, default=6)
    parser.add_argument("--dtype", default="bf16")
    parser.add_argument("--lr", type=float, default=3e-4)
    parser.add_argument("--warmup", type=int, default=2000)
    parser.add_argument("--weight-decay", type=float, default=0.1)
    parser.add_argument("--grad-clip", type=float, default=1.0)
    args = parser.parse_args()
    profile_train(args)


if __name__ == "__main__":
    main()
