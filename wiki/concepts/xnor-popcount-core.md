---
type: concept
name: xnor-popcount-core
created: 2026-12-26
source: tinylab_section13_deep_jungle.md §13.1 (J7)
title: XNOR-Popcount Neural Core
updated: 2026-12-26
tags: []
---

# XNOR-Popcount Neural Core

## Summary
A binary neural network core using XNOR operations and popcount instructions instead of floating-point MLPs. Expected to be 25× faster and 32× smaller than float32.

## Results
- 25× faster, 32× smaller than float32
- **Rating**: plausible

## Kill Rule
> 0.1 bpb worse than float MLP

## Mapping to Known Mechanisms
- XNOR-Net (1603.05279)
- BitNet b1.58 (2402.17764)
- Hyperdimensional computing / Vector symbolic architectures (2111.06077)
