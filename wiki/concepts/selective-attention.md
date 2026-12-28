---
type: concept
name: selective-attention
created: 2026-12-26
source: frontier_physics_tinylab_llm_mechanisms.md §9.8
title: Selective Attention with Error Certificate
updated: 2026-12-26
tags: [correction, attention, verified]
---

# Selective Attention with Error Certificate

## Summary
A variant of Fold-KV attention where a switch η ∈ {0, 1} decides whether the folded tail is read at all. A computable KL leash L_g = log(Z⁺/Ẑ) provides an upper bound on the approximation error, with a vector norm bound on the output error.

## Key Properties
- Exact set I = H ∪ U (window + sinks + selected blocks)
- Folded blocks D stored as mean key/value with multiplicity |D|
- No variance correction (Δ_D = 0)
- Computable KL bound: 0 ≤ KL(p̂‖p^Q) ≤ L_g
- Output error: ‖ŷ − y^FP‖ ≤ ε_v + V_Δ · min{ψ₁(L_g + 2δ_g), ψ_η(L_g) + tanh(δ_g/2)}

## Bounds Used
- Pinsker: ψ₁(u) = min{√(u/2), √(1 − e^{−u})} (Bretagnolle–Huber)
- Logit error from quantisation: δ_g = 2‖x_g‖·ε_K

## Results
- TV bound never exceeds min(Pinsker, Bretagnolle–Huber) on 20,000 random pairs. **Verified here.**
- Box bound loosens with dimension: mean gap 0.53 (d=2), 4.58 (d=16), 16.5 (d=128) for 32 keys.
- **My inference**: at real head sizes (64–128) the leash is near-vacuous unless blocks are small or keys are tightly clustered.

## Rating
Bound is correct but may be loose in practice. Safe flag more than tight guarantee.

## Mapping to Known Mechanisms
- Fold-KV family (whyarethis, ChezRD, flowerornament)
- Pinsker's inequality
- Bretagnolle–Huber inequality
