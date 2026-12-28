---
type: concept
name: dory2-elastic-recurrence
created: 2026-12-26
source: frontier_physics_tinylab_llm_mechanisms.md §9.9
title: Dory2.0 Elastic Latent Recurrence
updated: 2026-12-26
tags: [distillation, attention, baseline, verified, memory, hybrid, model, bf16]
---

# Dory2.0 Elastic Latent Recurrence

## Summary
NVIDIA's Dory2.0 is a 4B parameter looped hybrid model with Gated DeltaProduct layers, NoPE attention, and elastic loop counts. It is the most well-executed example of the (ω, γ) lens at scale from a major lab.

## Architecture
- 4B dense hybrid: 52 layers (14 input + 24 shared recurrent + 14 output)
- 3-step Householder Gated DeltaProduct + NoPE Attention + ReLU²
- Loop count k ∈ {1, 2, 3, 4} chosen per request
- Contexts up to 256K

## Recipe
1. **Gated adaptive-delta state update**: s_i = s_{i-1} + β̂_i ⊙ (r_i − s_{i-1})
2. **Mixed loop counts** within each optimizer update
3. **Loop-index conditioning** on each pass
4. **Depth distillation**: more loops teach fewer loops
5. **Last-loop KV caching** so attention KV stays at one-loop size

## Results
- 1 loop: 0.52 points below non-looped baseline
- 4 loops: +7.25 points
- AIME25: 74.8 → 94.6
- SWE-bench Verified: 47.1 → 65.5

## (ω, γ) Mapping
- GDP layers = matrix-state (ω, γ) memory with Householder reflections (ω = π)
- NoPE because recurrent layers carry position
- Adaptive delta = per-token, per-channel relaxation (γ = 1 − β̂, ω = 0)
- Depth distillation = layer-level self-distillation

## Sources
- NVIDIA page: research.nvidia.com/labs/nemotron/dory2.0/
- arXiv: 2610.12582
- Open weights in BF16, NVFP4, GGUF
