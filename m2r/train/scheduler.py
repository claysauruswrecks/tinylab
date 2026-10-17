"""Scaling-law alpha tracking and LR scheduling.

Contains ``compute_alpha()`` for power-law scaling exponent estimation
and ``CosineWarmupScheduler`` for cosine-decay learning rate with
linear warmup.
"""
from __future__ import annotations

import math


def compute_alpha(history: list[tuple[int, float]], window: int = 50) -> float | None:
    """Compute scaling exponent alpha from recent (tokens_seen, loss) pairs.

    Fits ``loss = A * compute^(-alpha)`` via log-log linear regression:
        log(loss) = log(A) - alpha * log(compute)
    alpha = -slope.

    Args:
        history: List of (tokens_seen, loss) tuples accumulated during training.
        window: Number of recent points to use for the fit.

    Returns:
        alpha exponent, or None if not enough data.
    """
    if len(history) < min(window, 10):
        return None

    # Take the most recent `window` points
    recent = history[-window:]
    xs = [float(h[0]) for h in recent]  # compute (tokens)
    ys = [float(h[1]) for h in recent]  # loss

    # Filter out zero/negative values (can happen during warmup)
    valid = [(x, y) for x, y in zip(xs, ys) if x > 0 and y > 0]
    if len(valid) < 5:
        return None

    xs_valid, ys_valid = zip(*valid)
    log_x = [math.log(x) for x in xs_valid]
    log_y = [math.log(y) for y in ys_valid]

    n = len(log_x)
    sum_x = sum(log_x)
    sum_y = sum(log_y)
    sum_xy = sum(a * b for a, b in zip(log_x, log_y))
    sum_x2 = sum(a * a for a in log_x)

    denom = n * sum_x2 - sum_x * sum_x
    if abs(denom) < 1e-15:
        return None

    slope = (n * sum_xy - sum_x * sum_y) / denom
    alpha = -slope  # loss = A * compute^(-alpha) => alpha = -slope
    return alpha


class CosineWarmupScheduler:
    """Cosine decay with linear warmup."""

    def __init__(self, warmup_steps: int, total_steps: int, base_lr: float):
        self.warmup_steps = warmup_steps
        self.total_steps = total_steps
        self.base_lr = base_lr

    def get_lr(self, step: int) -> float:
        if step < self.warmup_steps:
            return self.base_lr * (step + 1) / self.warmup_steps
        progress = (step - self.warmup_steps) / max(
            self.total_steps - self.warmup_steps, 1
        )
        return self.base_lr * 0.5 * (1 + math.cos(math.pi * progress))
