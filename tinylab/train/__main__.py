"""Entry point for ``python -m tinylab.train``.

Usage::

    python -m tinylab.train --model v0 --wandb-project m2r-v0
    python -m tinylab.train --model v1 --wandb-project m2r-v1
    python -m tinylab.train --lr 1e-3 --warmup 500 --total-tokens 1000000000
"""

from __future__ import annotations

import os
import warnings

# Maximize CPU utilization: use all cores for OMP/MKL/PyTorch
os.environ.setdefault("OMP_NUM_THREADS", str(os.cpu_count()))
os.environ.setdefault("MKL_NUM_THREADS", str(os.cpu_count()))
os.environ.setdefault("OPENBLAS_NUM_THREADS", str(os.cpu_count()))
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", str(os.cpu_count()))
os.environ.setdefault("NUMEXPR_NUM_THREADS", str(os.cpu_count()))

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
