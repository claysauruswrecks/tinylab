---
type: concept
name: phase-coherence-mask
created: 2026-12-26
source: frontier_physics_tinylab_llm_mechanisms.md §9.6
title: Phase Coherence Mask (Fold-KV)
updated: 2026-12-26
tags: [model]
---

# Phase Coherence Mask (Fold-KV)

## Summary
A channel mask Π_B in Fold-KV that keeps RoPE channels where the block mean has high phase coherence. It is a low-pass filter on the ω (rotation) dimension: blocks where keys rotate fast average to nothing.

## Mechanism
For a block of B positions, the coherence of channel m is:
R_b = |sin(Bθ_m/2) / (B sin(θ_m/2))|

With B = 32 and d = 128:
- Π_B keeps 43/64 channels with R_b ≥ 0.90
- Drops channels with median R_b = 0.16

## (ω, γ) Lens
A block mean is a low-pass filter on ω. High-ω channels average to nothing. This is the Kuramoto order parameter: R_b measures how synchronized the phases are within a block.

## flowerornament's Fix
Wrapped RoPE angle as 2π(pω_m mod 1) to avoid float32 precision loss at large p. At p = 10⁶, θ = 0.866: naive computation is off by 0.016 rad; wrapping in higher precision leaves 1.8e-8.

## Mapping to Known Mechanisms
- Kuramoto model order parameter
- RoPE channel selection
- Phase synchronization in coupled oscillators
