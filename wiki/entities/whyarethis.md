---
title: whyarethis
created: 2026-12-26
updated: 2026-12-26
type: entity
tags: [multipole, verified, memory, token, model]
sources: []
---
# whyarethis

**Status:** active contributor
**Platform:** X (@whyarethis)
**Domain:** Physics-inspired LLM architectures, Fold-KV long context, Lean theorem proving
**GitHub:** project-89 (coherence-lattice, coherence-llm, llama.cpp-fold)

## Summary

whyarethis is the primary author behind the "SpinorMind" replication effort and Fold-KV long-context system. They work closely with cirnosad and have contributed several independently verified mechanisms. They also maintain a large Lean theorem proving effort (3,600+ theorems) around oscillator physics and self-organization.

## Key Contributions

### Fold-KV Long Context
- **Fold-KV**: A system that folds KV caches using Barnes-Hut-style multipole binning, achieving flat memory at 1M+ tokens
- **Lossy vs reversible**: Lossy folding keeps active KV flat W + O(log T); reversible unfold gives 100% exact buried-passkey recovery at 16K/64K/128K
- **Cumulant reading**: MonoidFold (floor) is algebraically identical to coherence-damped K-Attention — keeping R̄_b preserves the exact 1st-order cumulant lower bound
- **1M token results**: 422 t/s prefill, 40.07 t/s decode, 14.50 GiB RSS with 12 bins on Gemma 4 26B-A4B (Q4_0)
- **Deployment hold**: The coherence-lattice README notes three runtime defects (position scaling, rollback, model support)

### Ridge Maps for Molecular Steering
- Swaps global Procrustes rotations for tiny linear ridge maps into 1D/2D subspaces
- Reports 46.6% and 29.7% baseline-subtracted 8-way accuracy on 600 unseen molecules
- Independent agreement with §13 C10: rotations for transformations, least squares for facts

### LLG / Living Bonds
- Claims the Landau–Lifshitz–Gilbert equation governs brain dynamics
- "Living bonds" (adaptive coupling) beat frozen magnetism
- Verified: frozen bonds stay stuck (+0.25 overlap), bonds that learn the network's own state also stay stuck (+0.25), bonds that simply decay reach target in 35 steps, bonds that learn the drive reach it in 26 steps

## Evidence Assessment

- **Verified here**: Fold-KV multipole approximation (monopole vs quadrupole), LLG "living bonds" simulation, softmax centering identity
- **Could not assess**: Lean theorem count (403 on GitHub API), most numerical claims without code
- **Self-disclosed negatives**: "0/6 clean dec" on knife-edge tests; Fold added to linear RoPE saved cache space but failed to improve prediction loss

## Connections to tinylab

- **V1 (multipole bins)**: SpinorMind's multipoles and Fold-KV's bins are the same object — a cumulant summary of the past
- **V6 (golden-twisted polar codes)**: 2D code for (ω, γ) channel pairs
- **W1 (rotation limit)**: Once the true map has any shear, a rotation has an error floor
- **Fold-KV at 1M tokens**: Relevant for CompositionModel context extension testing

## References

- GitHub: [project-89/coherence-lattice](https://github.com/project-89/coherence-lattice), [project-89/coherence-llm](https://github.com/project-89/coherence-llm), [project-89/llama.cpp-fold](https://github.com/project-89/llama.cpp-fold)
- X posts: [2135964784529179126](https://x.com/whyarethis/status/2135964784529179126), [2136467861401190670](https://x.com/whyarethis/status/2136467861401190670), [2136660983359869416](https://x.com/whyarethis/status/2136660983359869416)
- See also: [[spinor-mind]], [[fold-kv]], [[coherence-lattice]]
