---
---
title: Nanbeige 4.2
created: 2026-09-24
updated: 2026-09-24
type: entity
tags: [model, looped-transformer, recurrent-depth, cpu-native]
sources: [raw/articles/looped-recurrent-transformers-2026.md]
confidence: high
state: draft
---

# Nanbeige 4.2

**Paper:** arXiv:2607.22083, 2026
**Type:** Production looped Transformer

## Overview

The "boring production variant" of sandwich looping. Currently the highest-confidence "just ship two passes" recipe.

## Architecture

- 3B parameters
- 22-layer stack
- Fixed R=2 (run the model twice)
- No router
- No ACT (Adaptive Computation Time)

## Why It Matters

The absence of complexity is the signal. No dynamic routing, no learned halting, no entropy regularization. Just: train a normal-looking Transformer from scratch on tens of trillions of tokens, then run it twice. This simplicity makes it:
- Easier to train
- Easier to serve
- Easier to debug
- Easier to deploy

## Practical Implication

For a small CPU-native model like our M2R line, the simplest viable loop depth to try is R=2 with a short stack (K=2–4 layers). The Nanbeige approach suggests we should not over-engineer the routing/halting logic initially.

## See Also

- [[sandwich-looping]] — the architecture pattern
- [[looped-transformer]] — the broader concept
- [[token-adaptive-recursion]] — MoR-style alternative (more complex)
- [[m2r-architecture]] — our current design target
