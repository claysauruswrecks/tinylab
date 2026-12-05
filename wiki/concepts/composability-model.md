---
---
title: Composability Model
created: 2026-09-29
updated: 2026-09-30
type: concept
tags: [model, composition, component]
sources: [raw/articles/grid.py]
state: draft
---

# Composability Model

## Summary

Models in M2R are composed from benched components. The composability model tracks which components each model uses, enabling mix-and-match assembly and superset/subset analysis.

## Components

Components are first-class benched units:

- **SWA block** — sliding window attention
- **LinearAttention** — linear-time attention
- **BottleneckFFN** — bottleneck feed-forward network
- **QKNorm** — query-key normalization
- **CastedLinear** — cast-to-float linear layer
- **MoEMLP** — mixture-of-experts MLP
- **MoRRouter** — mixture-of-routing router

## Model Compositions

| Model | Components Used | Composition Type |
|-------|----------------|------------------|
| v0 | SWA, FullAttention, RMSNorm, CastedLinear | Base composition |
| V1 | banded_swa, vectorized_lin, casted_linear | Subset of v0 + optimization |
| v2 | LinAttention, CastedLinear | Linear attention variant |
| best_block | v0 + MoEMLP + MoRRouter | Superset of v0 |
| hybrid | v0 + SWA | Superset of v0 |
| sandwich | SWA + QKNorm + CastedLinear | Sandwich layer pattern |
| chain_pool | BottleneckFFN + SWA | Chain + pooling pattern |
| lotus | SWA + CastedLinear | Lotus pattern |
| spec_router | MoRRouter + CastedLinear | Spec router pattern |
| coconut | SWA + RMSNorm | Coconut pattern |
| codi | SWA + BottleneckFFN | Codi pattern |
| simcot | SWA + GRU | SimCot pattern |
| rlt | SWA + CrossAttn | RLT pattern |
| fprm | SWA + CastedLinear | FPRM pattern |

## Analysis

- **v0** is the base composition. All other models are supersets (v0 + extra component) or subsets (optimized variant of v0).
- **V1** is a subset of v0 — it replaces FullAttention with banded_swa and uses vectorized_lin instead of full LinearAttention.
- **best_block** is a superset of v0 — it adds MoEMLP and MoRRouter on top of v0's base composition.

This enables mix-and-match: bench each component independently, then assemble models by combining benched parts. If a component improves loss per param, swap it into any model that uses it.

## See Also

- [[model-composition-hierarchy]] — 16 models with component tagging
- [[component-assembly-hierarchy]] — 3-level hierarchy
- [[grid-bench-overview]] — benchmark runner
- [[factory-pattern]] — _min_cfg() unified factory
