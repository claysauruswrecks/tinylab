"""Benchmark suite protocol and discovery.

Each suite module must export:
    - name: str          — human-readable suite name
    - description: str   — one-line description of what the suite tests
    - run(config) -> dict[str, Any]  — execute the suite, return results dict
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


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


def discover_suites() -> list[Suite]:
    """Import and return all registered suite modules."""
    from . import (
        grid_bench,
        certification,
        bpe_vulnerability,
        model_architecture,
        training_methods,
        optimization_features,
        loss_functions,
        elicitation,
        moe_routing,
        loop_block,
        v2_hybrid,
        precision_scan,
        speed_benchmark,
        component_benchmarks,
        data_pipeline,
        four_axis_component,
        composed_models,
        training_grid,
        bench_layers,
        bench_v1,
        bench_v1_model,
        bench_speed,
        bench_v1_tokenizers,
        model_bench,
        model_variants,
    )
    return [
        grid_bench,
        certification,
        bpe_vulnerability,
        model_architecture,
        training_methods,
        optimization_features,
        loss_functions,
        elicitation,
        moe_routing,
        loop_block,
        v2_hybrid,
        precision_scan,
        speed_benchmark,
        component_benchmarks,
        data_pipeline,
        four_axis_component,
        composed_models,
        training_grid,
        bench_layers,
        bench_v1,
        bench_v1_model,
        bench_speed,
        bench_v1_tokenizers,
        model_bench,
        model_variants,
    ]
