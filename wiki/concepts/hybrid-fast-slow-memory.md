---
type: concept
name: hybrid-fast-slow-memory
created: 2026-12-26
source: tinylab_section13_deep_jungle.md §13.1 (J9), tinylab_section14_survival.md §14.4
title: Hybrid Fast/Slow Memory
updated: 2026-12-26
tags: [multipole, reasoning, hopfield, memory, hybrid, token]
---

# Hybrid Fast/Slow Memory

## Summary
A design where rotations carry position and transformation while least-squares (delta-rule) memories carry content. Three independent signals agree: whyarethis's switch to ridge maps, §13 C10, and V6 here.

## Mechanism
- **Delta rule for content**: S_t = S_{t-1}(I − β k kᵀ) + β v kᵀ
  - Stores key→value pairs exactly
  - O(1) per token, O(d²) memory
  - No rotation needed for content storage
  
- **Rotation for position**: (ω, γ) oscillators, RoPE, SU(2) states
  - Carry position information without explicit encoding
  - Enable recurrence without positional bias

## Results
- Delta recall 1.000 vs rotation 0.752 at K = 64
- **Rating**: plausible

## Kill Rule
No difference between content and position splits

## Three-Speed Hybrid (from §14.4)
1. **Counting memory**: exact, short-range, instant
2. **Multipole bins**: long-range, approximate, O(log T)
3. **Slow looped core**: reasoning

## Mapping to Known Mechanisms
- Fast weight programmers (2102.11174, 1610.06258)
- DeltaNet (2406.06484), Gated DeltaNet (2412.06464)
- DeltaProduct (2502.10297)
- nGPT (2410.01131)
- Modern Hopfield networks (2008.02217)
