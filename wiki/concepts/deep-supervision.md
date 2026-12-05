---
title: Deep Supervision
created: 2026-10-13
updated: 2026-10-13
type: concept
tags: [deep-supervision, intermediate-layers, training-stability, looped-transformers]
sources: [raw/articles/lift-loop-flow-transformers.md]
related: [lift-loop-flow-transformer, iterative-supervision, looped-diffusion-transformer, elastic-looped-transformers, recurrent-depth]
state: current
---
---

# Deep Supervision

## Definition

Applying the training loss at intermediate layers or loop steps of a network, not just at the final output. Used to stabilize training and improve gradient flow in deep or recurrent architectures.

## Variants

- **Naive deep supervision:** each intermediate step predicts the same target as the final output (full u* at every depth).
- **Trajectory supervision (LiFT):** each step predicts a different point along a chord from an anchor to the target (fractional targets).
- **Intra-loop self-distillation (ELT):** each intermediate step distills from a detached full-depth teacher.

## Relation to LiFT

LiFT's trajectory supervision is a form of deep supervision but with structured targets. Naive deep supervision (full u* at every loop) works for Looped-DiT but degrades past training depth. LiFT's fractional targets (1-s)b + s u* are gentler and enable depth extrapolation.

## One-sentence summary

Deep supervision applies training losses at intermediate layers or loops; LiFT's variant uses structured fractional targets along a chord from an anchor to the final target, enabling depth extrapolation that naive deep supervision cannot achieve.

## See Also

- [[architecture-search-methodology]]
- [[diffusion-transformer]]
- [[flow-matching]]
