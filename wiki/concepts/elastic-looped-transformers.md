---
title: Elastic Looped Transformers (ELT)
created: 2026-10-13
updated: 2026-10-13
type: concept
tags: [elastic-looped-transformers, looped-transformer, visual-generation, intra-loop-self-distillation, any-time-inference]
sources: [raw/articles/lift-loop-flow-transformers.md]
related: [looped-diffusion-transformer, lift-loop-flow-transformer, diffusion-transformer, intra-loop-self-distillation, any-time-inference, maskgit]
state: current
---
---

# Elastic Looped Transformers (ELT)

## Definition

Weight-shared looped transformers with Intra-Loop Self Distillation (ILSD) from a detached full-depth teacher, enabling any-time inference for visual generation. Published by Goyal, Agrawal et al. (arXiv:2604.09168, ECCV 2026).

## Method

- Weight-shared loops within each denoising step.
- ILSD: a detached full-depth teacher provides distillation targets for intermediate loop outputs.
- Any-time inference: stop at any loop count and get a valid output.

## Results

- Strong parameter reduction: reported FID 2.0 on ImageNet-256 under iso-inference compute in a MaskGIT setting.
- Also integrated with DiT.
- On image tasks, quality often worsens past the training loop count.
- Video (UCF-101) shows more extrapolation than images.

## Relation to LiFT

| Aspect | ELT | LiFT |
|--------|-----|------|
| Teacher | Detached full-depth teacher (ILSD) | None (self-anchor from prelude) |
| Supervision | Full target at each loop | Fractional path (1-s)b + s u* |
| Depth extrapolation | Limited (image) | Strong (2→16 loops) |
| Continuity | Discrete loop count | Continuous depth coordinate s ∈ [0,1] |

LiFT deliberately avoids self-distillation and instead assigns distinct path targets, enabling image-domain extrapolation that ELT struggles with.

## One-sentence summary

ELT uses intra-loop self-distillation from a detached full-depth teacher for any-time inference in visual generation, but quality often degrades past training loop count — LiFT's fractional path targets avoid this limitation without requiring a teacher.

## See Also

- [[architecture-search-methodology]]
- [[diffusion-transformer]]
- [[flow-matching]]
