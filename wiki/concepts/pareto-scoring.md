---
title: 5-Axis Pareto Scoring
created: 2026-10-21
type: concept
tags: [pareto, scoring, multi-objective, architecture-selection]
sources: []
confidence: medium
state: draft
sources: [raw/analysis/pareto-scoring.md]---
updated: 2026-12-28
---

# 5-Axis Pareto Scoring

## Purpose

Evaluate model candidates across five independent axes and rank them by **Pareto optimality** — the best trade-off between speed, intelligence, memory efficiency, and compute efficiency.

## The Five Axes

| # | Axis | Raw Metric | Direction | Why |
|---|------|-----------|-----------|-----|
| 1 | Training throughput | `throughput_tok_s` | Higher is better | Faster training = faster iteration |
| 2 | Inference throughput | `inference_tok_s` | Higher is better | Faster generation = better UX |
| 3 | Intelligence | `best_val_loss` or `loss` | Lower is better | Better language modeling = more capable |
| 4 | Memory efficiency | `l3_mb` | Lower is better | Less cache pressure = more models per GPU |
| 5 | Compute efficiency | `params` | Lower is better | Fewer params = cheaper training and serving |

## Formula

```
composite = (train_tok_s × infer_tok_s × (1/loss) × (1/l3_mb) × (1/params))^0.2
```

This is the **geometric mean** of the five axes. The geometric mean penalizes models that are strong on some axes but weak on others — a model must be competitive across all five.

## Normalization

Each axis is **log-normalized** to a 0–1 range before computing the geometric mean. This prevents throughput/inference (which span 100–1000x) from dominating loss (which spans only 5–10x).

### Normalization bounds (from full grid, 222 experiments)

| Axis | Min (worst) | Max (best) | Log range |
|------|-----------|-----------|-----------|
| train_tok_s | 271 | 186,000 | 686× |
| infer_tok_s | 0.3 | 272 | 906× |
| 1/val_loss | 1.17 | 10,000 | 8,500× |
| 1/train_loss | 0.082 | 0.500 | 6× |
| 1/l3_mb | 0.007 | 0.143 | 20× |
| 1/params | 2.7e-8 | 4.8e-7 | 17× |

### Log-normalization function

```python
def log_normalize(value, low, high):
    """Map value from [low, high] to [0, 1] using log10."""
    if value <= low: return 0.0
    if value >= high: return 1.0
    log_low = log10(low)
    log_high = log10(high)
    return (log10(value) - log_low) / (log_high - log_low)
```

### Why log, not linear?

Linear normalization would squash the narrow-range axes (loss: 5–10x) to near-zero contribution when the wide-range axes (throughput: 686×) span the full 0–1 range. Log compression gives all axes comparable influence on the final score.

## Collapse Detection

**Critical:** A model that has not learned anything will appear attractive if it has low parameter count or high throughput, because its loss is technically "low" (high 1/loss) relative to the worst models.

The scoring system detects collapsed models using a threshold on validation loss:

- **best_val_loss > 0.1**: Model is collapsed (not learning). Gets a 90% penalty on final score.
- **Training loss > 15**: For batches without validation loss, models with loss > 15 are collapsed.

This prevents collapsed models from ranking at the top of the Pareto frontier.

## Temporal Stability

Raw per-step metrics oscillate at logging intervals. To get stable scores:

1. **Use step-averaging**: Average over the last N logged steps (default N=10, = last 1000 training steps)
2. **Flag**: `--use-step-metrics` in `select_fastest.py`
3. **Window**: `--step-window N` to adjust the averaging window

Step-averaging is critical for models with >500 steps where loss oscillates by ±0.3 normalized loss between logged snapshots.

## Usage

```bash
# Quick report (final snapshot values)
uv run tinylab/bench/select_fastest.py --report --input bench/output/20261020_233415/grid_metrics.jsonl

# Stable report (averaged last 10 steps)
uv run tinylab/bench/select_fastest.py --report --input bench/output/20261021_032831/grid_metrics.jsonl --use-step-metrics

# Select top 10 for re-training
uv run tinylab/bench/select_fastest.py --top 10 --output bench/output/fastest10.yaml
```

## Interpretation

- **Score 0.9–1.0**: Excellent Pareto performer (strong across all axes)
- **Score 0.7–0.9**: Good, but one or more axes are weak
- **Score 0.5–0.7**: Mediocre — dominated by better models
- **Score <0.5**: Poor — significant weakness on at least one axis
- **Score <0.1**: Likely collapsed or severely deficient

## Examples (1B token batch, corrected scoring)

| Rank | Model | Score | Train TP | Val Loss | L3 | Params |
|------|-------|-------|---------|----------|-----|--------|
| 1 | simcot lr=0.0001 | 0.815 | 499k | 0.0002 | 22MB | 5.8M |
| 2 | simcot base | 0.805 | 497k | 0.0004 | 22MB | 5.8M |
| 3 | simcot lr=0.0005 | 0.792 | 495k | 0.0007 | 22MB | 5.8M |
| 4 | lotus lr=0.001 | 0.762 | 418k | 0.0006 | 27MB | 7.0M |
| 5 | simcot lr=0.001 | 0.730 | 496k | 0.0074 | 22MB | 5.8M |
| 6 | codi lr=0.0001 | 0.729 | 581k | 0.0001 | 36MB | 9.5M |
| 7 | codi base | 0.723 | 401k | 0.0002 | 36MB | 9.5M |
| 8 | codi lr=0.0005 | 0.687 | 470k | 0.0013 | 36MB | 9.5M |
| 9 | codi lr=0.001 | 0.681 | 400k | 0.0018 | 36MB | 9.5M |
| 10 | **v0 coconut** seq_len=512 | **0.008** | 628k | **0.8555** | 10MB | 2.6M |

**Key insight**: Simcot dominates the Pareto frontier. The v0 coconut seq_len=512 is correctly identified as collapsed (val_loss=0.86, score penalized by 90%).

## Design History

- **v1 (original)**: `train_tok_s × 1/val_loss × gen_tok_s` (3-axis geometric mean)
- **v2**: `sqrt(train_tok_s × inference_tok_s)` (2-axis, name not updated)
- **v3 (current)**: Pareto Pareto with log normalization, step-averaging, and collapse detection

## See Also

- [[architecture-search-methodology]]
- [[cpu-training-throughput-optimization]]
- [[cpu-native-optimizations]]
