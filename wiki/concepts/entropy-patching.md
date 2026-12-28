---
type: concept
name: entropy-patching
created: 2026-12-26
source: tinylab_section13_deep_jungle.md §13.1 (J5)
title: Entropy Patching
updated: 2026-12-26
tags: [byte-level, memory, token]
---

# Entropy Patching

## Summary
A compute-skipping strategy where the neural net is run once per entropy patch rather than once per byte. Low-entropy bytes (highly predictable) skip the net entirely. High-entropy bytes trigger net computation.

## Mechanism
- Compute byte-level entropy of the counting memory's predictions
- Group bytes into patches based on entropy threshold
- Run the neural net once per patch instead of once per byte
- Expected FLOP reduction: 3× fewer net FLOPs

## Results
- τ = 3 bits threshold: 4.0-byte patches, 25% of bytes, 67% of bits
- **Rating**: plausible

## Kill Rule
> 0.05 bpb loss at 3× fewer net FLOPs

## Mapping to Known Mechanisms
- Adaptive computation time (1603.08983)
- PonderNet (2107.05407)
- Mixture-of-Depths (2404.02258)
- Hapax induction-predictable token masking (2511.05743)
