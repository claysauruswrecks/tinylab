---
title: Curse of Depth
created: 2026-09-24
updated: 2026-09-24
type: concept
tags: [architecture, looped-transformer, transformer, training]
sources: [raw/articles/looped-recurrent-transformers-2026.md]
confidence: high
state: draft
---

# Curse of Depth

## Overview

The curse of depth describes the phenomenon where in Pre-LN LLMs the later half of the stack often contributes little useful computation. Output variance grows with depth and block Jacobians collapse toward identity, making nominal depth ineffective. This is the primary motivation for looped Transformers: keep a short physical stack whose layers stay in the useful regime, then spend serial compute by revisiting them.

## Key Finding

Sun et al. (arXiv:2502.05795) showed that in Pre-LN LLMs, the later half of the stack often contributes little because output variance grows with depth and block Jacobians collapse toward identity. This means many of the 60–126 unique layers in frontier LLMs are essentially free compute with diminishing returns.

## Why Looping Works

Looping is the other attack on depth waste. Instead of adding more unique layers that operate in the collapsed regime:
- Keep a short physical stack (K=2–6 layers)
- Ensure layers stay in the useful regime (before Jacobian collapse)
- Spend serial compute by revisiting them (R times)
- The effective depth (N=KR) can match or exceed stacked models while using fewer stored parameters

## Implications

- Pre-LN stacks waste unique depth, so looping a cursed stack does not magically create usable depth
- The sweet spot is a short stack of layers that are still useful, not a deep stack of collapsed layers
- Looping buys algorithmic depth (Saunshi et al. ICLR 2025) rather than knowledge capacity
- Depth-growth papers (MIDAS; arXiv:2512.08819) try to make nominal depth usable. Looping is an alternative approach

## Connection to Training-Inference Mismatch

The curse of depth interacts with [[training-inference-mismatch]] because models trained on fixed-depth stacks learn representations that depend on depth. Looping at inference breaks this assumption unless trained with randomized depth and iterative supervision.

## See Also

- [[looped-transformer]] — looping as the solution to depth waste
- [[recurrent-depth]] — trading physical depth for serial compute
- [[test-time-compute]] — scaling inference via looping
- [[training-inference-mismatch]] — depth distribution mismatch
- [[iterative-supervision]] — how to train so depth extrapolates
