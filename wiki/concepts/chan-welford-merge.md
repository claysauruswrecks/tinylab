---
type: concept
name: chan-welford-merge
created: 2026-12-26
source: frontier_physics_tinylab_llm_mechanisms.md §9.7
title: Chan-Welford Pairwise Merge and Downdate
updated: 2026-12-26
tags: [verification, verified, v2]
---

# Chan-Welford Pairwise Merge and Downdate

## Summary
Numerically stable formulas for merging and splitting running statistics (count, mean, sum of squared deviations). Used in Fold-KV v2 for bin merging and unmerging (unfold operations).

## Merge Formula
```python
def merge(a, b):
    m1, x1, M1 = a
    m2, x2, M2 = b
    m = m1 + m2
    d = x2 - x1
    return m, x1 + d * m2 / m, M1 + M2 + m1 * m2 / m * d**2
```

Returns (count, mean, M2) of the union of two blocks.

## Downdate
The inverse operation ◇⁻¹ removes a block from a merged bin. Used when Fold-KV unfolds a cold archive block back into exact keys/values.

## Verification
Reproduces direct mean and sum of squared deviations to 2e-16 / 1e-13. **Verified here.**

## Mapping to Known Mechanisms
- Welford's online algorithm for variance
- Parallel statistics computation
- Used in Fold-KV dyadic bin management
