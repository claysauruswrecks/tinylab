"""Metrics JSON writing for M2R training.

Contains ``_write_metrics()`` that serializes training results to
machine-readable JSON for grid aggregation by ``select_fastest.py``.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path


def _write_metrics(metrics: dict, metrics_dir: Path) -> None:
    """Write training metrics to a JSON file.

    Parameters
    ----------
    metrics : dict
        Metrics dict with keys: run_slug, total_tokens, total_steps,
        elapsed_seconds, throughput_tok_per_sec, avg_loss, params,
        l3_bytes, l3_mib, efficiency.
    metrics_dir : Path
        Directory to write the JSON file into.
    """
    metrics_dir.mkdir(parents=True, exist_ok=True)
    metrics_path = metrics_dir / f"metrics-{metrics['run_slug']}.json"
    with open(metrics_path, "w") as _f:
        json.dump(metrics, _f, indent=2)
    print(f"Metrics written: {metrics_path}")
