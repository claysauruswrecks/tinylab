---
title: Sandwich Looping
created: 2026-09-24
updated: 2026-09-24
type: concept
tags: [architecture, looped-transformer, recurrent-depth, test-time-compute]
sources: [raw/articles/looped-recurrent-transformers-2026.md]
confidence: high
state: draft
---

# Sandwich Looping

## Overview

The sandwich pattern is the standard production template for looped Transformers: **prelude → shared core loops → coda**. It separates token-specific processing (prelude/coda) from state refinement (core), enabling depth extrapolation beyond training loops.

## Architecture

```
Input → [Prelude: P unique layers] → e → [Core: R repeated K times, re-injecting e] → s_r → [Coda: C unique layers] → logits
```

Where:
- (P) is typically 2–4 unique layers that embed tokens into latent space
- (K) is the shared core (often 2–4 unique blocks)
- (R) is the number of recurrent steps, sampled during training
- (C) is typically 2–4 unique layers that read final state to produce logits

## Key Design Decisions

**Input re-injection** at every loop step is essential. Without it the shared transition forgets the input and later loops become an unconditioned dynamical system. [[input-reinjection]]

**Randomized training depth** — sample (R) from a heavy-tailed distribution (log-normal + Poisson) so the model learns to handle variable unroll lengths. At inference, (R) can exceed the training mean, up to 64, for effective depth on the order of 100–130 unique-block applications.

**Truncated BPTT through depth** — backpropagate through the looped steps, enabling gradient flow across recurrence.

**System-level notes:**
- Synchronize one (R) per microbatch so workers do not idle
- Treat low-(R) as a speculative draft and continue the same state into high-(R) verification
- Share KV across recurrence because the weights are the same

## Variants

### Huginn-Style (Geiping et al.)
- 2+4+2 sandwich (Prelude 2, Core 4 blocks × R loops, Coda 2)
- 3.5B parameters
- Trained on ~800B tokens
- (R) sampled from heavy-tailed log-normal–Poisson
- At inference, (R) can reach 64 for effective depth ~100–130
- Adaptive early exit via second-order step-size criterion (Pappone et al.)

### Ouro-Style (Zhu et al.)
- 1.4B/2.6B models
- Fixed R=4 recurrent steps
- Trained on 7.7T tokens at internet scale
- Entropy-regularized objective for learned depth allocation
- Claimed to match much larger dense models on reasoning (knowledge manipulation, not storage)

### Nanbeige-Style (Nanbeige 4.2)
- 3B parameters
- Fixed R=2, 22-layer stack
- Trained from scratch on tens of trillions of tokens
- No router, no ACT
- Currently the highest-confidence "just ship two passes" recipe

## Early Exit

Adaptive early exit is possible because easy tokens converge sooner, but KL-based exiting is noisy. Pappone et al. (arXiv:2509.23314) replace it with a second-order step-size criterion that is more stable. However, add a second-order or entropy early-exit only after the fixed-(R) model is stable.

## Practical Recommendation

If the task is to add looping to a mid-size decoder with minimal risk:
1. Implement a 2+4+2 or 2+2+2 sandwich
2. Use input re-injection every loop
3. Randomize (R) in training
4. Use iterative-target or entropy-regularized loss rather than final-only loss
5. Start with R=2, then try R=4
6. Add early-exit only after the fixed-R model is stable

## See Also

- [[looped-transformer]] — the broader concept
- [[recurrent-depth]] — depth-looping is one axis
- [[input-reinjection]] — why re-injection matters
- [[iterative-supervision]] — training loop supervision
- [[huginn]] — Huginn-0125 implementation
- [[ouro]] — Ouro implementation
- [[curse-of-depth]] — why sandwich looping matters
