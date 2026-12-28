---
type: concept
name: telegraph-equation-model
created: 2026-12-26
source: frontier_physics_tinylab_llm_mechanisms.md §9.5
title: Telegraph Equation Model (Bioelectric Pattern Recovery)
updated: 2026-12-26
tags: [lyapunov, energy, model]
---

# Telegraph Equation Model (Bioelectric Pattern Recovery)

## Summary
A preprint by Roy Herbert on temporal continuity and bioelectric pattern recovery. The key finding is that a Maxwell-Cattaneo current relaxation time τ turns diffusion (pure decay) into a damped oscillator (decay + rotation).

## Two Theorems
1. **Pattern recovery theorem**: Linearise tissue-voltage dynamics around a target pattern. If capacitance > 0, conductivity is positive definite and the spatial operator has a positive spectral gap, then a recovery energy decreases monotonically. This is a standard Lyapunov statement: all eigenvalues inside the stable region (γ < 1).

2. **Telegraph branch**: With Maxwell-Cattaneo current law (relaxation time τ), voltage obeys a damped wave (telegraph) equation with finite propagation speed.

## (ω, γ) Lens
Modes of τu_tt + u_t = D u_xx solve τλ² + λ + Dk² = 0.
- τ = 0: eigenvalues are real (pure decay, γ only)
- τ > 0: eigenvalues become complex (decay + rotation) once k > 1/(2√(τD))
- At τ = 0.05, D = 1: threshold is k = 2.24; k = 4 gives λ = −10 ± 14.8i

## Relevance to LLMs
None stated. No ML claim, code, or result. Label: author assertion only (a physics/biology preprint).

## Source
Zenodo preprint, 2026-07-13, DOI 10.5281/zenodo.21347517
