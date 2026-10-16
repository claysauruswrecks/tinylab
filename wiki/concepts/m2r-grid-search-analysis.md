---
title: M2R Grid Search Analysis
type: concept
tags: [m2r, grid, benchmark, training, analysis]
state: draft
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

1. **v0-rlt** (readout=factorized) — loss=9.5364, 4.75M params, 9,682 tok/s, lr=0.0003, d_model=128, n_layers=2
2. **v0-rlt** — loss=9.5946, 2.64M params, 9,701 tok/s, lr=0.001
3. **v0-rlt** — loss=9.5993, 2.64M params, 9,661 tok/s, lr=0.0005
4. **v0-rlt** — loss=9.6011, 2.64M params, 9,743 tok/s, lr=0.0003
5. **v0-rlt** — loss=9.6030, 2.64M params, 9,569 tok/s, lr=0.0001
6. **v0-coconut** (n_layers=4) — loss=9.7022, 4.26M params, 84,837 tok/s
7. **v0-looped-sandwich** (R=24) — loss=9.7041, 3.72M params, 5,305 tok/s
8. **hybrid** (n_layers=4) — loss=9.8175, 5.09M params, 12,391 tok/s
9. **v0-allswa-3l** — loss=9.8191, 5.82M params, 1,612 tok/s
10. **v0-coconut** (n_layers=3) — loss=9.8457, 3.72M params, 104,005 tok/s

## Key Findings

- **v0-rlt dominates** all other model types in loss (9.53-9.60), but is ~10x slower than standard models
- **v0-coconut** (latent token looping) is the fastest good model (84k tok/s at loss 9.70)
- **v0-looped-sandwich** (depth-looping) achieves similar loss to coconut but much slower
- **Standard v0/v1** models plateau around loss 10.0-10.2 regardless of hyperparameters
- **simcot** (structured implicit memory) achieves loss ~9.89 — good but not better than coconut
- **codi** (chain-of-discovery) gets stuck around loss 10.02 — surprising given its design
- **Hybrid** (3 SWA + 3 linear) at n_layers=4: loss 9.82, decent middle ground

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

- Target model: **v0-rlt** (best loss, 9.53)
- Config: encoder_layers=1, decoder_layers=1, sliding_window=32, lr=0.0003
- Total tokens for 5 epochs: 1,629,040,640
- At ~9,700 tok/s: estimated training time ~46.5 hours
- Alternative (faster): **v0-coconut** n_layers=4 at loss 9.70, 84k tok/s → ~5.4 hours for same exposure

## See Also

- [[m2r-architecture|M2R Architecture]] — Model definitions
- [[recurrent-looped-transformer|Recurrent Looped Transformer]] — RLT architecture
- [[coconut-latent-cot|Coconut Latent-CoT]] — Latent token looping
- [[m2r-500m-grid-results|M2R 500M Grid Results]] — 10-model 500M run results
- [[m2r-simcot-loss-spike-bug|Bug — simcot 500M Loss Spikes]] — Loss spike investigation
- [[architecture-search-methodology|Architecture Search Methodology]] — Two-tier bench→compose workflow
- [[grid-bench-suites|Grid Bench Suites Registry]] — All 17 suites in grid.py
