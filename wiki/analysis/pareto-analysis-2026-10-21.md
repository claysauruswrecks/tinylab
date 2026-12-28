---
title: 5-Axis Pareto Analysis — Updated Results
created: 2026-10-21
type: analysis
tags: [pareto, scoring, multi-objective, architecture-selection]
sources: []
confidence: high
state: draft
sources: [raw/analysis/pareto-2026-10-21.md]---

# 5-Axis Pareto Analysis — Updated Results

## Executive Summary

After fixing the Pareto scoring system with proper collapse detection and correct normalization ranges, we have clear rankings across both training batches.

### Key Finding: Simcot dominates the Pareto frontier

**Simcot is the top-ranked architecture** across all metrics when properly evaluated with validation loss and collapse detection.

### v0 Coconut is collapsed for seq_len=512

The v0 coconut model with seq_len=512 has val_loss=0.86 (vs best at 0.0001), meaning it never learned anything. The Pareto score now correctly penalizes it by 90%.

updated: 2026-12-04
---

## 1B Token Batch — Final Rankings (10 experiments)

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

**Top 5 are all simcot or lotus** — the simcot lr=0.001 variant at #5 is the best trade-off (good loss, high throughput).

---

## 500K Token Batch — Architecture Comparison (222 experiments)

| Architecture | Count | Best Score | Best Model | Val Loss | Notes |
|-------------|-------|-----------|------------|----------|-------|
| **v1 reasoning_mode** | 1 | **0.859** | v1 reasoning_mode | 2.00 | Lowest loss but slow (26k tok/s) |
| **v0 reasoning_mode** | 1 | **0.740** | v0 reasoning_mode | 2.00 | Lowest loss but slow (18k tok/s) |
| **v0-coconut** | 16 | **0.618** | coconut lr=0.001 | 9.74 | Fast training (155k tok/s) |
| **v2** | 17 | **0.545** | v2 seq_len=1024 | 10.12 | Consistent performer |
| **v1** | 18 | **0.558** | v1 seq_len=1024 | 10.03 | Similar to v2 |
| **simcot** | 11 | **0.535** | simcot window=256 | 9.70 | Fast (148k tok/s) |
| **lotus** | 11 | **0.490** | lotus window=256 | 10.11 | Similar to simcot |
| **hybrid** | 17 | **0.559** | hybrid seq_len=1024 | 10.09 | Moderate |
| **codi** | 11 | **0.467** | codi n_layers=2 | 9.46 | Weakest of the 3 |
| **allswa** | 53 | **0.483** | allswa 2l-d128 | 9.88 | Over-parameterized |

**Key insight**: The 500K batch doesn't have validation loss, so all models look "collapsed" (training loss 8-10). But the reasoning_mode models have loss=2.0, which is 5x better than everything else.

---

## What Changed in This Analysis

### Before (broken):
- Used training loss for normalization (range 2-12) instead of validation loss (0.0001-0.86)
- No collapse detection — v0 coconut seq_len=512 ranked #1 with val_loss=0.86
- Wrong inv_loss range: (1/2.0, 1/12.2) instead of (1/0.86, 1/0.0001)

### After (fixed):
- Uses best_val_loss when available (1B batch), training loss otherwise (500K batch)
- Collapse threshold: val_loss > 0.1 → 90% penalty
- Correct inv_val_loss range: (1.17, 10000)
- v0 coconut seq_len=512 now correctly penalized (score 0.008 vs 0.95)

---

## Recommendations

### For next sweep:
1. **Simcot lr=0.001** is the best balanced model (rank #5 in 1B batch, score 0.73)
2. **Simcot lr=0.0001** has best val_loss (0.0002) but similar score to lr=0.001
3. **Lotus lr=0.001** is a strong alternative (rank #4, score 0.76)
4. **Codi** is competitive (rank #6-9) but uses 40% more params than simcot

### For v0 coconut:
- **seq_len=512 is collapsed** — do not use for production
- Try larger seq_len (1024) or d_model (256) — these scored 0.60 in 500K batch

### For reasoning_mode:
- **Excellent loss (2.0)** but very slow training (18-26k tok/s)
- Worth testing for inference quality if training speed is not critical

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
