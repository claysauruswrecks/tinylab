"""Typed result structs for benchmark suite outputs.

Each benchmark function returns a dict with a known shape.
These dataclasses provide type safety without runtime overhead
(the struct is converted to dict at the call site).

Performance: zero-cost during inference — only used in bench/ modules.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class BenchmarkResult:
    """Standard result shape for component-level benchmarks.

    Returned by benchmark_swa, benchmark_lin_attn, benchmark_mlp,
    and benchmark_rmsnorm.  The training loop never reads this.
    """

    component: str
    seq_len: int
    mean_ms: float
    min_ms: float
    max_ms: float
    p95_ms: float
    # Extra fields for specialized benchmarks (optional)
    yarn_factor: float | None = None
    std_mean_ms: float | None = None
    max_diff: float | None = None

    def to_dict(self) -> dict[str, Any]:
        """Convert to dict for CSV writing."""
        return {k: v for k, v in vars(self).items()}


@dataclass(frozen=True)
class FullModelBenchmarkResult:
    """Result shape for the full-model forward+backward benchmark.

    Returned by benchmark_full_model.  Not used in training/inference hot paths.
    """

    component: str
    seq_len: int
    mean_ms: float
    min_ms: float
    max_ms: float
    p95_ms: float
    backward_mean_ms: float | None = None
    backward_min_ms: float | None = None
    # Throughput in tokens/second (derived from latency)
    tok_s_fwd: float | None = None
    tok_s_bwd: float | None = None

    def to_dict(self) -> dict[str, Any]:
        """Convert to dict for CSV writing."""
        return {k: v for k, v in vars(self).items()}


@dataclass(frozen=True)
class ParamCountResult:
    """Result shape for benchmark_param_count.

    Returned by benchmark_param_count.  Only used in bench/ modules.
    """

    total_params: int
    bf16_size_mb: float
    fp32_size_mb: float
    top_params: list[tuple[str, int]]  # (name, element_count)

    def to_dict(self) -> dict[str, Any]:
        """Convert to dict for CSV writing."""
        return {k: v for k, v in vars(self).items()}
