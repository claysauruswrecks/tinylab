"""CPU training loop for M2R with W&B tracking.

.. deprecated::
    This file is deprecated. Use the ``tinylab.train`` package instead::

        # Train v0 model
        python -m tinylab.train --model v0 --wandb-project m2r-v0

        # Train v1 model
        python -m tinylab.train --model v1 --wandb-project m2r-v1

        # Override defaults
        python -m tinylab.train --lr 1e-3 --warmup 500 --total-tokens 1000000000

The old entrypoint is removed.  If you need the former ``train()`` function
for legacy scripts, import it directly from the package::

    from tinylab.train.main import train
"""

from __future__ import annotations

import warnings

warnings.warn(
    "tinylab.train is deprecated. Use ``python -m tinylab.train`` or import from ``tinylab.train.main``, ``tinylab.train.loop``, etc.",
    DeprecationWarning,
    stacklevel=2,
)

from tinylab.train.main import train
from tinylab.train.cli import parse_args
from tinylab.train.models import build_model, count_params

__all__ = ["train", "parse_args", "build_model", "count_params"]
