"""Typed struct for elicitation trace quality summary.

Used by ``elicitation/filter.py`` to replace bare ``dict[str, Any]``
for trace quality summaries.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True, slots=True)
class QualitySummary:
    """Summary statistics for trace quality.

    Attributes:
        count: Number of traces analyzed.
        mean_score: Mean quality score across all traces.
        min_score: Minimum quality score.
        max_score: Maximum quality score.
        avg_length: Average output text length (characters).
        avg_diversity: Average vocabulary diversity score.
    """

    count: int = 0
    mean_score: float = 0.0
    min_score: float = 0.0
    max_score: float = 0.0
    avg_length: float = 0.0
    avg_diversity: float = 0.0

    def get(self, key: str, default: Any = None) -> Any:
        """Attribute-like access for backward compatibility."""
        return getattr(self, key, default)

    def to_dict(self) -> dict[str, Any]:
        """Serialize to dict for JSON export."""
        return {k: getattr(self, k) for k in self.__slots__}  # type: ignore[misc]
