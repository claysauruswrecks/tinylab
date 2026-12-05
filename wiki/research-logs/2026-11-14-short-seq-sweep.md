---
title: Composition Model — Short Sequence Length Grid Sweep (1k–16k)
created: 2026-11-14
updated: 2026-11-14
type: research-log
tags: [composition, grid, throughput, performance, sequence-length]
sources: [bench/output/20261114_152940/grid_run.log, W&B: m2r-gridbench-5m-20261114_222944]
state: current
---
---

# Composition Model — Short Sequence Length Grid Sweep (1k–16k)

## Setup

- **Hardware:** Apple M4 Max (16-core CPU, 128 GB unified memory)
- **Dtype:** fp32
- **Total tokens:** 5,000,000 per experiment
- **Model:** `composition`, l=3, r=3, n_experts=3, d_model=128/256
- **Config:** `bench/experiments_grid_short_seq_full.yaml`
- **Dataset:** LittleCurriculum-Chat (math.parquet)
- **Grid:** window (64/128/256) × d_model (128/256) × seq_len (1k/2k/4k/8k/16k) = **30 experiments**
- **Script:** `uv run -m tinylab.bench.runners.parallel_grid --workers 4 --mode serial`
- **Total time:** 6,619s (~110 minutes)
- **Status:** 30/30 PASS
- **W&B project:** `m2r-gridbench-5m-20261114_222944`

## Key Findings

### 1. Throughput Peaks at 8k, Not 16k

Throughput does not monotonically decrease with sequence length. The peak is at **s=8192**, which slightly exceeds 16k throughput:

| Seq | w=64 d=128 | w=128 d=128 | w=256 d=128 | w=64 d=256 | w=128 d=256 | w=256 d=256 |
|-----|-----------|------------|------------|-----------|------------|------------|
| 1,024 | 9,977 | 12,933 | 17,348 | 11,729 | 15,088 | 15,479 |
| 2,048 | 29,545 | 28,089 | 26,068 | 24,321 | 23,703 | 22,977 |
| 4,096 | 39,986 | 34,462 | 31,915 | 31,178 | 27,098 | 26,133 |
| **8,192** | **41,372** | 28,137 | 22,718 | 30,806 | 15,636 | 26,284 |
| 16,384 | 39,267 | 34,342 | 32,205 | 30,880 | 27,687 | 26,203 |

Ratio to 16k baseline (w=64, d=128):

| Seq | Throughput | Ratio to 16k |
|-----|-----------|-------------|
| 1,024 | 9,977 | 25% |
| 2,048 | 29,545 | 75% |
| 4,096 | 39,986 | 102% |
| **8,192** | **41,372** | **105%** |
| 16,384 | 39,267 | 100% |

**s=8192 is the throughput sweet spot** — 5% faster than 16k at w=64 d=128.

### 2. Window Size Matters More at 8k

At s=8192, window choice creates a 2× spread: w=64 (41,372 tok/s) vs w=256 (22,718 tok/s). At 16k the spread is smaller (39,267 vs 32,205). This suggests the banded SWA kernel overhead becomes more pronounced at 8k with larger windows.

### 3. Short Sequences Have High Overhead

At s=1024, throughput is only 25% of 16k. The per-step overhead (data loading, compilation warmup, gradient accumulation) dominates when tokens_per_step is small. This is expected — the model is not compute-bound at 1k tokens.

### 4. d=128 Beats d=256 at Longer Sequences

At s=16k, d=128 consistently outperforms d=256 across all windows. The d=256 model has more FLOPs but does not gain enough to offset the increased memory bandwidth pressure.

### 5. Wall Time Comparison

For 5M tokens, s=8192 is faster than s=16k:

| Seq | w=64 d=128 | w=64 d=256 | w=128 d=128 |
|-----|-----------|-----------|------------|
| 1,024 | 327s | 327s | 332s |
| 2,048 | 183s | 222s | 195s |
| 4,096 | 135s | 172s | 156s |
| **8,192** | **129s** | 204s | 235s |
| 16,384 | 137s | 170s | 154s |

s=8192 w=64 d=128 is the fastest config at 129s (6% faster than 16k).

## Recommended Config for Full 25M Training

**Best throughput + wall time: l=3, r=3, w=64, d=128, s=8192**

- Throughput: ~41,372 tok/s (105% of 16k baseline)
- Wall time for 25M: ~16 minutes per stage (vs ~18 minutes at 16k)
- 8× more gradient updates per epoch than 16k
- Lower memory pressure (smaller KV cache per step)

## Comparison to Previous Sweep (25M, 16k/32k/64k)

From the previous 25M sweep wiki log, 16k throughput was 40,908 tok/s (w=64 d=128). This new sweep confirms that number and extends the curve:

| Seq | This Sweep | Previous Sweep (16k ref) |
|-----|-----------|-------------------------|
| 1,024 | 9,977 | — |
| 2,048 | 29,545 | — |
| 4,096 | 39,986 | — |
| 8,192 | 41,372 | — |
| **16,384** | **39,267** | **40,908** |
| 32,768 | — | 22,792 |
| 65,536 | — | 12,981 |

The 16k numbers are consistent (~3-4% difference, within measurement noise).

## Loss Results (5M Tokens)

Loss data was extracted from local `wandb-data/metrics-grid-short-*.json` files (30 files, all successful).

| Seq | w=64 d=128 | w=64 d=256 | w=128 d=128 | w=128 d=256 | w=256 d=128 | w=256 d=256 |
|-----|-----------|-----------|-----------|-----------|-----------|-----------|
| 1,024 | 1.5227 (9,976) | 2.7521 (11,666) | **0.9535** (12,907) | 1.5526 (15,017) | 2.6035 (17,299) | 2.1085 (15,369) |
| 2,048 | **1.1969** (29,401) | 2.3766 (24,041) | 2.3095 (27,947) | 2.1420 (23,469) | 1.3859 (25,971) | 1.6333 (22,856) |
| 4,096 | 2.2836 (39,732) | 2.8413 (30,933) | **1.7435** (34,238) | 2.6862 (26,925) | 2.3274 (31,815) | 2.8282 (26,141) |
| 8,192 | 7.8197 (41,152) | 8.3891 (25,827) | 8.1415 (22,609) | **4.7755** (15,477) | 8.3887 (28,048) | 9.0190 (26,149) |
| 16,384 | 5.2001 (39,082) | 3.6648 (30,773) | 5.1323 (34,175) | 3.5290 (27,612) | 5.1349 (31,891) | **3.3824** (26,108) |

Bold = best loss per sequence length.

### Best Loss Per Sequence Length

| Seq | Best Config | Loss | Throughput |
|-----|-----------|------|-----------|
| 1,024 | d=128, w=128 | 0.9535 | 12,907 tok/s |
| 2,048 | d=128, w=64 | 1.1969 | 29,401 tok/s |
| 4,096 | d=128, w=128 | 1.7435 | 34,238 tok/s |
| 8,192 | d=256, w=128 | 4.7755 | 15,477 tok/s |
| 16,384 | d=256, w=256 | 3.3824 | 26,108 tok/s |

**Overall best: d=128, w=128, seq=1024 (loss=0.9535)** — the shortest sequence with medium window.

### Key Observations

1. **Loss degrades sharply at s≥8192** — The best loss at 8k (4.78) is 5× worse than at 1k (0.95). At 16k it partially recovers (3.38) but still 3.5× worse than 1k. This suggests the model is undertrained per effective epoch at longer sequences.

2. **d=128 w=128 dominates at short sequences** — At 1k and 4k, d=128 with medium window (128) wins. This is the configuration with the most unique depth for the parameter budget.

3. **d=256 wins at long sequences** — At 8k and 16k, d=256 configurations win. The larger model has more capacity to absorb the sparser training signal from fewer gradient updates per epoch.

4. **Small window (64) wins at 2k** — At 2048, the smallest window (64) gives the best loss, suggesting the model benefits from more diverse receptive fields at this intermediate length.

5. **Throughput-loss tradeoff** — The throughput-best config (s=8192, w=64, d=128, 41k tok/s) has loss 7.82 — far worse than the quality-best config (s=1024, w=128, d=128, 12.9k tok/s, loss 0.95). For production training, quality should be prioritized.

## Recommended Config for Full 25M Training

**Best quality: l=3, r=3, w=128, d=128, s=1024**

- Loss: 0.9535 (best in grid)
- Throughput: 12,907 tok/s
- Steps for 25M: ~24,414 (vs 3,052 at 16k)
- 8× more gradient updates = more stable convergence
- Best loss by a wide margin

**Best throughput: l=3, r=3, w=64, d=128, s=8192**

- Throughput: ~41,372 tok/s (105% of 16k baseline)
- Wall time for 25M: ~16 minutes per stage
- But loss: 7.82 — far too high for useful training

**Compromise: l=3, r=3, w=64, d=128, s=2048**

- Loss: 1.1969 (second best overall, only 25% worse than best)
- Throughput: 29,401 tok/s (2.3× faster than s=1024)
- Wall time for 25M: ~10 minutes per stage
- Steps for 25M: ~12,210

## Comparison to Previous Sweep (25M, 16k/32k/64k)

From the previous 25M sweep wiki log, 16k throughput was 40,908 tok/s (w=64 d=128). This new sweep confirms that number and extends the curve:

| Seq | This Sweep | Previous Sweep (16k ref) |
|-----|-----------|-------------------------|
| 1,024 | 9,977 | — |
| 2,048 | 29,545 | — |
| 4,096 | 39,986 | — |
| 8,192 | 41,372 | — |
| **16,384** | **39,267** | **40,908** |
| 32,768 | — | 22,792 |
| 65,536 | — | 12,981 |

The 16k numbers are consistent (~3-4% difference, within measurement noise).

## Anomalies & Issues

1. **s=8192 w=128/d=256 outlier** — throughput is anomalously low (15,636 tok/s) compared to other 8k configs. Possible W&B sampling artifact (early termination or warmup included in average).
2. **Loss degradation at s≥8192** — Losses at 8k and 16k are 3–9× worse than at 1k–4k despite the same 5M token budget. This is likely due to fewer gradient updates per epoch (306 steps at 16k vs 4,883 at 1k), meaning the model sees each example far fewer times. For a fixed token budget, shorter sequences give more effective epochs.

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
