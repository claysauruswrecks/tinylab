---
---
title: Model Composition Hierarchy
created: 2026-09-29
updated: 2026-09-29
type: concept
tags: [model, composition, component]
sources: [raw/articles/grid.py]
state: draft
---

# Model Composition Hierarchy

## Summary

The grid benchmark tracks a composition hierarchy: each of the 16 models is tagged with the components it uses, and subset/superset relationships are recorded. This lets us see which models share foundations and how they can be mixed.

## 16 Models

| Model | Components |
|-------|-----------|
| v0 | swa_block, full_attention, rms_norm, casted_linear |
| v1 | banded_swa, vectorized_linear_attn, casted_linear, bottleneck_ffn, qk_norm |
| v2 | linear_attn, casted_linear |
| hybrid | swa_block, linear_attn, rms_norm, casted_linear |
| sandwich | swa_block, loop_block, rms_norm |
| composition | swa_block, linear_attn, rms_norm |
| rlt | swa_block, linear_attn, rms_norm |
| coconut | swa_block, rms_norm, pool_attention |
| lotus | swa_block, pool_attention, rms_norm |
| codi | swa_block, rms_norm |
| simcot | swa_block, rms_norm |
| fprm | swa_block, rms_norm |
| best_block | v0_components, moe_mlp, mor_router, loop_block |
| chain_pool | swa_block, pool_attention, rms_norm |
| spec_router | swa_block, moe_mlp, mor_router, rms_norm |
| ultra | v0_components, moe_mlp, mor_router, spectral_normed_linear |

## Superset Relationships

Models that extend a base with additions:

- **best_block** = v0 + moe_mlp + mor_router + loop_block
- **ultra** = v0 + moe_mlp + mor_router + spectral_normed_linear
- **hybrid** = v0 + linear_attn layers
- **spec_router** = v0 + moe_mlp + mor_router

## How to Use

To create a new model, pick a subset of components from the table above and wire them into a block sequence. The `_min_cfg()` factory handles config creation. The grid's `_make_model()` dispatch handles instantiation.

## See Also

- [[grid-bench-overview]] — the full benchmark runner
- [[factory-pattern]] — _min_cfg() unified factory
