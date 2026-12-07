---
---
title: Tinylab Experimental Variants
created: 2026-12-04
updated: 2026-12-04
type: concept
tags: [model, variants, coconut, lotus, codi, simcot, fprm, sandwich, rlt, composition]
sources: [tinylab/model/]
confidence: high
state: [CURRENT]
---

# Tinylab Experimental Variants

## Boundary

These are **tinylab-only experimental models** — not from the AMX paper and not part of the V0/V1/V2/Hybrid base families. They are our inventions for exploring specific architectural ideas.

## Variant Catalog

### RLT (Recurrent Looped Transformer) — `v0-rlt`
- **Source:** `tinylab/model/rlt_model.py`
- **Architecture:** 1 encoder SWA block + 1 decoder SWA block, causal encoder, recurrent decoder
- **Params:** 5.3M (d_model=128), 9.5M with factorized readout
- **Logits:** 2D `[B, d_model]` — ICL probes not applicable
- **Speed:** Fastest model (~666k tok/s)
- **Loss:** Last-token-only
- **Variants tested:** tied/factorized × 1e1d, 2e2d, 2e1d

### Coconut (Latent-CoT) — `v0-coconut`
- **Source:** `tinylab/model/coconut_model.py`
- **Architecture:** Latent token looping — carries hidden state across tokens
- **Params:** ~13.5M
- **Logits:** 2D `[B, d_model]` — ICL probes skipped
- **Speed:** ~380k tok/s

### Lotus — `lotus`
- **Source:** `tinylab/model/lotus_model.py`
- **Architecture:** Latent-token looping variant
- **Params:** ~22M (largest model in grid)
- **Logits:** 2D `[B, d_model]` — ICL probes skipped
- **Speed:** ~250k tok/s

### Codi — `codi`
- **Source:** `tinylab/model/codi_model.py`
- **Architecture:** Latent-token looping variant
- **Params:** ~15M
- **Logits:** 2D `[B, d_model]` — ICL probes skipped
- **Speed:** ~446k tok/s

### SimCoT — `simcot`
- **Source:** `tinylab/model/simcot_model.py`
- **Architecture:** Structured state-space variant
- **Params:** ~16M
- **Logits:** 2D `[B, d_model]` — ICL probes skipped
- **Speed:** ~355k tok/s
- **Notable:** Best initial generalization (first val_loss 0.0038)

### Looped Sandwich — `v0-looped-sandwich`
- **Source:** `tinylab/model/sandwich_model.py`
- **Architecture:** LoopBlock with prelude/core/coda, recurrent depth via input re-injection
- **Params:** ~10M
- **Logits:** 3D `[B, L, V]` — ICL probes applicable
- **Speed:** ~93k tok/s — 7x slower than fastest

### FPRM — `v0-fprm`
- **Source:** `tinylab/model/fprm_model.py`
- **Architecture:** Puzzle embedding + SignSGD optimizer variant
- **Params:** ~5M (smallest checkpoint at 25 MB)
- **Logits:** 3D `[B, L, V]` — ICL probes applicable
- **Speed:** ~58k tok/s — 12x slower than fastest

### Composition — `composition`
- **Source:** `tinylab/model/composition_model.py`
- **Architecture:** Sandwich + DeepLoop, LoGo, MoL, re-injection
- **FFN:** GELU (FusedGLUMLP), switched from SiLU 2026-12-07
- **LoGo gate:** LeakyReLU(0.1), switched from ReLU 2026-12-07
- **Hybrid gates:** LeakyReLU(0.1), switched from SiLU 2026-12-07
- **MoE expert default:** SiLU (configurable to GELU), switched from ReLU² 2026-12-07
- **Params:** ~13.5M
- **Logits:** 3D `[B, L, V]` — but no ICL probes (uses different loss path)
- **Speed:** ~538k tok/s
- **Notable:** Best speed/generalization balance in 250M grid
- **Flagship architecture** — the current tinylab default

### Other Non-Trained Families
- **`best-block`** — Best single block (not trainable)
- **`chain-pool`** — Chain pooling blocks
- **`spec-router`** — Speculative routing (not trainable)
- **`ultra`** — Ultra-scale variant (not trainable)
- **`simv1`** — First SimCoT iteration

## 2D-Body Models

Five models return 2D `[B, d_model]` logits from `body()`, making per-position ICL probes impossible:
- coconut, rlt, lotus, codi, simcot

## See Also

- [[tinylab-model-families]] — complete catalog of all 33 families
- [[amx-paper]] — what is NOT tinylab (the AMX paper)
- [[v0-model]] — the V0 baseline these variants extend
