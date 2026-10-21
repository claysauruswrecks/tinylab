"""Score computation helpers for benchmark utilities."""

from __future__ import annotations

from typing import Union

from ..metric_row_struct import GridMetricRow


def composite_score(e: Union[GridMetricRow, dict]) -> float:
    """Compute composite score from experiment entry.

    Higher is better. Combines throughput and inference speed using the
    harmonic mean: tp * inf / (tp + inf).  This penalises models that
    train fast but generate slowly (or vice versa), rewarding balanced
    performance on both axes.  Returns 0.0 when either value is missing
    or non-positive.
    """
    if isinstance(e, GridMetricRow):
        tp = e.throughput_tok_s if e.throughput_tok_s is not None else 0
        inf_tp = e.inference_tok_s if e.inference_tok_s is not None else 0
    else:
        tp = e.get("throughput_tok_s") or 0
        inf_tp = e.get("inference_tok_s") or 0
    if tp > 0 and inf_tp > 0:
        return tp * inf_tp / (tp + inf_tp)
    return 0.0
