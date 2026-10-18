"""Typed structs for training loop result dicts.

Used by ``training/trainers/`` stubs and any code that expects
``{"loss": float, "mean_reward": float, ...}`` dicts.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class LossResult:
    """Result from a training step that returns only loss and reward."""

    loss: float = 0.0
    mean_reward: float = 0.0

    def to_dict(self) -> dict[str, float]:
        """Convert to plain dict."""
        return {"loss": self.loss, "mean_reward": self.mean_reward}


@dataclass(frozen=True, slots=True)
class LossWithKlResult:
    """Result from a training step that also returns KL penalty."""

    loss: float = 0.0
    mean_reward: float = 0.0
    kl_penalty: float = 0.0

    def to_dict(self) -> dict[str, float]:
        """Convert to plain dict."""
        return {
            "loss": self.loss,
            "mean_reward": self.mean_reward,
            "kl_penalty": self.kl_penalty,
        }


@dataclass(frozen=True, slots=True)
class TraceResult:
    """Result from a coverage/tracing evaluation step."""

    coverage: float = 0.0
    avg_traces: float = 0.0
    valid_ratio: float = 0.0

    def to_dict(self) -> dict[str, float]:
        """Convert to plain dict."""
        return {
            "coverage": self.coverage,
            "avg_traces": self.avg_traces,
            "valid_ratio": self.valid_ratio,
        }
