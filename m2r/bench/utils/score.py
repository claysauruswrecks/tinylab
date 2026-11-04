"""Score computation helpers for benchmark utilities.

Implements the 6-axis Pareto scoring system:
    composite = (train_tok_s x infer_tok_s x (1/train_loss) x (1/l3_mb) x (1/params) x (1/tps_lps)) ^ (1/6)

All axes are log-normalized to 0-1 range so that no single axis
dominates due to scale differences. This ensures fair weighting
across throughput (thousands), loss (~2-12), L3 (~7-140 MB),
params (~2M-37M), and TPS/LPS ratio.

Higher score = better Pareto performance.
"""

from __future__ import annotations

import math
from typing import Union

from ..metric_row_struct import GridMetricRow


# Collapse thresholds by data type.
# Using training loss only (not validation loss) for collapse detection.
# - training loss: models with loss > 15 are likely collapsed (500K runs, no val)
_COLLAPSE_TRAIN_LOSS = 15.0


# Ranges for "higher-is-better" metrics (1/x where x is the raw metric).
# Derived from the full grid of 222 experiments.
# Note: using training loss (not validation loss) for collapse detection.
_AXIS_RANGES = {
    "train_tok_s": (271.0, 186000.0),
    "infer_tok_s": (0.3, 272.0),
    # 1/training_loss: training loss ranges 2.0 to 12.2
    # So 1/train_loss ranges from 0.082 to 0.5
    "inv_train_loss": (1.0 / 12.2, 1.0 / 2.0),
    # 1/l3_mb: l3_mb ranges 7 to 140 MB
    "inv_l3_mb": (1.0 / 140.0, 1.0 / 7.0),
    # 1/params: params range 2.1M to 36.7M
    "inv_params": (1.0 / 36700000.0, 1.0 / 2100000.0),
    # 1/tps_lps: tps_lps ranges ~0.1 to ~5000 (higher = more loss reduction per token of compute)
    "inv_tps_lps": (1.0 / 5000.0, 1.0 / 0.1),
}


def _log_normalize(value: float, axis_name: str) -> float:
    """Normalize a value to 0-1 using log scaling.

    Uses log10 to compress wide ranges. A value at the min gets 0.0,
    at the max gets 1.0, and anything in between is log-scaled.

    Args:
        value: Raw metric value.
        axis_name: Name of the axis (must be in _AXIS_RANGES).

    Returns:
        Normalized value in [0.0, 1.0].
    """
    low, high = _AXIS_RANGES[axis_name]
    if high <= low:
        return 0.0
    if value <= low:
        return 0.0
    if value >= high:
        return 1.0
    # Log-scale interpolation
    log_low = math.log10(low) if low > 0 else 0.0
    log_high = math.log10(high)
    log_val = math.log10(max(value, 1e-10))
    return (log_val - log_low) / (log_high - log_low)


def _six_axis_score(e: Union[GridMetricRow, dict]) -> float:
    """Compute the 6-axis Pareto composite score.

    Score = geometric mean of 6 log-normalized axes:
        1. Training throughput (tok/s) -- higher is better
        2. Inference throughput (tok/s) -- higher is better
        3. 1 / train_loss -- higher intelligence (lower loss) is better
        4. 1 / l3_mb -- higher memory efficiency is better
        5. 1 / params -- higher compute efficiency is better
        6. 1 / tps_lps -- higher TPS/LPS ratio is better

    Uses training loss (not validation loss) for collapse detection.

    Collapse detection:
        - If only training loss: models with loss > 15 get 90% penalty

    Args:
        e: GridMetricRow or dict with metric fields.

    Returns:
        Score in [0.0, 1.0]. Higher is better.
    """
    if isinstance(e, GridMetricRow):
        train_tp = e.throughput_tok_s if e.throughput_tok_s is not None else 0
        infer_tp = e.inference_tok_s if e.inference_tok_s is not None else 0
        train_loss = e.loss if e.loss is not None else None
        l3 = e.l3_mb if e.l3_mb is not None else None
        params = e.params if e.params is not None else None
        tps_lps = e.efficiency_ratio if e.efficiency_ratio is not None else None
    else:
        train_tp = e.get("throughput_tok_s") or 0
        infer_tp = e.get("inference_tok_s") or 0
        train_loss = e.get("loss")
        l3 = e.get("l3_mb")
        params = e.get("params")
        tps_lps = e.get("efficiency_ratio")

    # Collapse check: use training loss (not validation loss)
    if train_loss is not None:
        is_collapsed = train_loss > _COLLAPSE_TRAIN_LOSS
        loss_metric = train_loss
        loss_axis = "inv_train_loss"
    else:
        is_collapsed = False
        loss_metric = None
        loss_axis = None

    collapse_penalty = 0.10 if is_collapsed else 1.0

    # Compute inverse metrics (higher is better)
    inv_loss = 1.0 / loss_metric if loss_metric and loss_metric > 0 else 0
    inv_l3 = 1.0 / l3 if l3 and l3 > 0 else 0
    inv_params = 1.0 / params if params and params > 0 else 0
    inv_tps_lps = 1.0 / tps_lps if tps_lps and tps_lps > 0 else 0

    # Log-normalize each axis
    s_train = _log_normalize(train_tp, "train_tok_s")
    s_infer = _log_normalize(infer_tp, "infer_tok_s")
    s_loss = _log_normalize(inv_loss, loss_axis) if loss_axis else 0
    s_l3 = _log_normalize(inv_l3, "inv_l3_mb")
    s_params = _log_normalize(inv_params, "inv_params")
    s_tps_lps = _log_normalize(inv_tps_lps, "inv_tps_lps")

    # Geometric mean of the 6 axes
    # Use log-sum to avoid underflow
    scores = [s_train, s_infer, s_loss, s_l3, s_params, s_tps_lps]
    log_scores = [math.log10(max(s, 1e-10)) for s in scores]
    avg_log = sum(log_scores) / len(log_scores)
    score = 10 ** avg_log

    return score * collapse_penalty


def composite_score(e: Union[GridMetricRow, dict]) -> float:
    """Legacy 2-axis composite score (harmonic mean of throughput x inference).

    Kept for backwards compatibility. New code should use _six_axis_score.

    Returns:
        Harmonic mean of training and inference throughput.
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


def pareto_score(e: Union[GridMetricRow, dict]) -> float:
    """Compute the 6-axis Pareto composite score.

    Score = geometric mean of 6 log-normalized axes:
        1. Training throughput (tok/s) -- higher is better
        2. Inference throughput (tok/s) -- higher is better
        3. 1 / train_loss -- higher intelligence (lower loss) is better
        4. 1 / l3_mb -- higher memory efficiency is better
        5. 1 / params -- higher compute efficiency is better
        6. 1 / tps_lps -- higher TPS/LPS ratio is better

    Uses training loss (not validation loss) for collapse detection.

    Returns:
        Score in [0.0, 1.0]. Higher is better.
    """
    return _six_axis_score(e)
