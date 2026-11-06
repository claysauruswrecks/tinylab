#!/usr/bin/env python3
"""SFT fine-tuning on NVIDIA Nemotron math + code reasoning data.

Usage:
    python scripts/train_nemotron_sft.py \
        --model v0 \
        --tokenizer-type amx_bpe \
        --seq-len 2048 \
        --total-tokens 500000000 \
        --lr 1e-4 \
        --warmup 500 \
        --resume-from checkpoints/pretrain_nemotron/last.pt
"""

import argparse
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from tinylab.data.nemotron_datasets import NemotronSFTDataset
from tinylab.train.main import train


def main():
    parser = argparse.ArgumentParser(description="SFT on Nemotron data")
    parser.add_argument("--model", default="v0")
    parser.add_argument("--tokenizer-type", default="amx_bpe")
    parser.add_argument("--seq-len", type=int, default=2048)
    parser.add_argument("--total-tokens", type=int, default=500_000_000)
    parser.add_argument("--tokens-per-step", type=int, default=None)
    parser.add_argument("--lr", type=float, default=1e-4)
    parser.add_argument("--warmup", type=int, default=500)
    parser.add_argument("--weight-decay", type=float, default=0.01)
    parser.add_argument("--grad-clip", type=float, default=1.0)
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--compile", action="store_true")
    parser.add_argument("--bf16", action="store_true")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--wandb-offline", action="store_true")
    parser.add_argument("--wandb-project", default="tinylab")
    parser.add_argument("--resume-from", default=None)
    parser.add_argument("--debug-dump", action="store_true")
    args = parser.parse_args()

    if args.tokens_per_step is None:
        args.tokens_per_step = args.batch_size * args.seq_len

    # Create the SFT dataset wrapper (30% math, 70% code)
    print("Creating NemotronSFTDataset...")
    dataset = NemotronSFTDataset(
        tokenizer_type=args.tokenizer_type,
        seq_length=args.seq_len,
        seed=args.seed,
    )
    print(f"  Math: nvidia/Nemotron-SFT-Math-v4")
    print(f"  Code: nvidia/OpenCodeReasoning (split_0)")

    train(args, dataset=dataset)


if __name__ == "__main__":
    main()
