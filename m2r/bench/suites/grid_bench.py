"""Suite 1: Grid benchmark (v0 vs v1).

Runs both models on a grid of (seq_len, batch_size) and logs:
- Forward time (ms)
- Forward+backward time (ms)
- Throughput (tokens/sec)
- Parameter counts
- Loss at each configuration
"""

from __future__ import annotations

from typing import Any

from m2r.bench.suites.suite_results import (
    GridBenchRow,
    GridBenchResult,
)


name: str = "grid_bench"
description: str = "Grid benchmark comparing v0 vs v1 across seq_len x batch_size configurations"


def run(config: dict[str, Any] | None = None) -> GridBenchResult:
    """Run the grid benchmark and return CSV rows."""
    if config is None:
        config = {}

    from m2r.bench.runners.grid_bench import run_grid_bench

    grid_results = run_grid_bench(
        seq_lens=config.get("grid_seq_lens") or [16, 32, 64],
        batch_sizes=config.get("grid_batch_sizes") or [1, 2],
        dry_run=config.get("dry_run", True),
        wandb_project=config.get("wandb_project") if config.get("dry_run") is False else None,
    )
    rows = [GridBenchRow(**row) for row in grid_results]
    return GridBenchResult(rows=rows)
