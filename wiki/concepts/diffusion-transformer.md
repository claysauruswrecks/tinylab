---
title: Diffusion Transformer (DiT)
created: 2026-10-13
updated: 2026-10-13
type: concept
tags: [diffusion-transformer, dit, visual-generation, latent-diffusion, ada-ln-zero]
sources: [raw/articles/lift-loop-flow-transformers.md]
related: [flow-matching, lift-loop-flow-transformer, latent-diffusion, looped-diffusion-transformer, dit-air, ada-ln-zero, patch-embedding]
state: current
---
---

# Diffusion Transformer (DiT)

## Definition

A Transformer-based architecture for diffusion/flow-matching generative models, operating on latent space tokens rather than pixel space. Published by Peebles & Xie (ICCV 2023, arXiv:2212.09748).

## Architecture

- Operates on SD-VAE latents (Rombach et al., arXiv:2112.10752), patch size 2.
- Class conditioning via adaLN-Zero style conditioning (adaptive layer normalization with learned scaling/shift/gate).
- Standard configs:
  - DiT-B/2: ~130 M params, 12 blocks
  - DiT-L/2: ~458 M params, 24 blocks
  - DiT-XL/2: ~675 M params, 28 blocks

## Relation to LiFT

LiFT reuses the DiT block design but shares the core blocks across loops, partitioning the model into prelude/core/coda. The core blocks retain DiT adaptive normalization and residual gates.

## Efficiency variants

- **DiT-Air** (Chen et al. 2025): layer sharing inside diffusion transformers, efficiency-oriented, without LiFT's trajectory targets.
- **Looped-DiT** (Chng et al., arXiv:2609.40305): loops shared blocks inside each denoising step for text-to-image.

## One-sentence summary

DiT is the Transformer backbone for diffusion/flow-matching models operating on latent tokens; LiFT reuses its block design with weight sharing across loops and trajectory supervision.

## See Also

- [[architecture-search-methodology]]
- [[diffusion-transformer]]
- [[flow-matching]]
