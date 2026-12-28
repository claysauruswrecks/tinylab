---
type: concept
name: kuramoto-hebbian-coupling
created: 2026-12-26
source: frontier_physics_tinylab_llm_mechanisms.md §8.5
title: Kuramoto-Style Hebbian Coupling
updated: 2026-12-26
tags: [verified, memory, model]
---

# Kuramoto-Style Hebbian Coupling

## Summary
A learnable graph coupling formula posted by whyarethis that uses the von Mises order-parameter function R_G = I₁/I₀ (modified Bessel functions) as a Hebbian learning rule.

## Formula
```
K̇_ab = η(c_ab R_G(K_ab) − 2K_ab/r_ab)
R_G(K) = I₁(K) / I₀(K)
```

Where c_ab is a connectivity term and r_ab is a distance.

## Mapping
- R_G = I₁/I₀ is the von Mises order parameter from Kuramoto model
- Closely related to AKOrN (2410.13821) plus classic mean-field theory
- Untested in any posted run

## whyarethis's Full Equation Set
- Output: |y_i⟩ = A_t|ψ_i⟩ + C_(t,i)|F(q_i)⟩ + Σ_a w_a(q_i)|r_a⟩_t
- Memory: norm-bounded fast-weight A_t with ‖A_t‖_op ≤ 1
- Coupling: Kuramoto-style Hebbian with R_G
- Routing: softmax over prototypes (slot memory)
- Rotation: Cayley transform in plane of a and b (same as MarsMV4)

## Failure Mode
Writing a second key k₂ to the same value v erases the first association (many-to-one failure, −7.6 pp). Verified here (C10).
