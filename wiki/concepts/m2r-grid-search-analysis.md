---
title: M2R Grid Search Analysis
type: concept
tags: [m2r, grid, benchmark, training, analysis]
state: draft
sources: [tinylab/bench/]
created: 2026-10-16
updated: 2026-10-16
---

# M2R Grid Search Analysis

## Dataset

- Source: `littlelearner/LittleCurriculum-Chat` (math.parquet)
- Sequences: **79,543**
- Sequence length: 4,096 tokens
- Total tokens per epoch: 325,808,000
- Steps per epoch (tokens_per_step=16,384): **19,885**
- Steps for 5 epochs: **99,425**
- Total tokens for 5 epochs: **1,629,040,640**

## Grid Search Summary

- Total runs: **242** (232 successful, 10 failed)
- Model families tested: **28** (v0, v1, v2, hybrid, v0-rlt, v0-coconut, v0-looped-sandwich, v0-allswa variants, lotus, codi, simcot, composition, v0-fprm, v0-d192, and many hyperparameter sweeps)
- Tokenizers: amx_bpe (128 runs), unicode (104 runs)
- Seq lengths: 4096 (218 runs), 512 (7), 1024 (7)

## Top 10 Models by Loss

1. **v0-rlt** (readout=factorized) — loss=9.5364, 4.75M params, tp=9,682 tok/s, **inf=0.9 tok/s** (4.3s), lr=0.0003, d_model=128, n_layers=2
2. **v0-rlt** — loss=9.5946, 2.64M params, tp=9,701 tok/s, **inf=0.9 tok/s** (4.3s), lr=0.001
3. **v0-rlt** — loss=9.5993, 2.64M params, tp=9,661 tok/s, **inf=0.9 tok/s** (4.3s), lr=0.0005
4. **v0-rlt** — loss=9.6011, 2.64M params, tp=9,743 tok/s, **inf=0.9 tok/s** (4.3s), lr=0.0003
5. **v0-rlt** — loss=9.6030, 2.64M params, tp=9,569 tok/s, **inf=0.9 tok/s** (4.3s), lr=0.0001
6. **v0-coconut** (n_layers=4) — loss=9.7022, 4.26M params, tp=84,837 tok/s, **inf=25.3 tok/s** (0.16s)
7. **v0-looped-sandwich** (R=24) — loss=9.7041, 3.72M params, tp=5,305 tok/s, **inf=2.0 tok/s** (0.5s)
8. **hybrid** (n_layers=4) — loss=9.8175, 5.09M params, tp=12,391 tok/s, **inf=20.0 tok/s** (0.05s)
9. **v0-allswa-3l** — loss=9.8191, 5.82M params, tp=1,612 tok/s, **inf=2.1 tok/s** (0.48s)
10. **v0-coconut** (n_layers=3) — loss=9.8457, 3.72M params, tp=104,005 tok/s, **inf=33.2 tok/s** (0.12s)

## Top 10 Models by Composite Score (Training × Inference)

Composite score = geometric mean of training throughput and inference throughput. Penalizes models that are fast in only one dimension.

1. **v0-coconut** (seq_len=512) — score=6,785, tp=265k, inf=174 tok/s, loss=10.71
2. **v0-coconut** (seq_len=1024) — score=6,308, tp=252k, inf=158 tok/s, loss=11.10
3. **codi** (lr=0.0005) — score=6,153, tp=225k, inf=168 tok/s, loss=10.03
4. **codi** (lr=0.001) — score=6,143, tp=226k, inf=167 tok/s, loss=10.02
5. **codi** (base) — score=6,089, tp=223k, inf=166 tok/s, loss=10.03
6. **codi** (lr=0.0001) — score=6,045, tp=221k, inf=166 tok/s, loss=10.03
7. **simcot** (lr=0.001) — score=5,849, tp=211k, inf=162 tok/s, loss=9.98 ⭐
8. **simcot** (base) — score=5,842, tp=208k, inf=164 tok/s, loss=9.98
9. **simcot** (lr=0.0005) — score=5,749, tp=212k, inf=156 tok/s, loss=9.98
10. **simcot** (lr=0.0001) — score=5,742, tp=205k, inf=161 tok/s, loss=9.98

⭐ simcot chosen for `train-top`: best loss within top-10 composite score.

## Key Findings

- **v0-rlt dominates** in loss (9.53-9.60) but has **worst inference**: 0.9 tok/s (4.3s per 4 tokens) — 180x slower than simcot
- **v0-coconut** (latent token looping) is fastest good model (84k tok/s training, 25 tok/s inference)
- **v0-looped-sandwich** (depth-looping) achieves similar loss to coconut but much slower
- **Standard v0/v1** models plateau around loss 10.0-10.2 regardless of hyperparameters
- **simcot** (structured implicit memory) achieves loss ~9.98 with **162 tok/s inference** — best loss/speed Pareto trade-off
- **codi** (chain-of-discovery) gets stuck around loss 10.02 — surprising given its design
- **Hybrid** (3 SWA + 3 linear) at n_layers=4: loss 9.82, decent middle ground

## Selection Criteria: Loss vs. Composite Score

The grid tracks three metrics per experiment: `loss`, `throughput_tok_s` (training), `inference_tok_s` (generation speed).

- **Loss-only ranking**: v0-rlt wins at 9.53, but inference is 0.9 tok/s (unusable for production)
- **Composite score** = geometric mean of training throughput × inference throughput (implemented in `bench/select_fastest.py`)
  - Top by composite: `v0-coconut-seq_len-512` (score 6785) — fastest inference, moderate loss
  - Best simcot: `grid-simcot-lr-0p001` (score 5849) — loss 9.98, 162 tok/s inference

**Decision**: `train-top` uses **simcot** — it offers the best balance of model quality (loss within 0.45 of best) and production readiness (162 tok/s inference, 25ms latency). RLT is too slow for inference; coconut has worse loss.

## Bugs Found

- **reasoning_mode bug**: Two v0/v1 entries show loss=-0.0000 with 2.38M/2.16M params. The training loop recorded a dummy loss from `full_io_snapshot()` instead of actual training loss. These entries have full trainable params but zero gradient signal.

## Model Architecture Summary (28 families)

- **v0**: Standard causal LM (SWA + Lin layers, tied readout)
- **v1**: v0 with banded_swa + vectorized_lin + bottleneck_ffn
- **v2**: All LinearAttentionBlock layers
- **hybrid**: 3 SWA + 3 LinearAttentionBlock
- **v0-rlt**: Recurrent Looped Transformer (encoder + recurrent decoder with sliding window cache)
- **v0-coconut**: Latent token looping (encoder → latent chain → coda)
- **v0-looped-sandwich**: SandwichModel with LoopBlock (R iterations)
- **v0-allswa variants**: All-SWA layers with various depth/window/ffn configs
- **v0-fprm**: Fixed-point reasoning model (convergent recurrent loop)
- **lotus**: Multi-chain latent tokens with pool attention
- **codi**: Coconut + discovery head at each latent step
- **simcot**: Coconut + structured state (hidden, memory_cell, attention_weights)
- **composition**: Sandwich + MoR + DeepLoop composition

## Recommendation for "make train-top"

- Target model: **simcot** (best loss/speed Pareto trade-off)
- Config: d_model=256, n_layers=1, window=64, lr=0.001, seq_len=4096
- Loss: 9.976, Training throughput: 211k tok/s, Inference: 162 tok/s (25ms latency)
- Total tokens for 5 epochs: 1,629,040,640
- Estimated training time: ~2.2 hours at 211k tok/s
- Alternative (best loss): **v0-rlt** at loss 9.54 — but inference is 0.9 tok/s (4.3s/token), not production-ready
- Alternative (best speed): **v0-coconut** at 174 tok/s inference — but loss 10.7, significantly worse

## See Also

- [[m2r-architecture|M2R Architecture]] — Model definitions
- [[recurrent-looped-transformer|Recurrent Looped Transformer]] — RLT architecture
- [[coconut-latent-cot|Coconut Latent-CoT]] — Latent token looping
- [[m2r-500m-grid-results|M2R 500M Grid Results]] — 10-model 500M run results
- [[m2r-simcot-loss-spike-bug|Bug — simcot 500M Loss Spikes]] — Loss spike investigation
- [[architecture-search-methodology|Architecture Search Methodology]] — Two-tier bench→compose workflow
- [[grid-bench-suites|Grid Bench Suites Registry]] — All 17 suites in grid.py
