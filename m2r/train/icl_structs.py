"""Typed structs for ICL probe results.

These replace bare ``dict[str, float]`` return values in
``train/eval.py`` so the ICL schema is self-documenting and
mypy can check callers.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class IclProbeResult:
    """Return value from ICL probe functions."""

    icl_accuracy: float
    icl_reverse_loss: float
    icl_trials: int

    def to_dict(self) -> dict[str, float]:
        """Convert to dict for integration with existing metric dict."""
        return {
            "icl_accuracy": self.icl_accuracy,
            "icl_reverse_loss": self.icl_reverse_loss,
            "icl_trials": float(self.icl_trials),
        }


@dataclass
class IclSumResult:
    """Return value from icl_probe_sum_mod_256."""

    icl_sum_accuracy: float
    icl_sum_loss: float
    icl_trials: int

    def to_dict(self) -> dict[str, float]:
        """Convert to dict for integration with existing metric dict."""
        return {
            "icl_sum_accuracy": self.icl_sum_accuracy,
            "icl_sum_loss": self.icl_sum_loss,
            "icl_trials": float(self.icl_trials),
        }
