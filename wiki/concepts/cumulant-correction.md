---
type: concept
name: cumulant-correction
created: 2026-12-26
source: frontier_physics_tinylab_llm_mechanisms.md §9.6
title: Cumulant Correction (Fold-KV Second-Order Term)
updated: 2026-12-26
tags: [correction, multipole, attention, method]
---

# Cumulant Correction (Fold-KV Second-Order Term)

## Summary
A second-order variance correction Δ_b in Fold-KV's bin attention that removes the mean bias from Jensen's inequality when averaging keys within a bin.

## Formula
```
Δ_b = (g_b / 2d) · q̃ᵀ · diag(S_b^{k2} / m_b − k̄_b²) · q̃
```

Where S_b^{k2}/m_b − k̄_b² is the per-channel key variance within the bin, and q̃ is the de-rotated query.

## Results
- At logit spread 0.5–1: removes mean bias (+0.002)
- At spread 3: overshoots (−0.91, worst 3.8)
- flowerornament's fix: apply only when small, Δ_ℓ = 1[σ²_ℓ ≤ ρ]·½σ²_ℓ

## What It Fixes
Jensen's inequality: log Σ exp(q·k) ≥ log N + q·k̄ (first-order bin). The gap is always ≥ 0. The variance term removes this bias at moderate spread.

## Reading Out Mean Value
Has 45–94% relative error unless attention inside the block is near-uniform. With one needle key in the block, exact log-mass is 28.6 vs 4.2 (first order) and 5.1 (second order): the needle is still gone.

## Mapping to Known Mechanisms
- Cumulant expansion in statistical mechanics
- Taylor series approximation of log-partition function
- Fast multipole method (2305.07185, 2107.11906)
