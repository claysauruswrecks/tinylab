"""Benchmarking utilities for tinylab.

Subpackages:

- ``bench.runners`` — orchestration and execution harness
- ``bench.suites`` — individual benchmark suite implementations
- ``bench.utils`` — shared helper utilities
"""

from __future__ import annotations

# Re-export key symbols for backward compatibility
from .runners.grid import run_all
from .runners.launch import build_train_args, main as launch_main
from .runners.grid_bench import run_grid_bench
from .runners.certification_bench import (
    load_corpus,
    run_certification_benchmark,
)
from .utils.min_cfg_factory import _min_cfg, _min_cfg_with_kwargs
from .suites import discover_suites
from .suites import Suite

__all__ = [
    "run_all",
    "build_train_args",
    "launch_main",
    "run_grid_bench",
    "load_corpus",
    "run_certification_benchmark",
    "_min_cfg",
    "_min_cfg_with_kwargs",
    "discover_suites",
    "Suite",
]
