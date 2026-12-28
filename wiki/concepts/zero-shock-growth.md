---
type: concept
name: zero-shock-growth
created: 2026-12-26
updated: 2026-12-27
source: frontier_physics_tinylab_llm_mechanisms.md §6.3, §9.3
title: Zero-Shock Model Growth
tags: [model]
---

# Zero-Shock Model Growth

## Summary
Function-preserving model growth: adding layers initialized to the identity (zero-initialized residual branch) so the output does not change at the moment of growth. "Shock = 0.00e+00" is exactly what zero-init gives.

## Examples
- WalkureAlice: "online zero-shock growth 2L → 12L (shock = 0.00e+00)"
- cirnosad: "It grows this out as it trains, and you can just retrain it and it'll heal"
- SpinorFlow AI ([[designerofevery]], 2026-12-27): zero-shock isometric manifold embeddings on S²/S³ LLG spins — outgoing isolation + Seebeck–Faraday compensation + polar-column extension; reports |ΔL₀| < 1e-5 across 5 expansion modes → [[guided-capacity-expansion]]

## Mechanism
New layers are zero-initialized in the residual branch. At the moment of growth, the new layers compute identity, so the model output is unchanged. Training then fine-tunes the new parameters.

## Prior Art
- Net2Net (1511.05641)
- LLaMA Pro (2401.02415)
- Masked structural growth (2305.02869)

## Related: Different Time Constants
Per-channel γ spread: fast state (γ small, forgets quickly) next to slow state (γ near 1). In fast-weight terms: slow weights trained by gradient descent, fast weights written at inference (Ba et al. 2016, 1610.06258).
