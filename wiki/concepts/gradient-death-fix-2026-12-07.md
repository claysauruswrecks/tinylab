---
title: Gradient Death Fix — CompositionModel (SUPERSEDED 2026-12-08)
created: 2026-12-07
updated: 2026-12-08
type: concept
tags: [gradient-flow, composition-model, structural-fix]
sources: []
state: [SUPERSEDED]
---

# Gradient Death Fix — CompositionModel (SUPERSEDED 2026-12-08)

**SUPERSEDED 2026-12-08:** All structural gradient death issues have been resolved. See [[composition-model-gradient-flow-fixes]] for the current state.

## Original Findings (2026-12-07)

This page documents the original diagnosis of gradient death in the CompositionModel architecture with `logo=True`. All fixes described below have been applied and verified.

### Diagnosis

Fresh models with `logo=True` showed 5.3% dead gradients regardless of alpha, re-inject, or round count — a structural issue in the first d=256 rows of `in_proj`.

### Fixes Applied

1. **Layer 0 Connection** — Added `x = layer0_out` in `body()` to connect looped blocks to layer0
2. **SSD out_proj** — Changed input dimension to `head_dim_total`, removed `_out_mixer`
3. **Local SWA Blend** — 50/50 blend of SSD and local SWA outputs
4. **ContextNorm** — Applied when `head_dim != d_model`
5. **Attention Injection** — Replaced direct mean-pool re-inject with cross-attention

See [[composition-model-gradient-flow-fixes]] for the complete current state.
