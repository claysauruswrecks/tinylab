---
type: entity
name: max-roisch
created: 2026-12-26
source: frontier_physics_tinylab_llm_mechanisms.md §8.6
title: max_roisch
updated: 2026-12-26
tags: [attention]
---

# max_roisch

## Summary
X user who ran 240+ experiments on an RTX 5080 comparing physics-inspired architectures to published mechanisms at 0.5B–1.5B scale. Reported findings were relayed by designerofevery.

## Key Findings
- **O(5) det=-1 reflections** solve S₅ state tracking at 100% vs 0–27% for DeltaNet/GRU
- **Double-sided delta** has a many-to-one failure mode (−7.6 pp)
- **Householder-WY kernel** achieves fp64 error ≤ 2e-14
- **Null-space continual learning** writes in 0.2s (25–27× faster than LoRA)
- Every gain maps to a published mechanism

## Label
Screenshot table. No code released.

## Mapping to Known Mechanisms
- Negative eigenvalues: 2411.12537
- DeltaProduct: 2502.10297
- DeltaNet WY: 2406.06484
- AlphaEdit null-space: 2410.02355
- Attention sinks + sliding window: StreamingLLM (2309.17453)
