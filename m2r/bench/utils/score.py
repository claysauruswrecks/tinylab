"""Score computation helpers for benchmark utilities."""

from __future__ import annotations

from typing import Union

from ..metric_row_struct import GridMetricRow


def composite_score(e: Union[GridMetricRow, dict]) -> float:
    """Compute composite score from experiment entry.

    Higher is better. Combines throughput and inference speed.
    """
    if isinstance(e, GridMetricRow):
        tp = e.throughput_tok_s or 0
        inf_tp = e.inference_tok_s or 0
    else:
        tp = e.get("throughput_tok_s", 0) or 0
        inf_tp = e.get("inference_tok_s") or 0
    if tp > 0 and inf_tp > 0:
        return tp * inf_tp / (tp + inf_tp)
    return 0.0
