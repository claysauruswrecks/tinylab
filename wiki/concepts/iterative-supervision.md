---
---
title: Iterative Supervision
created: 2026-09-24
updated: 2026-09-24
type: concept
tags: [training, looped-transformer, recursive-reasoning]
sources: [raw/articles/looped-recurrent-transformers-2026.md]
confidence: high
state: draft
---

# Iterative Supervision

## Overview

Iterative supervision (also called process supervision or iterative-target supervision) applies loss at every loop step in a looped Transformer, not just at the final loop. This is the highest-leverage training detail and the one most implementations get wrong.

## The Problem with Final-Only Loss

If loss is applied only after the final loop, the model learns to halt at the trained (R) and depth extrapolation dies. The model has no incentive to produce useful intermediate states because only the final output matters for training.

## The Solution: Supervise Every Loop

If every loop is supervised against the partial result that should exist at that depth, the same weights keep iterating past the training horizon. Independent small-scale work (recurrent-depth-ttc) reports chain-task accuracy holding to about (24×) trained loop count under iterative targets and collapsing at the trained count under final-only loss.

## Implementation Rules

1. **Randomize (R) in training** — sample loop counts from a distribution so the model learns variable depth
2. **Supervise intermediate states** — apply loss at every loop step against the target that should exist at that depth
3. **Cap inference (R)** — use a second-order or entropy exit, but do not assume monotonic gains past the trained distribution
4. **Do not assume monotonic gains** — too many extra loops can degrade already-correct predictions (overthinking)

## Related Work

- **LoopFormer** (arXiv:2602.11451) — trains variable-length trajectories with shortcut-consistency so short loops stay informative and long loops continue to refine
- **Kohli et al.** (arXiv:2604.07822) — show systematic generalization in recurrent-depth models emerges through a three-stage grokking path, and flag overthinking
- **Ouro** (arXiv:2510.25741) — uses entropy-regularized objective for learned depth allocation

## See Also

- [[looped-transformer]] — where iterative supervision applies
- [[sandwich-looping]] — Huginn/Ouro use randomized training depth
- [[curse-of-depth]] — motivation for proper depth training
- [[test-time-compute]] — why depth extrapolation matters
