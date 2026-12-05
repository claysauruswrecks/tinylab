---
title: Model Inventory (SUPERSEDED)
created: 2026-09-29
updated: 2026-12-04
type: entity
tags: [model, architecture]
sources: [raw/articles/grid.py, tinylab/catalog.py]
state: [CURRENT]
superseded_by: [tinylab-model-families]
---

# Model Inventory (SUPERSEDED)

> **Deprecated 2026-12-04.** This page is superseded by:
> - [[tinylab-model-families]] — complete catalog of all 33 families with correct counts
>
> This page said "16 model types across 27 Python files." The correct count is 33 families in `tinylab/catalog.py`.

## Model Files

| File | Model | Type | Has forward()? |
|------|-------|------|---------------|
| core.py | Model (v0) | Base transformer with SWA | Yes |
| core.py | V2Model | Base with LinearAttention | Yes |
| core.py | HybridModel | SWA + LIN hybrid | Yes |
| v1/core.py | V1Model | v1 components (banded_swa, vectorized_lin) | Yes |
| v1/config.py | V1Config | Config for V1Model | N/A |
| best_block_model.py | BestBlockModel | Residual + MoE + spectral | Yes |
| chain_pool_model.py | ChainPoolModel | Chain attention + pooling | Yes |
| coconut_model.py | CoconutModel | CoT with latent tokens | Yes |
| codi_model.py | CodiModel | Code discovery model | Yes |
| composition_model.py | CompositionModel | Multi-round composition | Yes |
| fprm_model.py | FPRMModel | Fixed-point recurrent model | Yes |
| lotus_model.py | LotusModel | Lotus with pool attention | Yes |
| rlt_model.py | RLTModel | Reader-learner-teacher | Yes |
| sandwich_model.py | SandwichModel | Prelude + loop + coda | Yes |
| simcot_model.py | SimCoTModel | Simultaneous CoT | Yes |
| spec_router_model.py | SpecRouterModel | Spectral routing + MoE | Yes |
| ultra_model.py | UltraModel | Full combo (best of all) | Yes |

## Key Design Decisions

- All models use `_min_cfg()` factory for minimal configs in benchmarks
- All models have `forward(x, mask)` returning logits for Suite 17 compatibility
- v1 uses `loss()` not `full_loss()` — grid.py handles this with an `if name == "v1"` branch
- FPRMModel takes no ModelConfig — it takes init_std, fp_thresh, stepsize directly
- `sum(p.numel())` is used for param counts (not stored_params())

## See Also

- [[model-composition-hierarchy]] — which models share components
- [[factory-pattern]] — _min_cfg() unified factory
- [[four-axis-benchmarking]] — how models are measured
