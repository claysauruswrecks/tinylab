---
title: Two-Speed Hybrid
created: 2026-12-26
updated: 2026-12-28
type: concept
tags: [transformer, byte-level, multipole, attention, verified, hybrid]
sources: []
---
# Two-Speed Hybrid

**Status:** core architecture hypothesis
**Domain:** LLM architecture design
**Origin:** §11 reconstruction of cirnosad/carbonbrain posts, refined in §14

## Summary

The two-speed hybrid is a LLM architecture with three speed tiers: a fast counting memory (bytes), a medium-speed multipole/binned attention (log T), and a slow looped core (exact attention on short windows). Each tier handles different context lengths and learning speeds.

## Architecture

### Tier 1: Fast Counting Memory (CPU)
- Hashed n-gram count tables + match model
- Updated per byte with no gradients (just counting)
- Grows as it reads, "heals" when re-run on data
- ~32 MiB hash table for a 1.55M-parameter net
- **bpb**: ~2.05 bits/byte on *War and Peace* (order 0–5 n-gram alone)

### Tier 2: Multipole Bins (CPU)
- Barnes-Hut-style binning of past keys/values
- Each bin: mean, count, covariance factor (rank-r)
- Attention via cumulant expansion: log N + β·q·μ + ½β²·qᵀΣq
- Unfold to exact keys only when bin coherence is low
- **Memory**: O(log T) instead of O(T)

### Tier 3: Slow Looped Core (GPU)
- ~1.5M-parameter int8 byte-level net
- Loops one shared block with (ω, γ) rotate-and-damp state
- Surprise-gated Householder memory writes
- Distilled from Tier 1 predictions during "sleep" phases

### Mixer
- PAQ-style weighted combination of all tiers
- p(x_t) = σ(Σ_i w_i(c_t)·logit_i)
- Weights chosen by small context c_t (partial byte, memory confidence, loop index)

## Evidence

- **Verified**: A 1.0 MiB context mixer alone gives 2.21 bpb and semi-coherent text
- **Verified**: Zero-parameter order-0–5 byte n-gram model gives 2.054 bpb on *War and Peace*
- **Verified**: Quadrupole multipole approximation cuts log-mass error 6–25× when bins are coherent
- **Verified**: Bonds that learn the drive converge faster than frozen bonds (LLG simulation)
- **NVIDIA Dory2.0** is the (ω, γ) recipe done at scale — best template for tinylab

## tinylab Relevance

- **CompositionModel** already has a looped transformer architecture — the "slow core" is built
- **lookup_ffn.py** already has hashed embeddings (arXiv 2403.07221) — could extend to n-gram counts
- **SSD block** could potentially be replaced with (ω, γ) complex recurrence
- **Banded-SWA** handles Tier 3 (short window) — Tier 2 (multipole bins) is the gap

## Related Work

- PAQ/cmix: context mixing achieves 1.17 bpb on enwik8 (cmix v21)
- Engram: hashed lookup as a separate axis of capacity at scale ([2601.07372](https://arxiv.org/abs/2601.07372)) — full treatment in [[memorization-reasoning-separation]] (U-shaped MoE-vs-Engram allocation law; verified abstract numbers)
- NVIDIA Dory2.0: elastic latent recurrence at 4B scale ([arXiv 2610.12582](https://arxiv.org/abs/2610.12582))

## See Also

- tinylab section 11 (reconstruction), [[tinylab_section12_technoshaman]], [[tinylab_section14_survival]]
- [[cirnosad]], [[fold-kv]], [[spinor-mind]]
