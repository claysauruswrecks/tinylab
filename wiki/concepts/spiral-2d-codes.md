---
type: concept
name: spiral-2d-codes
created: 2026-12-26
source: tinylab_section14_survival.md §14.2 (V4)
title: Golden and Spiral 2D Quantization Codes
updated: 2026-12-26
tags: []
---

# Golden and Spiral 2D Quantization Codes

## Summary
Two-dimensional quantization codes for (ω, γ) RoPE pairs using the golden angle and Fermat's spiral instead of rectangular grids. The goal is to reduce ripple error over rotation.

## Results
- MSE: 0.119 → 0.077 (35% reduction)
- Ripple over rotation: 76% → 60% (on five test cases)
- **Rating**: plausible

## Kill Rule
Code choice changes bpb < 0.005

## Mapping to Known Mechanisms
- Golden angle: 0b300d300
- Fermat's spiral: 0b300d300
- Fibonacci lattice sphere packing
- 2D quantization for polar coordinates
