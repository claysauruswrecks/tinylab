"""Typed result structs for V1 model benchmarking."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class V1ModelBenchmarkRow:
    """Single row in the V1 model benchmark CSV output."""

    model: str
    component: str  # "forward" or "forward_backward"
    seq_len: int
    forward_ms: float
    forward_backward_ms: float
    params: int

    def to_dict(self) -> dict:
        """Convert to dict for CSV export."""
        return {
            "model": self.model,
            "component": self.component,
            "seq_len": self.seq_len,
            "forward_ms": self.forward_ms,
            "forward_backward_ms": self.forward_backward_ms,
            "params": self.params,
        }


@dataclass(frozen=True, slots=True)
class V1SmokeTestResult:
    """Result of a single smoke test check."""

    name: str
    passed: bool
    details: str = ""
