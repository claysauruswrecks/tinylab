---
type: concept
name: folded-kv-v2
created: 2026-12-26
source: frontier_physics_tinylab_llm_mechanisms.md §9.7
title: Fold-KV v2 (ChezRD Revision)
updated: 2026-12-27
tags: [verification, correction, verified, math, v2, v1]
---

# Fold-KV v2 (ChezRD Revision)

## Summary
ChezRD's v2 revision of whyarethis's Fold-KV formula with several improvements: base-2 exponent trick, Hadamard rotation before quantization, 1-bit retrieval with LRU recency, and Chan-Welford pairwise merge/downdate for bins.

## Changes from v1
1. **Base-2 exponent**: 2^{α_d⟨q,k⟩ − m_t + σ} with α_d = log₂e/√d (FlashAttention-2 trick)
2. **Hadamard rotation**: U = (I ⊗ r^{-1/2}H_r)·diag(s) before quantizing to 5/4 bits (QuaRot)
3. **1-bit retrieval**: score blocks by sign(Uq) agreement with sign(ū_b), plus LRU recency bonus
4. **Chan-Welford merge/downdate**: pairwise (count, mean, M2) merge and its inverse ◇⁻¹

## Verification
- Chan merge and downdate reproduce direct mean and sum of squared deviations to 2e-16 / 1e-13. **Verified here.**
- dberget built C99 (NEON), Python, and Rust kernels cross-verified to 1e-16.

## flowerornament Variant
- RoPE angle wrapped as 2π(pω_m mod 1)
- Mask written as ω_m(B − 1) < 1/4
- Variance correction applied only when small: Δ_ℓ = 1[σ²_ℓ ≤ ρ]·½σ²_ℓ
- Power-of-two quantization scales

## Performance (M3 Pro, 262K context)
- 4-bit radar: 65 µs
- 1-bit XNOR+popcount + LRU: 16.5 µs (~0.5 ms over 32 layers on 8 cores)

## Mapping to Known Mechanisms
- FlashAttention-2 (2307.08691)
- QuaRot (2404.00456)
- Chan pairwise formulas for parallel statistics

## Related

- [[flat-inference-monoid-fold]] — the upstream formal math layer (binary-counter monoid, SO(d) geometry, monoid-inverse unfold); v2 formulas above are the ChezRD revision of this scheme
- [[fold-kv]] — system-level entity page
