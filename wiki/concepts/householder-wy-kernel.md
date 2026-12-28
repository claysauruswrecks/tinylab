---
type: concept
name: householder-wy-kernel
created: 2026-12-26
source: frontier_physics_tinylab_llm_mechanisms.md §8.3, §8.6
title: Householder-WY Kernel
updated: 2026-12-26
tags: [memory]
---

# Householder-WY Kernel

## Summary
An exact block unitary (UT) Householder-WY kernel for DeltaNet-style recurrent memory. The transition T = (I + strict_tril(BKKᵀ))⁻¹B achieves fp64 error ≤ 2e-14 and beats ALiBi by 44.5 PPL on a 60.6M-token one-shot test at 30M scale.

## Two Comparisons
1. **Pairwise LLG**: attention-like pairwise field, O(T²) memory
2. **Associative Householder-WY**: DeltaNet-style fixed-size memory, O(T) sequence length

## Results (designerofevery §8.1)
| Metric | Pairwise LLG | Householder-WY |
|--------|-------------|----------------|
| Params | 3.59M | 3.13M |
| Val 4× bpb | 0.790 | 0.783 |
| Test 4× PPL | 8.27 | 8.17 |
| K=16 PPL | 25.49 | 17.02 |
| VRAM @ T=512 | 3.61 GB | 2.16 GB |

## Failure Mode
Double-sided norm-bounded memory (I − vvᵀ)A(I − kkᵀ) has a many-to-one failure: writing a second key k₂ to the same value v erases the first association. Single-sided Householder-WY avoids this.

## (ω, γ) Mapping
- Eigenvalues: 1 on k⊥, (1 − β) along k
- γ = 1 − β along written key, ω = 0 unless β > 1

## Sources
- DeltaNet WY kernel (2406.06484)
- max_roisch: fp64 error ≤ 2e-14
- C10 check: 3.6e-15
