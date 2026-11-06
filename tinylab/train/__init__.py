"""M2R training package.

Exports the main training entrypoint, CLI parser, model builders, and
snapshot/decode helpers (used by ``tinylab.infer`` and ``tinylab.train``).
"""

from __future__ import annotations

from .main import train
from .cli import parse_args
from .models import build_model, count_params
from .snapshot import (
    ids_to_text_unicode,
    ids_to_text_amx,
    full_io_snapshot,
    top_k_samples,
    truncate_to_first_sample,
)
from .eval import evaluate
from .metrics import _write_metrics
from .scheduler import CosineWarmupScheduler, compute_alpha
from ..bench.utils.env import _load_env

__all__ = [
    "train",
    "parse_args",
    "build_model",
    "count_params",
    "ids_to_text_unicode",
    "ids_to_text_amx",
    "full_io_snapshot",
    "top_k_samples",
    "truncate_to_first_sample",
    "evaluate",
    "_write_metrics",
    "CosineWarmupScheduler",
    "compute_alpha",
    "_load_env",
]
