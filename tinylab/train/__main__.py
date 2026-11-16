"""Entry point for ``python -m tinylab.train``.

Usage::

    python -m tinylab.train --model v0 --wandb-project m2r-v0
    python -m tinylab.train --model v1 --wandb-project m2r-v1
    python -m tinylab.train --lr 1e-3 --warmup 500 --total-tokens 1000000000
"""

from __future__ import annotations

import warnings

# Suppress macOS + Python 3.14 multiprocessing semaphore leak warnings
# from the datasets library streaming workers. The leak is benign —
# it only appears on process exit and does not affect training.
warnings.filterwarnings("ignore", "resource_tracker.*leaked semaphore")


from .cli import parse_args
from .main import train


def main() -> None:
    """Parse CLI arguments and run the training loop."""
    args = parse_args()
    train(args)


if __name__ == "__main__":
    main()
