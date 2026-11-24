#!/usr/bin/env python3
"""Timing utilities for benchmark suites.

Provides a reusable ``bench_timing`` helper that runs warmup iterations
followed by measurement iterations and returns a dict of latency stats.
"""

from __future__ import annotations

import time
from typing import Any, Callable


def bench_timing(
    fn: Callable[[], Any],
    warmup: int = 3,
    iters: int = 10,
    sync_fn: Callable | None = None,
) -> dict[str, float]:
    """Run *fn* for warmup + measurement iterations and return latency stats.

    Parameters
    ----------
    fn:
        Callable with no arguments that performs one iteration.
    warmup:
        Number of warmup iterations to discard.
    iters:
        Number of measurement iterations to keep.
    sync_fn:
        Optional callable to invoke before each timing measurement (e.g.
        ``torch.cuda.synchronize``).

    Returns
    -------
    dict with keys ``mean_ms``, ``min_ms``, ``max_ms``, ``p95_ms``,
    ``total_ms`` — all in milliseconds.
    """
    # Warmup — discard all results
    for _ in range(warmup):
        fn()
        if sync_fn is not None:
            sync_fn()

    # Measurement — collect wall-clock deltas
    times: list[float] = []
    for _ in range(iters):
        t0 = time.perf_counter()
        fn()
        if sync_fn is not None:
            sync_fn()
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)  # ms

    times.sort()
    n = len(times)
    return {
        "mean_ms": sum(times) / n,
        "min_ms": times[0],
        "max_ms": times[-1],
        "p95_ms": times[int(n * 0.95)],
        "total_ms": sum(times),
    }
