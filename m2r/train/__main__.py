"""Entry point for ``python -m m2r.train``.

Usage::

    python -m m2r.train --model v0 --wandb-project m2r-v0
    python -m m2r.train --model v1 --wandb-project m2r-v1
    python -m m2r.train --lr 1e-3 --warmup 500 --total-tokens 1000000000
"""
from __future__ import annotations

import sys

from m2r.train.cli import parse_args
from m2r.train.main import train


def main() -> None:
    """Parse CLI arguments and run the training loop."""
    args = parse_args()
    train(args)


if __name__ == "__main__":
    main()
