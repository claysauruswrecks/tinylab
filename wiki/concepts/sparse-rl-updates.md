---
---
title: Sparse RL Updates
created: 2026-09-30
updated: 2026-09-30
type: concept
tags: [training, optimization, fine-tuning, alignment]
sources: [raw/articles/sparse-rl-updates-rl-techniques.md, raw/articles/score-centering-stabilizes-off-policy-rl.md]
confidence: high
state: draft
---

# Sparse RL Updates

## Overview

Sparse RL updates refer to techniques for applying reinforcement learning updates to only a subset of model parameters, rather than updating the full parameter set. This approach can reduce compute costs, improve stability, and enable more efficient fine-tuning.

## Key Findings

### Core Concepts

- **Parameter sparsity** — only update a fraction of parameters during RL fine-tuning
- **BF16 rounding effects** — sparse updates interact with mixed-precision training in complex ways
- **Learning rate sensitivity** — small RL learning rates often necessary, especially with sparse updates

### Implementation Notes

- **Gradient masking** — zero out gradients for parameters not selected for update
- **Selection criteria** — choose parameters based on gradient magnitude, importance, or random sampling
- **BF16 considerations** — rounding errors can accumulate differently with sparse vs dense updates

### Empirical Observations

- **Precision story** — BF16 rounding effects predates the current precision discussion
- **Learning rate scaling** — sparse updates may require different LR schedules than dense updates
- **Stability** — sparse updates can improve training stability by reducing update magnitude

## Related Concepts

- [[training-methods]] — general training approaches
- [[score-centering]] — additive correction for RL stability
- [[training-inference-mismatch]] — TIM definition and mitigation
- [[l3-cache-optimization]] — memory efficiency techniques

## References

- Source: Discord discussion, September 2026
- Mukherjee, Yuan, Hakkani-Tür, and Peng (May 202X) — empirical findings on precision
