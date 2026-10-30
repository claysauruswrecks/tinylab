#!/usr/bin/env python3
"""Train AMX V0 on NVIDIA Nemotron Pretraining-Specialized-v1.1.

Usage:
    python scripts/train_nemotron_pretrain.py \\
        --model v0 \\
        --tokenizer-type amx_bpe \\
        --seq-len 2048 \\
        --total-tokens 4300000000 \\
        --lr 3e-4 \\
        --warmup 1000 \\
        --batch-size 32 \\
        --compile
"""

import argparse
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from m2r.data.nemotron_datasets import NemotronPretrainDataset
from m2r.train.main import train


def main():
    parser = argparse.ArgumentParser(description="Train on Nemotron pretrain data")
    parser.add_argument("--model", default="v0")
    parser.add_argument("--tokenizer-type", default="amx_bpe")
    parser.add_argument("--seq-len", type=int, default=2048)
    parser.add_argument("--total-tokens", type=int, default=4_300_000_000)
    parser.add_argument("--tokens-per-step", type=int, default=None)
    parser.add_argument("--lr", type=float, default=3e-4)
    parser.add_argument("--warmup", type=int, default=1000)
    parser.add_argument("--weight-decay", type=float, default=0.1)
    parser.add_argument("--grad-clip", type=float, default=1.0)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--compile", action="store_true")
    parser.add_argument("--bf16", action="store_true")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--wandb-offline", action="store_true")
    parser.add_argument("--wandb-project", default="littlemachines")
    parser.add_argument("--debug-dump", action="store_true")
    args = parser.parse_args()

    if args.tokens_per_step is None:
        args.tokens_per_step = args.batch_size * args.seq_len

    train(args)


if __name__ == "__main__":
    main()
