---
---
title: Component Assembly Hierarchy
created: 2026-09-29
updated: 2026-09-30
type: concept
tags: [model, composition, component, bench]
sources: [raw/articles/grid.py]
state: draft
---

# Component Assembly Hierarchy

## Summary

The M2R project uses a component → model → composition hierarchy. Components are benched first, then assembled into models, then composed into superset variants.

## Hierarchy Levels

### Level 1: Components

Standalone benched units. Each gets forward_ms, loss, params, and L3_MB measured in Suite 16.

Example components: SWA block, LinearAttention, BottleneckFFN, QKNorm, CastedLinear, MoEMLP, MoRRouter.

### Level 2: Models

Models are assembled from components. The `_min_cfg()` factory creates minimal configs for rapid benchmarking. Each model's `forward(x, mask)` method returns a 3D tensor [B, T, vocab_size].

### Level 3: Compositions

Compositions are models assembled from other models. For example:
- `best_block` = v0 + MoEMLP + MoRRouter (superset of v0)
- `hybrid` = v0 + SWA (superset of v0)

## CSV Output Structure

```csv
benchmark,component/model,forward_ms,loss,params,composed_from,component_overlap
component,swa_block,1.2,0.5,128,-,-
component,linear_attention,2.1,0.4,256,-,-
model,v0,15.3,3.7,1024,"swa,full_attn,rms_norm,casted_linear",swa,full_attn,rms_norm,casted_linear
model,v1,22.1,1.2,2048,"banded_swa,vectorized_lin,casted_linear",casted_linear
model,best_block,45.2,2.8,4096,"v0 + moe_mlp + mor_router","swa,casted_linear"
```

## Workflow

1. Bench each component independently (Suite 16).
2. Assemble models from components using `_min_cfg()` factory (Suite 4).
3. Benchmark all models (Suite 4 + Suite 17).
4. Run 20m-token training sweep (Suite 18).
5. Compare Pareto frontier of loss vs params vs L3 MB.
6. Swap best-performing components into any model that uses them.

## See Also

- [[composability-model]] — component tracking
- [[model-composition-hierarchy]] — 16 models with component tagging
- [[grid-bench-overview]] — full suite list
- [[factory-pattern]] — _min_cfg() unified factory
