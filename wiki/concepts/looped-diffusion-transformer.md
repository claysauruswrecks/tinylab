---
title: Looped Diffusion Transformer (Looped-DiT)
created: 2026-10-13
updated: 2026-10-13
type: concept
tags: [looped-diffusion-transformer, looped-dit, diffusion-transformer, deep-supervision, text-to-image]
sources: [raw/articles/lift-loop-flow-transformers.md]
related: [diffusion-transformer, lift-loop-flow-transformer, elastic-looped-transformers, deep-supervision, self-modulating-attention, text-to-image]
state: current
---
---

# Looped Diffusion Transformer (Looped-DiT)

## Definition

A diffusion Transformer that loops shared blocks inside each denoising step for text-to-image generation. Published by Chng, Chen et al. (arXiv:2609.40305, 30 Sep 2026).

## Key findings

- Naive looping fails: spatial detail erodes.
- Fix: deep supervision on intermediate loops + self-modulating attention.
- 260M looped model beats a ~6.5× larger model at ~4.9× lower inference compute on T2I benchmarks.

## Supervision

The flow-matching objective at every depth (full u* at each loop), not a fractional correction toward u*. This distinguishes it from LiFT's trajectory supervision.

## Relation to LiFT

| Aspect | Looped-DiT | LiFT |
|--------|------------|------|
| Supervision | Full u* at every depth | Fractional path (1-s)b + s u* |
| Anchor | Not specified | Model's own prelude prediction |
| Task | Text-to-image | Class-conditional ImageNet |
| Depth extrapolation | Not claimed | Strong (2→16 loops) |

LiFT's fractional targets are gentler than full-target deep supervision, enabling depth extrapolation without spatial detail erosion.

## One-sentence summary

Looped-DiT achieves 4.9× lower inference compute vs a 6.5× larger model via deep supervision + self-modulating attention, but uses full u* targets at every depth rather than LiFT's gentler fractional path supervision.

## See Also

- [[architecture-search-methodology]]
- [[diffusion-transformer]]
- [[flow-matching]]
