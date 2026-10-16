"""Score computation helpers for benchmark utilities."""

from __future__ import annotations


def composite_score(e: dict) -> float:
    """Compute composite score from experiment entry.

    Higher is better. Combines throughput and inference speed.
    """
    tp = e.get("throughput_tok_s", 0) or 0
    inf_tp = e.get("inference_tok_s") or 0
    if tp > 0 and inf_tp > 0:
        return tp * inf_tp / (tp + inf_tp)
    return 0.0
