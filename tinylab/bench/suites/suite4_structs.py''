"""Typed result structs for benchmark suites."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class Suite4Result:
    """Result from a single model architecture smoke test.

    Used by model_architecture.py and suite4_smoke.py.
    """

    losses: list[float]
    avg_loss: float | None = None
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        """Convert to dict for CSV/W&B export."""
        d: dict[str, Any] = {"losses": self.losses, "avg_loss": self.avg_loss}
        if self.error is not None:
            d["error"] = self.error
        return d

    def get(self, key: str, default: Any = None) -> Any:
        """Dict-like access for backward compatibility with grid.py."""
        if key == "avg_loss":
            return self.avg_loss
        if key == "error":
            return self.error
        if key == "losses":
            return self.losses
        return default
