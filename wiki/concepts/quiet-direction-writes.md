---
title: Quiet-Direction Writes
created: 2026-12-26
updated: 2026-12-28
type: concept
tags: [verified, memory, model]
sources: []
---
# Quiet-Direction Writes

**Status:** hypothesis V3 (plausible)
**Domain:** Continual learning without forgetting
**Origin:** §14.4 Blackfrost-AI / Ablagent, OGD, AlphaEdit

## Summary

When learning online from new text, project weight updates away from the top input directions of what the model already knows (its "highways"). This is the same idea as OGD (Orthogonal Gradient Descent) and AlphaEdit null-space editing.

## Math

```
g' = (I - P_k P_k^T) g
```

where P_k holds the top-k eigenvectors of the old input covariance.

## Evidence (Q2 check — verified here)

Linear model, d = 64. Old task lives on 8 high-variance directions; new skill is mostly in quiet directions.

| Update rule | Old-task MSE (was 0.010) | New-task MSE (was 116.1) |
|---|---|---|
| unconstrained | 22.55 | 0.010 |
| quiet directions only | 4.93 | 17.54 |

- Forgetting drops 4.6×
- But the new skill is learned only partly: the part that conflicts on the highways cannot be learned at all
- **This is a trade-off, not a free lunch**

## Prediction

- **CPU test**: Stream text A (10 MB fiction), then B (10 MB code), with the tinylab net plus memory
- **Predict**: quiet-direction projection (k = 32 per layer) keeps A's bpb within 0.02 of its pre-B value while getting ≥ 80% of B's gain
- **Kill**: < 50% of B's gain, or no less forgetting than plain SGD with replay of 1% of A

## Trade-offs

- **Pro**: 4.6× less forgetting
- **Con**: New skill learned only 80% as well (the highway-conflicting part is lost)
- **Pro**: 20.4× less highway damage (author claim, not verified)

## tinylab Relevance

- **CompositionModel**: Useful for incremental training on new domains without catastrophic forgetting
- **Compound with V2**: Integer online learning + quiet-direction writes = online learning on CPU with minimal forgetting
- **92% of intelligence travels down 4% of pathways** (64 highways) — the quiet directions are 96% of parameter space

## See Also

- [[integer-online-learning]], [[tinylab_section14_survival]], [[continual-learning-without-erasure]]
