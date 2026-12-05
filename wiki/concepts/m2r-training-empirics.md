---
---
title: M2R Training Empirics
created: 2026-09-30
updated: 2026-09-30
type: concept
tags: [training, convergence, memorization, saturation, loss, perplexity, generalization, cpu-native]
sources: [tinylab/train.py, tinylab/config.py, results/tinylab-250m-gridbench-20260930.md, results/tinylab-rlt-grid-500m-20260930.md]
confidence: high
state: current
---

# M2R Training Empirics

## Overview

Empirical findings from training 26+ model variants across 250M and 500M tokens on LittleCurriculum and synthetic math datasets. Key insight: all models fully memorize the training corpus well before 250M tokens, making loss-based differentiation impossible at that scale.

## Convergence Behavior

### LittleCurriculum (250M token grid)

- **All 26 models converged to val_loss=0.0000** — perfect memorization of the training corpus
- Convergence occurred between steps 500–2000 (~10M–33M tokens)
- No model showed sustained non-zero validation loss at convergence
- Dataset is too small/simple for sustained generalization differentiation

### Synthetic Math (RLT grid, 50M and 500M)

- All 6 RLT variants converged to val_loss=0.0000 by step ~2000
- 50M and 500M produce identical convergence curves
- Dataset saturation at ~10M tokens — beyond that, no differentiation
- Last-token-only loss metric saturates too quickly for RLT architectures

## Speed Rankings (250M Grid)

### Tier 1: Under 500s (fastest)
| Model | Time | Tokens/s | Params |
|-------|------|----------|--------|
| v0-rlt | 375s | 666k | 5.3M |
| hybrid | 384s | 651k | 20M |
| v0-allswa-2l-d128 | 428s | 584k | 5.8M |
| composition | 464s | 538k | 13.5M |

### Tier 4: Slowest (>1200s)
| Model | Time | Tokens/s | Notes |
|-------|------|----------|-------|
| v0-looped-sandwich | 2689s | 93k | 7x slower than fastest |
| v0-fprm | 4346s | 58k | 12x slower than fastest |

## Key Empirical Findings

### 1. Smaller models generalize better (early signal)
- v0-simcot: first val_loss 0.0038 (best)
- v0-allswa-2l-d192: first val_loss 0.0050
- v0-allswa-2l-w64: first val_loss 0.0071
- Pattern: smaller d_model → stronger early generalization signal

### 2. RLT is fastest architecture
- 375s for 250M tokens (666k tok/s)
- 5.3M params, 30.2 MB checkpoint
- Causal encoder + recurrent decoder + SWA blocks
- Returns 2D `[B, d_model]` logits (ICL probes not applicable)

### 3. Factorized readout is slower, not faster
- 10–15% slower than tied embeddings across all RLT variants
- Adds ~2M params (d_model × vocab) with no quality benefit
- Recommendation: use tied embeddings for all future experiments

### 4. 1e/1d is optimal for RLT
- 1 encoder + 1 decoder block is fastest (729s)
- 2e/2d converges fastest but trains slowest (1191s)
- Extra layers add computation without improving final loss

### 5. Dataset saturation is the bottleneck
- LittleCurriculum: saturated at ~10M tokens
- Synthetic math: saturated at ~10M tokens
- Need harder datasets (C4, WikiText, code) for meaningful differentiation at 500M+ tokens

### 6. 2D-body models need different evaluation
- coconut, rlt, lotus, codi, simcot return `[B, d_model]` from body()
- Per-position ICL probes impossible (need `[B, L, V]`)
- Future work: aggregate evaluation metrics for 2D-body architectures

## Loss Calculation Methods

### Standard models (V0/V1/V2/Hybrid/Sandwich)
- Full-sequence cross-entropy: `loss = F.cross_entropy(logits, target)`
- Computes loss on all tokens except first (causal LM)
- ICL probes: separate loss on source and target portions

### RLT models
- Last-token-only loss: `loss = F.cross_entropy(last_token_logits, last_token_target)`
- Only computes loss on the final token of each sequence
- Explains rapid convergence to 0.0000 — single token prediction

## Evaluation Metrics

### Validation Loss
- Standard metric for all models
- Insufficient for RLT (saturates too quickly)
- Insufficient for all models at 250M+ tokens on LittleCurriculum

### ICL Probes (In-Context Learning)
- `icl_probe_reverse_string`: string reversal with prefix examples
- `icl_probe_sum_mod_256`: modular addition with prefix examples
- Works on models with 3D logits `[B, L, V]`
- Skipped for 2D-body models (coconut, rlt, lotus, codi, simcot)

### Token/s Throughput
- Measures wall-clock training speed
- Affected by: architecture, d_model, seq_len, attention type
- Not a quality metric — fast models can overfit

## See Also

- [[m2r-250m-grid-results|M2R 250M Grid Results]] — full 26-model grid data
- [[m2r-rlt-grid-results|M2R RLT Grid Results]] — 6 RLT variant comparison
- [[m2r-architecture|M2R Architecture]] — model variant definitions
- [[in-context-learning|In-Context Learning]] — ICL probe methodology
- [[cpu-native-training|CPU-Native Training]] — hardware constraints
