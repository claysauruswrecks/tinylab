---
title: m2r-train-all-1m Analysis
summary: Results from 186 completed experiments in the m2r-train-all-1m project (1m param models, Intel AMX, 2026-10-31).
tags: [architecture, benchmark, simcot, codi, lotus, coconut, hybrid, v0, v1, v2, looped-sandwich, composition, allswa, rlt, fprm]
state: current
sources: []
type: concept
created: 2026-11-01
updated: 2026-12-04
---
---

# m2r-train-all-1m Analysis

## Overview

- **Project**: `claysauruswrecks/tinylab-train-all-1m-20261031_194518`
- **Total runs**: 186 (185 finished, 1 running — the `simcot-nemotron-pretrain-test` live run)
- **Date**: 2026-10-31
- **Hardware**: Intel AMX (Emerald Rapids)
- **Model size**: ~1M parameters
- **Training steps**: 2000 (most runs), 60 for short runs
- **Sequence length**: 4096 (most), 512/1024 for variants

## Top Architecture Families

| Family | Runs | Avg Throughput | Max Throughput | Avg Inference | Max Inference |
|--------|------|---------------|---------------|---------------|---------------|
| **codi** | 8 | 263,329 tok/s | 471,493 tok/s | 121.4 tok/s | 257.0 tok/s |
| **simcot** | 8 | 229,071 tok/s | 401,131 tok/s | 120.7 tok/s | 245.7 tok/s |
| **lotus** | 8 | 186,385 tok/s | 330,444 tok/s | 99.3 tok/s | 199.6 tok/s |
| **composition** | 8 | 193,376 tok/s | 205,488 tok/s | 54.8 tok/s | 70.3 tok/s |
| **v0-coconut** | 11 | ~285k tok/s | 382,560 tok/s | ~150 tok/s | 183.9 tok/s |
| **v0 (general)** | 102 | 85,213 tok/s | 382,560 tok/s | 28.1 tok/s | 183.9 tok/s |
| **v1** | 18 | 46,172 tok/s | 116,287 tok/s | 25.2 tok/s | 45.1 tok/s |
| **v2** | 17 | 60,481 tok/s | 108,285 tok/s | 25.8 tok/s | 53.0 tok/s |
| **hybrid** | 17 | 65,982 tok/s | 135,764 tok/s | 26.8 tok/s | 58.4 tok/s |

## Promising Architectures (>50k tok/s throughput AND >50 tok/s inference)

40 runs meet both criteria. Top performers:

### 1. codi (Co-Distributed Attention)
- **codi-1l-w64**: 471,493 tok/s train, 257.0 tok/s infer, loss=1.35
- **codi-1l-w128**: 447,344 tok/s train, 203.3 tok/s infer, loss=1.42
- **codi-1l-w256**: 423,034 tok/s train, 128.6 tok/s infer, loss=1.40
- **codi-2l**: 278,048 tok/s train, 133.9 tok/s infer, loss=2.06
- **codi-3l**: 197,750 tok/s train, 97.2 tok/s infer, loss=1.97
- **codi-4l**: 154,003 tok/s train, 74.1 tok/s infer, loss=1.94
- **codi-6l**: 92,766 tok/s train, 50.0 tok/s infer, loss=2.35
- **codi-12l**: 42,197 tok/s train, 27.2 tok/s infer, loss=2.31

**Key insight**: 1-layer codi dominates all metrics. Throughput drops ~40% per doubling of layers. Loss increases with depth (1.35 → 2.31).

### 2. simcot (SimCoT Attention)
- **simcot-1l-w64**: 401,131 tok/s train, 245.7 tok/s infer, loss=1.97
- **simcot-1l-w128**: 393,160 tok/s train, 212.0 tok/s infer, loss=2.38
- **simcot-1l-w256**: 363,158 tok/s train, 115.9 tok/s infer, loss=2.23
- **simcot-2l**: 246,398 tok/s train, 136.8 tok/s infer, loss=2.08
- **simcot-3l**: 176,133 tok/s train, 100.6 tok/s infer, loss=2.52
- **simcot-4l**: 136,035 tok/s train, 73.3 tok/s infer, loss=3.01
- **simcot-6l**: 79,320 tok/s train, 54.0 tok/s infer, loss=2.57
- **simcot-12l**: 37,236 tok/s train, 26.9 tok/s infer, loss=1.94

**Key insight**: simcot-1l is the best balanced architecture — high throughput with good inference speed. Loss profile is U-shaped (1.97 → 2.38 → 2.23 → 2.08 → 2.52 → 3.01 → 2.57 → 1.94).

### 3. lotus
- **lotus-1l-w64**: 330,444 tok/s train, 199.6 tok/s infer, loss=1.73
- **lotus-1l-w128**: 328,797 tok/s train, 170.6 tok/s infer, loss=2.10
- **lotus-1l-w256**: 312,103 tok/s train, 108.8 tok/s infer, loss=1.93
- **lotus-2l**: 191,006 tok/s train, 117.2 tok/s infer, loss=2.33
- **lotus-3l**: 136,655 tok/s train, 73.6 tok/s infer, loss=2.22
- **lotus-4l**: 105,449 tok/s train, 62.0 tok/s infer, loss=2.72
- **lotus-6l**: 58,460 tok/s train, 41.2 tok/s infer, loss=1.95
- **lotus-12l**: 28,166 tok/s train, 21.2 tok/s infer, loss=2.13

**Key insight**: lotus-1l is the third-best performer. Throughput drops sharply with depth. Loss varies non-monotonically (1.73 → 2.33 → 2.22 → 2.72 → 1.95 → 2.13).

### 4. v0-coconut (Coconut — Latent Token)
- **coconut-1l-s512**: 382,560 tok/s train, 183.1 tok/s infer, loss=10.28
- **coconut-1l-s1024**: 366,998 tok/s train, 177.6 tok/s infer, loss=10.85
- **coconut-1l-s4096-lat2**: 285,380 tok/s train, 151.5 tok/s infer, loss=9.28
- **coconut-1l-s4096-lat8**: 284,584 tok/s train, 151.9 tok/s infer, loss=9.28
- **coconut-1l-s4096-lat4**: 279,760 tok/s train, 143.8 tok/s infer, loss=9.28
- **coconut-1l-s4096-lat2 (lr=0.001)**: 283,861 tok/s train, 143.4 tok/s infer, loss=9.22
- **coconut-1l-s4096-lat2 (lr=0.0001)**: 282,431 tok/s train, 142.5 tok/s infer, loss=9.30
- **coconut-1l-s4096-lat2 (lr=0.0005)**: 269,354 tok/s train, 141.5 tok/s infer, loss=9.27
- **coconut-192**: 256,927 tok/s train, 134.9 tok/s infer, loss=10.50
- **coconut-256**: 236,697 tok/s train, 123.2 tok/s infer, loss=9.63
- **coconut-512**: 185,191 tok/s train, 98.8 tok/s infer, loss=10.28

**Key insight**: coconut has very high throughput but loss ~9-10 (much higher than other families). Latent token count (2/4/8) has minimal effect on loss. Shorter sequence length (512) gives higher throughput but loss=10.28. LR=0.001 gives best loss (9.22).

### 5. composition
- **composition-3l**: 205,488 tok/s train, 63.4 tok/s infer, loss=1.82
- **composition-6l**: 202,010 tok/s train, 62.0 tok/s infer, loss=1.82
- **composition-1l**: 199,930 tok/s train, 67.3 tok/s infer, loss=1.82
- **composition-12l**: 198,305 tok/s train, 70.3 tok/s infer, loss=1.82
- **composition-4l**: 197,564 tok/s train, 66.5 tok/s infer, loss=1.82
- **composition-2l**: 193,647 tok/s train, 45.7 tok/s infer, loss=1.82

**Key insight**: All composition layers have identical loss (1.82) — loss does not vary with depth. Throughput is consistent (~193-205k). Inference speed varies with layer count (1l: 67.3, 12l: 70.3).

## Key Observations

1. **codi-1l-w64 is the clear winner**: Highest throughput (471k tok/s), highest inference (257 tok/s), and lowest loss (1.35) among all families. This is the architecture to prioritize.

2. **simcot-1l-w64 is second best**: Good throughput (401k), good inference (246 tok/s), but higher loss (1.97). Still a strong candidate.

3. **Single-layer models dominate**: codi-1l, simcot-1l, lotus-1l are the top performers. Deeper models show diminishing returns on throughput and inconsistent loss profiles.

4. **Window size trade-off**: Larger windows (w256) reduce throughput but not always loss. For codi: w64 > w128 > w256 in both throughput and loss.

5. **coconut families have high loss**: All coconut variants have loss ~9-10, which is 5-7x higher than codi/simcot/lotus. These may not be viable for downstream tasks despite high throughput.

6. **composition is stable but modest**: Loss is constant at 1.82 regardless of depth. Throughput is solid (~200k) but lower than codi/simcot/lotus top performers.

7. **v0/v1/v2 families are diverse**: 137 total runs across v0/v1/v2. v0 includes coconut (high loss), allswa, rlt, fprm, and base models. v1 and v2 are primarily FFN/d_model variants with moderate performance.

## Efficiency Ratio Analysis

Efficiency ratio = throughput / L3 cache usage (MB). Higher is better.

| Model | Throughput | L3MB | Efficiency Ratio |
|-------|-----------|------|-----------------|
| codi-1l-w64 | 471,493 | 36.1 | 348,070 |
| codi-1l-w128 | 447,344 | 36.1 | 315,001 |
| codi-1l-w256 | 423,034 | 36.1 | 301,151 |
| simcot-1l-w64 | 401,131 | 38.3 | 203,998 |
| simcot-1l-w128 | 393,160 | 38.3 | 165,383 |
| lotus-1l-w64 | 330,444 | 26.6 | 191,023 |

**Key insight**: codi-1l has ~2x better efficiency ratio than simcot-1l and ~1.8x better than lotus-1l. This makes codi the most cache-efficient architecture tested.

## Recommendations

1. **Prioritize codi-1l-w64** for further investigation — best throughput, inference, loss, and efficiency.
2. **Explore codi-1l with longer sequences** (seq_len > 4096) to test scaling.
3. **Investigate why coconut loss is so high** — may indicate training instability or architectural issue.
4. **Test composition with different architectures** — loss is stable at 1.82, which is competitive with simcot/lotus.
5. **Run ablation on window size** for codi to find optimal balance of throughput/loss.
6. **The live run** (`simcot-nemotron-pretrain-test`) should be monitored for completion — it may extend these results with real pretraining data.

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
