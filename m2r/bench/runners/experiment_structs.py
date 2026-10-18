"""Typed structs for the experiment launcher.

These replace bare ``dict[str, Any]`` and ``dict`` return values in
``bench/runners/launch.py`` so the experiment schema is self-documenting
and mypy can check callers.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class ExperimentResult:
    """Return value from ``run_experiment()``."""

    name: str
    model: str
    exit_code: int
    elapsed_seconds: float
    success: bool
    metrics: dict[str, Any] | None = None
