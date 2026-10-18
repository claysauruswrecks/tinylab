"""M2R training package.

Exports the main training entrypoint, CLI parser, model builders, and
snapshot/decode helpers (used by ``m2r.infer`` and ``m2r.train``).
"""

from __future__ import annotations

from m2r.train.main import train
from m2r.train.cli import parse_args
from m2r.train.models import build_model, count_params
from m2r.train.snapshot import (
    ids_to_text_unicode,
    ids_to_text_amx,
    full_io_snapshot,
    top_k_samples,
    truncate_to_first_sample,
)
from m2r.train.eval import evaluate
from m2r.train.metrics import _write_metrics
from m2r.train.scheduler import CosineWarmupScheduler, compute_alpha
from m2r.bench.utils.env import _load_env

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
