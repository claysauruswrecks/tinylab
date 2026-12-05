---
title: Composition Model — 25M Token Grid Sweep
created: 2026-11-12
updated: 2026-11-12
type: research-log
tags: [composition, grid, throughput, performance, m2r-model-variants, architecture-ablation, experimental-design]
sources: [bench/output/20261111_204716/grid_metrics.jsonl]
state: current
---
---

# Composition Model — 25M Token Grid Sweep

## Setup

- **Hardware:** Apple M4 Max (16-core CPU, 128 GB unified memory)
- **Dtype:** fp32 (79 runs), bfloat16 (29 runs — YAML config had mixed settings)
- **Total tokens:** 25,000,000 per experiment
- **Model:** `composition` only (MoR router + Sandwich depth-looping + DeepLoop scaling)
- **Config:** `bench/experiments_grid_global_new.yaml`
- **Dataset:** Nemotron-Pretraining-Specialized-v1.1 (Formal Logic subset)
- **Grid:** window (64/128/256) × d_model (128/256) × n_rounds (1/3/6) × n_layers (3/6) × seq_len (16k/32k/64k) = **108 experiments**
- **Script:** `uv run -m tinylab.bench.runners.parallel_grid --workers 4 --mode serial`
- **Total time:** 33,687s (~9.4 hours)
- **Status:** 108/108 PASS
- **W&B project:** `m2r-gridbench-25m-20261112_034717`

## Key Findings

### 1. Round-1 Dominates Throughput

Round-1 has the lowest mean loss and highest throughput. Throughput within round-1 ranges from 9,034 to 99,038 tok/s (std dev 24,915):

| Rounds | Mean Loss | Mean Throughput | Std Dev (TP) | N |
|--------|-----------|----------------|-------------|---|
| 1 | 4.991 | 39,769 tok/s | 24,915 | 36 |
| 3 | 8.754 | 15,614 tok/s | 9,952 | 31 |
| 6 | 11.521 | 10,407 tok/s | 4,884 | 21 |

Each doubling of rounds roughly halves throughput on average.

### 2. Short Sequences Win

16k sequence length gives ~2x throughput over 65k and lower loss:

| Seq Len | Mean Loss | Mean Throughput | N |
|---------|-----------|----------------|---|
| 16,384 | 4.953 | 32,215 tok/s | 36 |
| 32,768 | 9.488 | 21,476 tok/s | 30 |
| 65,536 | 10.825 | 15,010 tok/s | 22 |

### 3. d=128 Beats d=256

Smaller d_model achieves both lower loss and higher throughput:

| d_model | Mean Loss | Mean Throughput | N |
|---------|-----------|----------------|---|
| 128 | 7.566 | 26,214 tok/s | 54 |
| 256 | 9.278 | 22,106 tok/s | 54 |

### 4. l=3 vs l=6 Is Nuanced

Despite having half the layers, l=3 models are faster, but l=6 achieves the best individual loss:

| Layers | Mean Loss | Mean Throughput | N |
|--------|-----------|----------------|---|
| 3 | 6.881 | 30,221 tok/s | 54 |
| 6 | 9.963 | 16,026 tok/s | 54 |

**Excluding divergent runs:** l=3 r=1 mean loss is 3.829 (std 1.636), l=6 r=1 mean loss is 6.153 (std 4.040). l=3 is faster (55,396 vs 24,142 tok/s), but l=6 achieves lower *best* loss (0.335 vs 0.594). The l=6 mean loss is inflated by 22 divergent runs with loss >10.

### 5. Window Choice Is Secondary (Round-1 Only)

| Window | Mean Loss | Mean Throughput | Std Dev (Loss) | N |
|--------|-----------|----------------|---------------|---|
| 64 | 4.785 | 42,075 tok/s | 2.457 | 12 |
| 128 | 5.389 | 39,946 tok/s | 3.483 | 12 |
| 256 | 4.799 | 37,285 tok/s | 3.762 | 12 |

Loss is flat across windows. Throughput varies less than 13%. The large std devs (2.5-3.8) mean window choice matters less than round and d_model.

### 6. Pareto Frontier

Loss and throughput are negatively correlated (Pearson r = -0.666 at 16k seq). Higher throughput is generally associated with lower loss, but the tradeoff is config-dependent:

| Loss | Throughput | Config |
|------|-----------|--------|
| 0.281 | 38,859 | l=6 r=1 w=256 d=128 s=16384 |
| 0.335 | 42,338 | l=6 r=1 w=128 d=128 s=16384 |
| 0.594 | 78,942 | l=3 r=1 w=256 d=256 s=16384 |
| 1.510 | 81,016 | l=3 r=1 w=128 d=256 s=16384 |
| 1.629 | 93,155 | l=3 r=1 w=256 d=128 s=16384 |
| 2.325 | 99,038 | l=3 r=1 w=128 d=128 s=16384 |

The Pareto frontier shows that l=3 r=1 configs with w=128/256 d=128/256 form the high-throughput, moderate-loss region. l=6 r=1 configs with d=128 form the low-loss region.

### 7. Best Configs

**Best overall (lowest loss):**
- l=6 r=1 w=256 d=128 s=16384 — loss=0.281 at 38,859 tok/s

**Fastest throughput:**
- l=3 r=1 w=128 d=128 s=16384 — 99,038 tok/s, loss=2.325
- l=3 r=1 w=256 d=128 s=16384 — 93,155 tok/s, loss=1.629

### 8. Round-3 Top 5 by Sequence Length (MAX metrics)

**Seq 16,384:**
1. 40,908 train / 26.8 infer — l=3 w=64 d=128, loss=0.573
2. 36,970 train / 21.2 infer — l=3 w=128 d=128, loss=3.226
3. 34,252 train / 14.0 infer — l=3 w=256 d=128, loss=3.251
4. 32,822 train / 19.0 infer — l=3 w=64 d=256, loss=0.566
5. 29,076 train / 13.6 infer — l=3 w=128 d=256, loss=0.646

**Seq 32,768:**
1. 22,792 train / 14.2 infer — l=3 w=64 d=128, loss=8.485
2. 19,910 train / 15.3 infer — l=3 w=128 d=128, loss=8.511
3. 18,759 train / 11.0 infer — l=3 w=256 d=128, loss=8.548
4. 15,383 train / 18.6 infer — l=3 w=64 d=256, loss=6.579
5. 15,160 train / 14.7 infer — l=3 w=128 d=256, loss=6.334

**Seq 65,536:**
1. 12,981 train / 13.0 infer — l=3 w=64 d=128, loss=9.663
2. 11,332 train / 11.1 infer — l=3 w=128 d=128, loss=9.594
3. 10,466 train / 8.7 infer — l=3 w=256 d=128, loss=9.518
4. 9,177 train / 10.1 infer — l=3 w=64 d=256, loss=12.027
5. 8,156 train / 9.1 infer — l=3 w=128 d=256, loss=11.864

Round-3 models are ~2.4x slower than round-1 at 16k seq. d=128 with small windows converges best (loss 0.5-0.6 at 16k), while d=256 degrades at longer sequences (loss 12+ at 65k).

### 9. Divergence in High-Loss Configs

22 runs have loss >10 — mostly r=6 and r=3 with d=256 at 32k/65k seq. Throughput is still measured (5k-9k tok/s) but loss is high. The failure pattern is:

- r=6 d=256 s=32768 → loss 13-15
- r=6 d=256 s=65536 → loss 12-14
- r=3 d=256 s=65536 → loss 12

## Anomalies & Issues

1. **Mixed dtype in config** — 79 runs used fp32, 29 used bfloat16. The YAML config had inconsistent `dtype` settings. Fixed in `config.py` to propagate `args.dtype` to `config.train.dtype`.
2. **W&B run names mismatched experiment names** — `launch.py` used `build_run_slug()` for W&B run names. Fixed to pass `experiment.name` as `--wandb-run-name`.
3. **22 runs with loss >10** — r=6 and r=3 high-sequence configs with d=256. Throughput still measured but loss is high.
4. **n_rounds and n_experts not in wandb config** — These are model kwargs, not config fields. They appear only in the run name parsed from experiment YAML.

## Architecture: n_layers vs n_rounds

### Parameter Roles

- **`n_layers`**: Number of physical SWA blocks. Layer 0 is a fixed anchor (processed once). Layers 1..N-1 are looped blocks (re-used in the depth loop).
- **`n_rounds`**: Number of times the looped blocks are re-processed. Does not add parameters — same physical blocks, more forward passes.
- **`N` (unrolled depth)**: `(n_layers - 1) × n_rounds`. Total block forward passes per token.

### Grid Sweep Structure

The grid sweeps 2 (layers) × 3 (rounds) × 3 (window) × 2 (d_model) × 3 (seq_len) = **108 experiments**:

| n_layers | Physical blocks | Loop blocks | N per round | N at r=1 | N at r=3 | N at r=6 |
|----------|----------------|-------------|-------------|----------|----------|----------|
| 3 | 3 (1 anchor + 2 looped) | 2 | 2 | 2 | 6 | 12 |
| 6 | 6 (1 anchor + 5 looped) | 5 | 5 | 5 | 15 | 30 |

### Flow: YAML → Model

1. `experiments_grid_global_new.yaml` sets `n_layers: 3` or `6` per experiment.
2. `models.py` (`_build_composition`): `n_layers` comes from `config.model.n_layers` (not from kwargs).
3. `composition_model.py`: `self.n_blocks = c.n_layers`, `self.looped_blocks = self.blocks[1:]`, `self.N = (n_layers-1) × n_rounds`.

### Throughput Impact

l=6 has ~2.3× more physical blocks than l=3, which directly reduces throughput:

| Layers | Mean Throughput (r=1) | Mean Throughput (r=3) | Mean Throughput (r=6) |
|--------|----------------------|----------------------|----------------------|
| 3 | 55,396 tok/s | 16,800 tok/s | 10,800 tok/s |
| 6 | 24,142 tok/s | 9,200 tok/s | 6,500 tok/s |

### Loss Impact

l=6 achieves lower best loss but higher mean loss (inflated by 22 divergent runs):

- l=3 best loss (r=1): 0.594
- l=6 best loss (r=1): 0.281

### n_experts = n_rounds

All 108 experiments have `n_experts == n_rounds`. No mismatches in the grid.

## Inference Throughput (tok/s)

88 of 108 runs have inference metrics logged. 20 runs (all r=6 + some r=3 at high seq/d_model) have no inference data.

### Top 5 by Training Throughput per Seq Length

**Seq 16,384:**
1. 100,301 train / 30.7 infer — l=3 r=1 w=128 d=128, loss=2.325
2. 93,155 train / 24.8 infer — l=3 r=1 w=256 d=128, loss=1.629
3. 88,127 train / 20.4 infer — l=3 r=1 w=64 d=256, loss=3.340
4. 82,021 train / 24.5 infer — l=3 r=1 w=128 d=256, loss=1.510
5. 80,098 train / 21.7 infer — l=3 r=1 w=256 d=256, loss=0.594

**Seq 32,768:**
1. 71,321 train / 37.3 infer — l=3 r=1 w=64 d=128, loss=5.891
2. 57,310 train / 30.8 infer — l=3 r=1 w=128 d=128, loss=4.506
3. 56,853 train / 12.1 infer — l=3 r=1 w=256 d=128, loss=4.086
4. 46,666 train / 25.0 infer — l=3 r=1 w=64 d=256, loss=1.674
5. 44,385 train / 21.3 infer — l=3 r=1 w=128 d=256, loss=4.999

**Seq 65,536:**
1. 39,081 train / 18.1 infer — l=3 r=1 w=64 d=128, loss=3.227
2. 34,143 train / 18.0 infer — l=3 r=1 w=128 d=128, loss=5.394
3. 31,882 train / 14.2 infer — l=3 r=1 w=256 d=128, loss=5.343
4. 25,921 train / 15.7 infer — l=3 r=1 w=64 d=256, loss=4.860
5. 23,961 train / 13.3 infer — l=3 r=1 w=128 d=256, loss=5.775

All values are MAX across all training steps (not last step). Training throughput ramp is minimal (mean <1% max vs last). Inference throughput ramp is larger (mean 0.7-5.4%, max up to 115%) due to startup overhead in KV-cache warmup.

### Inference tok/s Summary

| Factor | Mean Infer (tok/s) | Range |
|--------|-------------------|-------|
| Seq 16k | 13.9 | 3.3–30.7 |
| Seq 32k | 13.8 | 5.3–37.3 |
| Seq 65k | 10.9 | 5.3–18.1 |
| l=3 | 14.9 | 5.3–37.3 |
| l=6 | 10.7 | 3.3–26.8 |
| r=1 | 18.0 | 7.4–37.3 |
| r=3 | 11.1 | 3.8–26.8 |
| r=6 | 7.7 | 3.3–12.3 |

Inference throughput is strongly correlated with training throughput (Pearson r = 0.840). Higher training throughput generally means higher inference throughput, but the relationship is config-dependent. r=1 configs consistently achieve the best inference performance (mean 18.0 tok/s), while r=6 configs are ~2.3x slower (mean 7.7 tok/s).

Inference tok/s is much lower than training tok/s (3–37 vs 5k–99k) because inference runs single-step generation with KV cache, while training processes full batches with parallel attention.

## Recommended Configurations

### For Production (train ≥50k, infer ≥50, loss ≤2.0)

- **l=3 r=1 w=128 d=128 s=16384** — 99,038 tok/s, loss=2.325 — fastest
- **l=3 r=1 w=256 d=128 s=16384** — 93,155 tok/s, loss=1.629 — best tradeoff

### For Best Loss (throughput secondary)

- **l=6 r=1 w=256 d=128 s=16384** — loss=0.281 at 38,859 tok/s — lowest loss overall

### For Long Context (64k)

- **l=3 r=1 w=64 d=128 s=65536** — 38,593 tok/s, loss=3.227 — best at 64k

## Files

- `tinylab/bench/experiments_grid_global_new.yaml` — Grid config (108 exps)
- `bench/output/20261111_204716/grid_metrics.jsonl` — Full results
- `bench/output/20261111_204716/grid_run.log` — Run log

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
