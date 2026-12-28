---
title: Fold-KV
created: 2026-12-26
updated: 2026-12-28
type: entity
tags: [multipole, reasoning, attention, hardware, memory, model]
sources: []
---
# Fold-KV

**Status:** research artifact (deployment hold)
**Author:** whyarethis / project-89
**GitHub:** [project-89/llama.cpp-fold](https://github.com/project-89/llama.cpp-fold) (MIT)
**Related:** SpinorMind, coherence-lattice

## Summary

Fold-KV is a long-context attention system that uses Barnes-Hut-style multipole binning to fold KV caches into a flat memory. It achieves constant memory usage regardless of context length, with the trade-off between lossy compression and exact recovery.

## Key Mechanisms

### Multipole Binning
- Keys are binned using LSH (Locality-Sensitive Hashing)
- Each bin stores: mean key, mean value, count, and rank-r covariance factor
- Attention over bins uses cumulant expansion:
  - Monopole: log N_b + β·q·μ_b (first-order approximation)
  - Quadrupole: monopole + ½β²·qᵀΣ_b q (second-order, more accurate)

### Lossy vs Reversible Modes
- **Lossy**: Keeps active KV flat W + O(log T) forever; drops arbitrary buried passkeys
- **Reversible**: Pairs flat active KV with exact key mirror; 100% exact buried-passkey recovery at 16K/64K/128K

### Performance (Gemma 4 26B-A4B, Q4_0, 12 bins)
- 422 t/s prefill
- 40.07 t/s decode
- 14.50 GiB RSS
- 3/3 (100%) exact verbatim buried-needle recovery up to 131,072 tokens (with --fold-unfold)

## Evidence Assessment

- **Verified here**: Monopole vs quadrupole log-mass error (M1 check). Quadrupole cuts error 6–25× when bins are coherent (R̄ ≥ 0.7). Stops helping at R̄ ≈ 0.5.
- **Self-disclosed defects**: Deployment hold on df1494949 — three runtime defects affecting position scaling, rollback, and model support
- **Negative results**: "adding Fold to linear RoPE saved cache space but failed to improve prediction loss over RoPE alone"
- **Author assertion only**: Most numerical claims without independent code

## tinylab Relevance

- **V1 (multipole bins)**: The same object as SpinorMind's multipoles and Fold-KV's bins — a cumulant summary of the past
- **Context extension**: Could be tested against CompositionModel's banded-SWA and NTK-aware interpolation
- **CPU inference**: Relevant for AMX reasoning work (Intel hardware)

## References

- README: [llama.cpp-fold README](https://raw.githubusercontent.com/project-89/llama.cpp-fold/main/README.md)
- Paper XX: [Paper XX markdown](https://github.com/jacksonjp0311-gif/cortex-artificial-cognition/blob/main/docs/PAPER_XX_ESCHER_ROPE_KV_AND_BRAIN_DIFFS.md)
- **Formal math layer (2026-12-27):** [[flat-inference-monoid-fold]] — binary-counter monoid formalization, SO(d) geometry, monoid inverse unfold, two-engine comparison, Lean 4 spine (project-89/Foundation)
- See also: [[spinor-mind]], [[coherence-lattice]], [[cirnosad]], [[tinylab_section14_survival]], [[flat-inference-monoid-fold]]
