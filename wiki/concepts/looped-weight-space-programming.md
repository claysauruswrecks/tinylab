---
type: concept
name: looped-weight-space-programming
created: 2026-12-26
source: frontier_physics_tinylab_llm_mechanisms.md §7
title: Looped Weight-Space Programming
updated: 2026-12-27
tags: [transformer, stability, attention, benchmark, model, token, moe]
---

# Looped Weight-Space Programming

## Summary
An approach where an LLM (Claude Opus 5.5) writes one step of a known algorithm directly into the weights of a transformer block. A looped transformer repeats the block R times, and R grows with the input size.

## Key Constructions
- **Exact lookup**: target token gets score 0, every other token −100 or lower → target gets weight ≥ 1 − n·e^{-100}
- **Snapping**: τ(z) = ReLU(z) − ReLU(z − 1), weights set so z ≥ 1.5 for "1" and z ≤ −0.5 for "0". Errors below 0.5 are erased every loop.

## Maze Model Results
- 19,936 weights, written in 39 minutes
- Solves **100% of 1,000 Maze-Hard test mazes**
- Gradient descent on same architecture solves **0%**
- Solves 100,000 × 100,000 maze, proved correct below 10^40 cells
- Nine benchmarks reach 100% at $1–$37 each

## Architecture
- Standard decoder layer (attention then MLP) with **normalization omitted**
- Weight-tied and looped block
- Inputs: tokens with character plus position embeddings
- Linear readout after last loop

## Limitation
"The approach needs a known algorithm, so it does not suit open-ended tasks such as language modeling."

## (ω, γ) Mapping
- "Distance mod 3" = 3-phase clock (ω = 2π/3)
- Snapping = γ (damping toward attractor)
- No LayerNorm: stability from built-in bounds

## Prior Art
- RASP (2106.06981), Tracr (2301.05062)
- Looped transformers as programmable computers (2301.13196, 1807.03819)
- arXiv 2612.41432 (LoopedWSP), code: mbzuai-oryx/LoopedWSP

## Related

- [[inkling-2-mini-thinkingless-wsp]] — contrasting WSP technique: static closed-form rank-1 stitches for reasoning-token reduction on a released looped MoE (zero-training, empirical) vs LoopedWSP's LLM-written algorithm programming (known-algorithm, benchmark)
