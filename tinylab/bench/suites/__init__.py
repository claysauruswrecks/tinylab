"""Benchmark suite protocol and discovery.

Each runner suite module must export:
    - name: str
    - description: str
    - run(config) -> dict

The module list comes from tinylab.catalog.SUITES. Do not copy it here.
"""

from __future__ import annotations

import importlib
from abc import ABC, abstractmethod
from typing import Any

from ...catalog import SUITES, cli_suites, runner_suites


class Suite(ABC):
    """Protocol for a single benchmark suite."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Suite identifier (e.g. 'grid_bench')."""

    @property
    @abstractmethod
    def description(self) -> str:
        """One-line description of what the suite tests."""

    @abstractmethod
    def run(self, config: dict[str, Any] | None = None) -> dict[str, Any]:
        """Run this suite and return results dict."""


def _load(module: str):
    return importlib.import_module(f"tinylab.bench.suites.{module}")


def discover_suites() -> list:
    """Import every suite in the catalog, runner and cli."""
    return [_load(spec.module) for spec in SUITES]


def discover_runner_suites() -> list:
    """Import suites the unified runner executes."""
    return [_load(spec.module) for spec in runner_suites()]


def discover_cli_suites() -> list:
    """Import CLI scripts the runner does not replace."""
    return [_load(spec.module) for spec in cli_suites()]
