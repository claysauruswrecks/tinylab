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
| 1/loss | 0.082 | 0.500 | 6× |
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

## Temporal Stability

Raw per-step metrics oscillate at logging intervals. To get stable scores:

1. **Use step-averaging**: Average over the last N logged steps (default N=10, = last 1000 training steps)
2. **Flag**: `--use-step-metrics` in `select_fastest.py`
3. **Window**: `--step-window N` to adjust the averaging window

Step-averaging is critical for models with >500 steps where loss oscillates by ±0.3 normalized loss between logged snapshots.

## Usage

```bash
# Quick report (final snapshot values)
uv run m2r/bench/select_fastest.py --report --input bench/output/20261020_233415/grid_metrics.jsonl

# Stable report (averaged last 10 steps)
uv run m2r/bench/select_fastest.py --report --input bench/output/20261021_032831/grid_metrics.jsonl --use-step-metrics

# Select top 10 for re-training
uv run m2r/bench/select_fastest.py --top 10 --output bench/output/fastest10.yaml
```

## Interpretation

- **Score 0.9–1.0**: Excellent Pareto performer (strong across all axes)
- **Score 0.7–0.9**: Good, but one or more axes are weak
- **Score 0.5–0.7**: Mediocre — dominated by better models
- **Score <0.5**: Poor — significant weakness on at least one axis

## Examples (1B token batch, step-averaged)

| Rank | Model | Score | Train TP | Loss | L3 | Params |
|------|-------|-------|---------|------|-----|--------|
| 1 | v0 coconut seq_len=512 | 0.0095 | 628k | 0.54 | 10MB | 2.6M |
| 2 | simcot lr=0.001 | 0.0083 | 496k | 0.28 | 22MB | 5.8M |
| 6 | lotus lr=0.001 | 0.0080 | 419k | 0.24 | 27MB | 7.0M |
| 7 | codi base | 0.0073 | 401k | 0.31 | 36MB | 9.5M |

**Key insight**: v0 coconut wins despite worse loss (0.54 vs 0.24 for lotus) because it is **3× faster in training**, **3× smaller**, and uses **3× less L3 cache**. The geometric mean of its five axes beats all competitors.

## Design History

- **v1 (original)**: `train_tok_s × 1/val_loss × gen_tok_s` (3-axis geometric mean)
- **v2**: `sqrt(train_tok_s × inference_tok_s)` (2-axis, name not updated)
- **v3 (current)**: 5-axis Pareto with log normalization and step-averaging
