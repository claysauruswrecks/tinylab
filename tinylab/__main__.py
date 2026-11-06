"""M2R — Tiny Causal Language Model for Single-Core AMX Training.

Usage::

    python -m tinylab --help
    python -m tinylab infer --checkpoint checkpoints/v0.pt
    python -m tinylab train --model v0
"""

from __future__ import annotations

import argparse
import sys


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="m2r",
        description="M2R — Tiny causal LM for single-core AMX training",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # infer
    infer_p = sub.add_parser("infer", help="Run inference")
    infer_p.add_argument("--checkpoint", default=None)
    infer_p.add_argument("--model", default="v0")
    infer_p.add_argument("--tokenizer-type", default=None)
    infer_p.add_argument("--temperature", type=float, default=0.0)
    infer_p.add_argument("--top-p", type=float, default=1.0)
    infer_p.add_argument("--max-new-tokens", type=int, default=256)
    infer_p.add_argument("--prompt", default=None)
    infer_p.add_argument("--interactive", action="store_true")
    infer_p.add_argument("--device", default="cpu")

    # train
    train_p = sub.add_parser("train", help="Train a model")
    train_p.add_argument("--model", default="v0")
    train_p.add_argument("--wandb-project", default=None)
    train_p.add_argument("--lr", type=float, default=None)
    train_p.add_argument("--warmup", type=int, default=None)
    train_p.add_argument("--total-tokens", type=int, default=None)

    args = parser.parse_args()

    if args.command == "infer":
        from .infer import main as infer_main
        # Re-parse with infer-specific args
        sys.argv = ["m2r-infer"]
        for k, v in vars(args).items():
            if k == "command":
                continue
            if v is not None and v is not False:
                sys.argv.append(f"--{k.replace('_', '-')}")
                sys.argv.append(str(v))
        infer_main()
    elif args.command == "train":
        from .train.cli import parse_args as train_parse
        from .train.main import train
        sys.argv = ["train"]
        for k, v in vars(args).items():
            if k == "command":
                continue
            if v is not None:
                sys.argv.append(f"--{k.replace('_', '-')}")
                sys.argv.append(str(v))
        cfg = train_parse()
        train(cfg)


if __name__ == "__main__":
    main()
