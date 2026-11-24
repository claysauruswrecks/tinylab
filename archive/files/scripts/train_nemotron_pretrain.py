#!/usr/bin/env python3
# ============================================================================
# ARCHIVED — mark for archival
# ============================================================================
# This file is marked for archival in the tinylab cleanup (2026-11-23).
# It is dead weight: superseded by the modern training pipeline
# (``python -m tinylab.train``) and the golden on-ramps
# (``make train-composition-ramp`` / ``make bench-composition-*``).
#
# Reason: 61 historical training scripts (v3–v43, codi, simcot, hybrid, nemotron, v0/v1) that predate the unified ``tinylab.train`` package. They use hardcoded paths, ad-hoc subprocess calls, and are superseded by YAML configs in experiments/ plus the composition model pipeline.
#
# Future integration plan: The experiment knowledge is preserved in scripts/consolidated_experiments.py (reference only). If any training technique (e.g., gru-sequence-loss, autoregressive-loss, specific init schemes) is still needed, it should be wired through the modern config system (tinylab/train/config.py) and tested in the composition ramp pipeline, not via standalone scripts.
# ============================================================================
#
"""Train AMX V0 on NVIDIA Nemotron Pretraining-Specialized-v1.1.

Uses NemotronPretrainDataset (4 configs, round-robin) wrapped around
the existing TokenizedDataset streaming infrastructure.

Usage:
    python scripts/train_nemotron_pretrain.py \
        --model v0 \
        --tokenizer-type amx_bpe \
        --seq-len 2048 \
        --total-tokens 4300000000 \
        --lr 3e-4 \
        --warmup 1000 \
        --batch-size 32 \
        --compile
"""

import argparse
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from tinylab.data.nemotron_datasets import NemotronPretrainDataset
from tinylab.train.main import train


def build_args():
    """Build argparse.Namespace with ALL attributes apply_cli_overrides expects."""
    parser = argparse.ArgumentParser(description="Train on Nemotron pretrain data")
    # Core
    parser.add_argument("--model", default="v0")
    parser.add_argument("--tokenizer-type", default="amx_bpe")
    # Data
    parser.add_argument("--seq-len", type=int, default=2048)
    parser.add_argument("--seq-len-cap", type=int, default=None)
    parser.add_argument("--total-tokens", type=int, default=4_300_000_000)
    parser.add_argument("--tokens-per-step", type=int, default=None)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--num-epochs", type=int, default=1)
    # Optimizer
    parser.add_argument("--lr", type=float, default=3e-4)
    parser.add_argument("--warmup", type=int, default=1000)
    parser.add_argument("--weight-decay", type=float, default=0.1)
    parser.add_argument("--grad-clip", type=float, default=1.0)
    # Model overrides
    parser.add_argument("--dff", type=int, default=None)
    parser.add_argument("--window", type=int, default=None)
    parser.add_argument("--d-model", type=int, default=None)
    parser.add_argument("--n-layers", type=int, default=None)
    parser.add_argument("--readout", type=str, default=None)
    parser.add_argument("--sliding-window", type=int, default=None)
    parser.add_argument("--act", type=str, default=None)
    parser.add_argument("--d-state", type=int, default=None)
    parser.add_argument("--layer-types", type=str, default=None)
    parser.add_argument("--encoder-layers", type=int, default=None)
    parser.add_argument("--decoder-layers", type=int, default=None)
    # Training flags
    parser.add_argument("--compile", action="store_true")
    parser.add_argument("--bf16", action="store_true")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--wandb-offline", action="store_true")
    parser.add_argument("--wandb-project", default="tinylab")
    parser.add_argument("--debug-dump", action="store_true")
    parser.add_argument("--use-checkpointing", action="store_true")
    # Logging
    parser.add_argument("--log-every", type=int, default=None)
    parser.add_argument("--eval-every", type=int, default=None)
    parser.add_argument("--experiment-idx", type=int, default=None)
    parser.add_argument("--wandb-run-name", type=str, default=None)
    parser.add_argument("--wandb-dir", type=str, default=None)
    parser.add_argument("--wandb-entity", type=str, default=None)
    # Data source overrides
    parser.add_argument("--data-source", type=str, default=None)
    parser.add_argument("--dataset-name", type=str, default=None)
    parser.add_argument("--dataset-config", type=str, default=None)
    parser.add_argument("--data-file", type=str, default=None)
    # Advanced model args
    parser.add_argument("--depth-mu", type=float, default=None)
    parser.add_argument("--depth-sigma", type=float, default=None)
    parser.add_argument("--depth-lambda", type=int, default=None)
    parser.add_argument("--early-exit", action="store_true")
    parser.add_argument("--exit-threshold", type=float, default=None)
    parser.add_argument("--exit-patience", type=int, default=None)
    parser.add_argument("--max-r", type=int, default=None)
    parser.add_argument("--prelude-layers", type=int, default=None)
    parser.add_argument("--core-blocks", type=int, default=None)
    parser.add_argument("--loop-r", type=int, default=None)
    parser.add_argument("--coda-layers", type=int, default=None)
    # YaRN context extension
    parser.add_argument("--yarn-factor", type=float, default=None)
    parser.add_argument("--yarn-temp", type=float, default=None)
    # NoPE layers
    parser.add_argument("--nope-layers", type=int, default=None)
    parser.add_argument("--nope-log-a", type=float, default=None)
    parser.add_argument("--moe-routing", action="store_true")
    parser.add_argument("--moe-routes", type=str, default=None)
    parser.add_argument("--fp-thresh", type=float, default=None)
    parser.add_argument("--fprm", action="store_true")
    parser.add_argument("--max-iter", type=int, default=None)
    parser.add_argument("--training-mode", type=str, default=None)
    parser.add_argument("--stepsize", type=float, default=None)
    parser.add_argument("--stepsize-decay", type=float, default=None)
    parser.add_argument("--decay-patience", type=int, default=None)
    parser.add_argument("--init-std", type=float, default=None)
    parser.add_argument("--fixed-init", action="store_true")
    parser.add_argument("--init-scheme", type=str, default=None)
    parser.add_argument("--d-mem", type=int, default=None)
    parser.add_argument("--imitation-loss", action="store_true")
    parser.add_argument("--imitation-lambda", type=float, default=0.5)
    parser.add_argument("--professor-forcing", action="store_true")
    parser.add_argument("--noise-scale", type=float, default=0.3)
    # Reasoning mode
    parser.add_argument("--reasoning-mode", action="store_true")
    parser.add_argument("--reasoning-mode-log-every", type=int, default=None)
    parser.add_argument("--think-min-len", type=int, default=None)
    parser.add_argument("--think-max-len", type=int, default=None)
    parser.add_argument("--think-temperature", type=float, default=None)
    parser.add_argument("--think-top-p", type=float, default=None)
    parser.add_argument("--reinforce-baseline", action="store_true")
    parser.add_argument("--reinforce-baseline-alpha", type=float, default=None)
    parser.add_argument("--reinforce-advantage-clip", type=float, default=None)
    parser.add_argument("--reinforce-lambda", type=float, default=None)
    parser.add_argument("--think-token-id", type=int, default=None)
    parser.add_argument("--think-end-token-id", type=int, default=None)
    parser.add_argument("--answer-token-id", type=int, default=None)
    parser.add_argument("--answer-end-token-id", type=int, default=None)
    # Loss options
    parser.add_argument("--label-smoothing", type=float, default=None)
    parser.add_argument("--sequence-loss", action="store_true")
    parser.add_argument("--gru-sequence-loss", action="store_true")
    parser.add_argument("--autoregressive-loss", action="store_true")
    parser.add_argument("--bce-loss", action="store_true")
    parser.add_argument("--scheduled-sampling", action="store_true")
    parser.add_argument("--adaptive-softmax", action="store_true")
    parser.add_argument("--banned-tokens", type=str, default=None)
    parser.add_argument("--resume-from", type=str, default=None)
    return parser.parse_args()


def main():
    args = build_args()

    if args.tokens_per_step is None:
        args.tokens_per_step = args.batch_size * args.seq_len

    # Create the wrapped Nemotron pretrain dataset (4 configs, round-robin)
    print("Creating NemotronPretrainDataset...")
    dataset = NemotronPretrainDataset(
        tokenizer_type=args.tokenizer_type,
        seq_length=args.seq_len,
        seed=args.seed,
    )
    print(f"  {len(dataset._datasets)} configs loaded")

    train(args, dataset=dataset)


if __name__ == "__main__":
    main()
