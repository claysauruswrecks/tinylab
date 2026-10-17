"""CPU training loop for M2R with W&B tracking.

.. deprecated::
    This file is deprecated. Use the ``m2r.train`` package instead::

        # Train v0 model
        python -m m2r.train --model v0 --wandb-project m2r-v0

        # Train v1 model
        python -m m2r.train --model v1 --wandb-project m2r-v1

        # Override defaults
        python -m m2r.train --lr 1e-3 --warmup 500 --total-tokens 1000000000

The old entrypoint is removed.  If you need the former ``train()`` function
for legacy scripts, import it directly from the package::

    from m2r.train.main import train
"""
from __future__ import annotations

import warnings

warnings.warn(
    "m2r.train is deprecated. Use ``python -m m2r.train`` or "
    "import from ``m2r.train.main``, ``m2r.train.loop``, etc.",
    DeprecationWarning,
    stacklevel=2,
)

from m2r.train.main import train
from m2r.train.cli import parse_args
from m2r.train.models import build_model, count_params

__all__ = ["train", "parse_args", "build_model", "count_params"]
