---
type: concept
name: exact-algebra-accumulators
created: 2026-12-26
source: tinylab_section14_survival.md §14.2 (V8)
title: Exact Algebra Accumulators (Z_n Organ)
updated: 2026-12-26
tags: [token]
---

# Exact Algebra Accumulators (Z_n Organ)

## Summary
Small exact group accumulators (Z_n phase counters) keyed by learned token classes, added as extra inputs to the mixer. They cover structured counting tasks that n-gram counts cannot: running parity, bracket depth, column position mod n, quote state.

## Mechanism
Learned token classes map to phases in Z_n. An accumulator tracks the running sum mod n exactly. This is not approximate — it is a mathematical invariant.

## Results
- On running sums mod 8, trained on length ≤ 3, tested on length 8:
  - Z_8 accumulator: **1.000 accuracy**
  - Linear softmax on token counts: 0.418 (train), 0.136 (test, chance 0.125)
- **Rating**: plausible

## Kill Rule
< 0.002 bpb on prose and code

## Mapping to Known Mechanisms
- Analytical core in language models
- Positional encoding alternatives to RoPE
- Exact computation vs approximate counting
