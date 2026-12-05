---
---
title: Tinylab Model Families
created: 2026-12-04
updated: 2026-12-04
type: concept
tags: [model, architecture, tinylab, v0, v1, v2, composition]
sources: [tinylab/catalog.py, tinylab/model/]
confidence: high
state: [CURRENT]
---

# Tinylab Model Families

## Boundary

This page documents all **tinylab-specific model families** — the 33 families registered in `tinylab/catalog.py`. These are our models, not the AMX paper's. The AMX paper is documented separately at [[amx-paper]].

## The Three Tiers

### Tier 1: AMX Paper Replication (V0)

The V0 model is our reproduction of the AMX paper architecture. It is the baseline for all other families.

| Family | Class | Tokenizer | Notes |
|---|---|---|---|
| `v0` | `Model` | `amx_bpe` | Base hybrid: SWA + linear attention (AMX paper replication) |
| `v0-allswa` / variants | `Model` | `amx_bpe` | All-SWA variants of V0 (1l through 6l, various d_model) |
| `v0-coconut` | `CoconutModel` | `amx_bpe` | Latent token looping (tinylab extension) |
| `v0-fprm` | `FPRMModel` | `amx_bpe` | Fixed-point recurrent model (tinylab extension) |
| `v0-looped-sandwich` | `SandwichModel` | `amx_bpe` | LoopBlock with prelude/core/coda (tinylab extension) |
| `v0-rlt` | `RLTModel` | `amx_bpe` | Recurrent linear transformer (tinylab extension) |

See [[v0-model]] for the full V0 description.

### Tier 2: Our Architectural Improvements (V1, V2, Hybrid)

These are our own designs, not from the AMX paper.

| Family | Class | Tokenizer | Notes |
|---|---|---|---|
| `v1` | `V1Model` | `unicode` | Six V1 improvements on V0 (banded SWA, vectorized linear, bottleneck FFN, QK norm, CastedLinear, SpectralNorm) |
| `v2` | `V2Model` | `unicode` | Pure linear attention — all layers are LinearAttentionBlock |
| `hybrid` | `HybridModel` | `unicode` | 3 SWA + 3 linear attention blocks |
| `hybridv2` | `HybridV2Model` | `unicode` | Refined GRU readout |
| `hybridv3` | `HybridV3Model` | `unicode` | GRU readout mixin |

### Tier 3: Tinylab-Only Experiments

These are entirely our inventions, not derived from the AMX paper.

| Family | Class | Tokenizer | Notes |
|---|---|---|---|
| `composition` | `CompositionModel` | `unicode` | Flagship: sandwich + DeepLoop, LoGo, MoL, re-injection |
| `lotus` | `LotusModel` | `unicode` | Pooling attention |
| `codi` | `CodiModel` | `unicode` | Codi attention |
| `simcot` | `SimCoTModel` | `unicode` | Structured SSM with chain-of-thought |
| `simv1` | `SimV1Model` | `unicode` | First SimCoT iteration |
| `best-block` | `BestBlockModel` | `unicode` | Best single block (not trainable) |
| `chain-pool` | `ChainPoolModel` | `unicode` | Chain pooling blocks |
| `spec-router` | `SpecRouterModel` | `unicode` | Speculative routing (not trainable) |
| `ultra` | `UltraModel` | `unicode` | Ultra-scale variant (not trainable) |

## Total Count

- **33 families** in `tinylab/catalog.py::FAMILIES`
- **30 trainable** (3 are non-trainable: `best-block`, `spec-router`, `ultra`)
- **6 use `amx_bpe`** (all `v0*` families)
- **27 use `unicode`** (all other families)

## See Also

- [[amx-paper]] — the original AMX paper (not part of tinylab)
- [[v0-model]] — our V0 replication (AMX paper baseline)
- [[v1-improvements]] — six improvements on V0
- [[m2r-architecture]] — legacy name; see this page instead
- [[m2r-model-variants]] — legacy name; see this page instead
