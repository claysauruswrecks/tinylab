---
title: Test-Time Compute
created: 2026-09-24
updated: 2026-09-24
type: concept
tags: [architecture, looped-transformer, test-time-compute, reasoning]
sources: [raw/articles/looped-recurrent-transformers-2026.md]
confidence: high
state: draft
---

# Test-Time Compute

## Overview

Test-time compute is the practice of increasing inference compute without increasing stored parameters. Looping is the primary mechanism: a small physical stack (K blocks) is repeated (R) times at inference, giving unrolled depth N=KR while stored parameters stay at K-layer scale.

## The Efficiency Frontier

On the research ladder that is not yet a product, three results set the current efficiency frontier:

1. **MoR (Mixture-of-Recursions)** — best documented way to spend fewer FLOPs per token inside a shared stack
2. **Untied-Grow + boundary operator** — strongest claim on pretraining scaling exponent, but stores more parameters
3. **DeepLoop** — best documented way to stop deep unrolls from being mis-initialized

## Scaling Inference Compute

Huginn demonstrates test-time compute scaling: at training, (R) is sampled from a heavy-tailed distribution (mean ~32). At inference, (R) can exceed the training mean, up to 64, for effective depth ~100–130 unique-block applications.

## Token-Adaptive Recursion

For serving FLOP-limited deployments, put a Mixture-of-Recursions router on the shared core and restrict deep-loop attention to active tokens. This allocates FLOPs per token adaptively. [[token-adaptive-recursion]]

## Negative Results

- Width-matched vanilla models still win next-token loss when token budgets are unequal
- Excess inference loops can overthink and degrade already-correct predictions
- KL-based adaptive exiting is noisy; second-order step-size criterion is more stable

## See Also

- [[looped-transformer]] — looping mechanism
- [[sandwich-looping]] — production template
- [[token-adaptive-recursion]] — per-token FLOP allocation
- [[curse-of-depth]] — motivation for test-time compute
- [[iterative-supervision]] — training for depth extrapolation
