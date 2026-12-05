---
title: M2R Model Variants (SUPERSEDED)
created: 2026-09-30
updated: 2026-12-04
type: concept
tags: [model, variants, coconut, lotus, codi, simcot, fprm, sandwich, rlt, composition]
sources: [tinylab/model/, results/tinylab-250m-gridbench-20260930.md, results/tinylab-rlt-grid-500m-20260930.md]
confidence: high
state: [CURRENT]
superseded_by: [tinylab-model-families, tinylab-variants]
---

# M2R Model Variants (SUPERSEDED)

> **Deprecated 2026-12-04.** This page is superseded by:
> - [[tinylab-model-families]] — complete catalog of all 33 families
> - [[tinylab-variants]] — tinylab-only experimental variants
>
> "M2R" conflated the AMX paper with tinylab work. See [[amx-paper]] for the boundary.

This page is preserved for backward-compatibility.

## Model Catalog

### RLT (Recurrent Looped Transformer)
- **Source**: `tinylab/model/rlt_model.py`
- **Architecture**: 1 encoder SWA block + 1 decoder SWA block, causal encoder, recurrent decoder
- **Params**: 5.3M (d_model=128), 9.5M with factorized readout
- **Logits**: 2D `[B, d_model]` — ICL probes not applicable
- **Speed**: Fastest model (375s for 250M tokens, 666k tok/s)
- **Loss**: Last-token-only (rapid convergence to 0.0000)
- **Config**: tied embeddings, sliding_window=32, GLU MLP in decoder
- **Variants tested**: tied/factorized × 1e1d, 2e2d, 2e1d

### Coconut (Latent-CoT)
- **Source**: `tinylab/model/coconut_model.py`
- **Architecture**: Latent token looping — carries hidden state across tokens
- **Params**: ~13.5M
- **Logits**: 2D `[B, d_model]` — ICL probes skipped
- **Speed**: 657s (250M grid), 380k tok/s
- **Checkpoint**: 72.8 MB

### Lotus
- **Source**: `tinylab/model/lotus_model.py`
- **Architecture**: Latent-token looping variant
- **Params**: ~22M (largest model in grid)
- **Logits**: 2D `[B, d_model]` — ICL probes skipped
- **Speed**: 1002s (250M grid), 250k tok/s
- **Checkpoint**: 110.8 MB (largest in grid)

### Codi
- **Source**: `tinylab/model/codi_model.py`
- **Architecture**: Latent-token looping variant
- **Params**: ~15M
- **Logits**: 2D `[B, d_model]` — ICL probes skipped
- **Speed**: 560s (250M grid), 446k tok/s
- **Checkpoint**: 80.5 MB

### Simcot
- **Source**: `tinylab/model/simcot_model.py`
- **Architecture**: Structured state-space variant
- **Params**: ~16M
- **Logits**: 2D `[B, d_model]` — ICL probes skipped
- **Speed**: 705s (250M grid), 355k tok/s
- **Checkpoint**: 79.2 MB
- **Notable**: Best initial generalization (first val_loss 0.0038)

### Looped Sandwich
- **Source**: `tinylab/model/sandwich_model.py`
- **Architecture**: LoopBlock with prelude/core/coda, recurrent depth via input re-injection
- **Params**: ~10M
- **Logits**: 3D `[B, L, V]` — ICL probes applicable
- **Speed**: 2689s (250M grid), 93k tok/s — 7x slower than fastest
- **Checkpoint**: 48.9 MB
- **Known issues**: Off-by-one in target calculation (fixed 2026-09-30)

### FPRM
- **Source**: `tinylab/model/fprm_model.py`
- **Architecture**: Puzzle embedding + SignSGD optimizer variant
- **Params**: ~5M (smallest checkpoint at 25 MB)
- **Logits**: 3D `[B, L, V]` — ICL probes applicable
- **Speed**: 4346s (250M grid), 58k tok/s — 12x slower than fastest
- **Checkpoint**: 25.0 MB (smallest in grid)
- **Known issues**: Missing `logit_bias` attribute (fixed 2026-09-30 with `hasattr` guard)

### Composition
- **Source**: `tinylab/model/composition_model.py`
- **Architecture**: New architecture combining SWA + linear attention patterns
- **Params**: ~13.5M
- **Logits**: 3D `[B, L, V]` — but no ICL probes (uses different loss path)
- **Speed**: 464s (250M grid), 538k tok/s
- **Checkpoint**: 54.2 MB
- **Notable**: Best speed/generalization balance in 250M grid

## 2D-Body Models

Five models return 2D `[B, d_model]` logits from `body()`, making per-position ICL probes impossible:
- coconut, rlt, lotus, codi, simcot

These models were detected dynamically in `train.py` via `pred_logits.ndim == 2` and ICL probes were skipped. Future work needs aggregate evaluation metrics for these architectures.

## See Also

- [[m2r-architecture|M2R Architecture]] — V0/V1/V2/Hybrid definitions
- [[m2r-250m-grid-results|M2R 250M Grid Results]] — empirical data
- [[m2r-training-empirics|M2R Training Empirics]] — patterns and findings
