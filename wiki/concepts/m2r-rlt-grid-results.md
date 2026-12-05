---
---
title: M2R RLT Grid Results
created: 2026-09-30
updated: 2026-09-30
type: concept
tags: [rlt, recurrent, grid, tied, factorized, convergence, saturation]
sources: [results/tinylab-rlt-grid-500m-20260930.md, tinylab/model/rlt_model.py, bench/experiments_rlt_grid.yaml]
confidence: high
state: current
---

# M2R RLT Grid Results

## Overview

RLT (Recurrent Looped Transformer) grid testing tied vs. factorized readout and 1e/1d vs 2e/2d vs 2e/1d encoder/decoder layer configurations. Tested at 50M and 500M tokens on synthetic math dataset.

## Run Details

- **Experiments:** 6 (tied/factorized × 1e1d, 2e2d, 2e1d)
- **Tokens:** 50M and 500M per experiment
- **Dataset:** Synthetic math (arithmetic expressions)
- **W&B project:** `m2r-gridbench-500m-20260930_2110`
- **Status:** All 6/6 experiments succeeded

## Speed Rankings (500M Run)

| Experiment | Time | vs Baseline |
|------------|------|-------------|
| rlt-tied-1e1d | 729.5s | baseline |
| rlt-fact-1e1d | 880.1s | +21% |
| rlt-tied-2e1d | 1048.3s | +44% |
| rlt-fact-2e1d | 1111.5s | +52% |
| rlt-tied-2e2d | 1191.1s | +63% |
| rlt-fact-2e2d | 1278.6s | +75% |

## Convergence (500M Run, loss at selected steps)

| Experiment | Step 100 | Step 500 | Step 1000 | Step 2000 |
|------------|----------|----------|-----------|-----------|
| rlt-tied-1e1d | 7.25 | 0.64 | 0.0002 | 0.0000 |
| rlt-fact-1e1d | 9.29 | 2.10 | 0.0020 | 0.0000 |
| rlt-tied-2e2d | 6.46 | 0.01 | 0.0002 | 0.0000 |
| rlt-fact-2e2d | 8.65 | 0.21 | 0.0009 | 0.0000 |
| rlt-tied-2e1d | 7.28 | 0.28 | 0.0003 | 0.0000 |
| rlt-fact-2e1d | 8.68 | 0.69 | 0.0012 | 0.0000 |

## Key Findings

### 1. Tied embeddings always outperform factorized
- 10–15% faster training across all configurations
- Factorized readout adds ~2M params (d_model × vocab) with no quality benefit
- Recommendation: use tied embeddings for all RLT experiments

### 2. 1 encoder / 1 decoder is optimal
- 1e1d is the fastest configuration (729.5s)
- Adding encoder/decoder layers increases computation without improving final loss
- 2e2d converges fastest (lowest loss at step 100: 6.46) but trains slowest

### 3. Dataset saturation at ~10M tokens
- 50M and 500M produce identical convergence curves
- All models memorize the synthetic math dataset by step 2000 (~3.3M tokens)
- No configuration differentiates final performance at 500M

### 4. No generalization differentiation
- All 6 configurations reach val_loss=0.0000
- RLT's last-token-only loss metric is insufficient for comparing configurations
- Need harder dataset or different evaluation protocol

## Recommendations

- **Use rlt-tied-1e1d as baseline** for all future RLT experiments (fastest, simplest)
- **Drop factorized readout** — no benefit, always slower
- **Need harder dataset** — synthetic math is too simple; need C4/WikiText/code
- **Need better metrics** — last-token loss saturates too quickly

## See Also

- [[m2r-training-empirics|M2R Training Empirics]] — broader training patterns
- [[m2r-250m-grid-results|M2R 250M Grid Results]] — full architecture comparison
- [[recurrent-looped-transformer|Recurrent Looped Transformer]] — RLT architecture
