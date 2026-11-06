"""Extract per-step metrics from grid_run.log files.

Parses the per-step output logged by loop.py and computes
averaged metrics over the last N steps for each experiment.
This smooths out the oscillation that occurs at logging intervals.

Usage::

    from tinylab.bench.utils.step_metrics import parse_log, averaged_loss

    entries = parse_log("bench/output/20261020_233415/grid_run.log")
    # entries: dict[run_slug, {"loss": [...], "throughput": [...], ...}]

    avg = averaged_loss(entries["v0-d_model128-n_layers1-window64-seq_len4096-lr0.0003-warmup2000"])
    # avg = {"loss": 0.85, "throughput": 15000.0}
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any


def parse_log(path: str, window: int = 10) -> dict[str, dict[str, list[float]]]:
    """Parse grid_run.log and return per-step metrics grouped by run slug.

    Args:
        path: Path to grid_run.log.
        window: Number of final logged steps to average (default 10).

    Returns:
        Dict mapping run_slug to a dict with keys:
        - "steps": list of (step_num, raw_loss, norm_loss, throughput) tuples
        - "avg_loss": average normalized loss over last `window` steps
        - "avg_throughput": average throughput over last `window` steps
        - "final_loss": normalized loss at the very last step
        - "final_throughput": throughput at the very last step
    """
    p = Path(path)
    if not p.exists():
        print(f"WARNING: Log file not found: {p}")
        return {}

    content = p.read_text()
    return _parse_content(content, window)


def _parse_content(content: str, window: int) -> dict[str, dict[str, Any]]:
    """Parse log content into per-run metric dicts."""
    # Split by experiment boundaries
    parts = re.split(r"EXPERIMENT:\s+", content)
    results: dict[str, dict[str, Any]] = {}

    for part in parts[1:]:  # skip first empty part
        exp_name = part.split("\n")[0].strip()
        run_slug = exp_name

        # Extract all step lines:
        # Step N | Loss X.XXXX (Y.YY norm) | LR ... | Toks ... | Z tok/s | Gnorm ... | Elapsed ...
        step_pattern = re.compile(
            r"Step\s+(\d+)\s+\|\s+Loss\s+([\d.]+)\s+\(([\d.]+)\s+norm\)"
            r"\s+\|\s+LR\s+([\d.eE+-]+)"
            r"\s+\|\s+Toks\s+([\d,]+)"
            r"\s+\|\s+([\d.]+)\s+tok/s"
        )

        matches = step_pattern.findall(part)
        if matches:
            steps = [
                (int(s), float(r), float(n), float(tp))
                for s, r, n, _, _, tp in matches
            ]
        else:
            # Try a simpler pattern without throughput
            step_pattern_simple = re.compile(
                r"Step\s+(\d+)\s+\|\s+Loss\s+([\d.]+)\s+\(([\d.]+)\s+norm\)"
            )
            simple_matches = step_pattern_simple.findall(part)
            steps = [(int(s), float(r), float(n), 0.0) for s, r, n in simple_matches]

        if not steps:
            continue

        # Compute averages over last N steps
        n = len(steps)
        last_n = steps[-window:] if n >= window else steps

        avg_loss = sum(s[2] for s in last_n) / len(last_n)
        avg_throughput = sum(s[3] for s in last_n) / len(last_n) if last_n else 0.0

        results[run_slug] = {
            "steps": steps,
            "avg_loss": avg_loss,
            "avg_throughput": avg_throughput,
            "final_loss": steps[-1][2],
            "final_throughput": steps[-1][3],
            "n_steps": n,
        }

    return results


def averaged_loss(steps_data: dict[str, Any]) -> float:
    """Return the averaged normalized loss from parsed step data.

    Args:
        steps_data: Dict from parse_log for a single run.

    Returns:
        Average normalized loss over the last N logged steps.
    """
    return steps_data.get("avg_loss", 0.0)


def averaged_throughput(steps_data: dict[str, Any]) -> float:
    """Return the averaged throughput from parsed step data.

    Args:
        steps_data: Dict from parse_log for a single run.

    Returns:
        Average throughput (tok/s) over the last N logged steps.
    """
    return steps_data.get("avg_throughput", 0.0)
