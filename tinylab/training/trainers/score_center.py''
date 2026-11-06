"""ScoreCenter (running mean/std via EMA).

Extracted from tinylab.data.reasoning as part of the training module refactor.
"""

from __future__ import annotations

import math


class ScoreCenter:
    """Running mean and standard deviation tracker using EMA.

    Attributes:
        decay: EMA decay factor (0, 1].
        eps: Small constant for numerical stability.
    """

    def __init__(self, decay: float = 0.99, eps: float = 1e-8) -> None:
        self.decay = decay
        self.eps = eps
        self._mean: float = 0.0
        self._var: float = 0.0
        self._count: int = 0

    @property
    def mean(self) -> float:
        """Current running mean."""
        return self._mean

    @property
    def std(self) -> float:
        """Current running standard deviation."""
        return math.sqrt(self._var) if self._var > 0 else self.eps

    @property
    def count(self) -> int:
        """Number of values observed."""
        return self._count

    def update(self, value: float) -> float:
        """Add a single value and return standardized score."""
        if self._count == 0:
            self._mean = value
            self._var = 0.0
            self._count = 1
            return 0.0

        prev_mean = self._mean
        prev_var = self._var
        self._mean = self.decay * prev_mean + (1 - self.decay) * value
        self._var = self.decay * prev_var + (1 - self.decay) * (value - prev_mean) ** 2
        self._count += 1

        denom = math.sqrt(prev_var) if prev_var > 0 else self.eps
        return (value - prev_mean) / (denom + self.eps)

    def update_batch(self, values: list[float]) -> list[float]:
        """Add a batch of values, return standardized scores."""
        return [self.update(v) for v in values]

    def reset(self) -> None:
        """Clear all state."""
        self._mean = 0.0
        self._var = 0.0
        self._count = 0
