---
title: Rectified Flow
created: 2026-10-13
updated: 2026-12-28
type: concept
tags: [rectified-flow, iterative-ot, straight-trajectory, flow-matching]
sources: [raw/articles/lift-loop-flow-transformers.md]
related: [flow-matching, stochastic-interpolants, consistency-models, mean-flow, lift-loop-flow-transformer]
state: current
---
---

# Rectified Flow

## Definition

An iterative method for straightening transport trajectories between a prior and data distribution, improving sampling efficiency. Published by Liu et al. (arXiv:2209.03003).

## Method

Start with a flow-matching model trained on straight-path interpolation (x_t = (1-t)x₀ + t x₁). Use the model to generate trajectories, then retrain on the straightened paths between endpoints. Iterate until trajectories are sufficiently straight.

## Relation to flow matching

Rectified flow is a refinement of basic flow matching. The straight-path interpolation is the simplest continuous optimal transport plan; rectified flow iteratively improves it. Both share the same velocity-field objective L_FM(θ) = E[||v_θ(x,t) - u*||²].

## One-sentence summary

Rectified flow iteratively straightens transport trajectories by retraining on generated paths, improving sampling efficiency over basic flow matching's straight-path interpolation.

## See Also

- [[architecture-search-methodology]]
- [[flow-matching]]
- [[lift-loop-flow-transformers]]
