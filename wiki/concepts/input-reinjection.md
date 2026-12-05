---
---
title: Input Re-Injection
created: 2026-09-24
updated: 2026-09-24
type: concept
tags: [architecture, looped-transformer, recurrent-depth, training]
sources: [raw/articles/looped-recurrent-transformers-2026.md]
confidence: high
state: draft
---

# Input Re-Injection

## Overview

Input re-injection is the practice of re-injecting the original token embedding (e) at every loop step in a looped Transformer. Without it, the shared transition forgets the input and later loops become an unconditioned dynamical system.

## Why It Matters

Formally, in a sandwich looped model:
- (e = P(x)) — prelude embeds input tokens
- (s_0 \sim \mathcal{N}(0, \sigma^2 I)) — initial state
- (s_i = R(e, s_{i-1})) for (i=1,...,r) — each loop step **re-injects e**
- (y = C(s_r)) — coda produces logits

The re-injection of (e) is **not cosmetic**. Without it, the shared transition becomes an unconditioned dynamical system that forgets the input.

## Boundary Operator

Q Labs proposes a boundary operator: (BO(h,e) = RMSNorm(h) + \alpha e), applied before each core pass and before the coda. This is input re-injection plus normalization, which is the same architectural instinct as Huginn's (R(e,s)) but usable inside an otherwise vanilla stack.

## Source-Centered State Evolution

Kim et al. (arXiv:2607.27656) make the re-injection theoretically clean by forcing exact anchor invariance so the shared block cannot drift the input-conditioned reference. This provides a formal guarantee that the looped state stays anchored to the original input.

## Implementation Notes

- Re-inject at every loop step, not just the first
- Use RMSNorm before re-injection (boundary operator pattern)
- Scale the re-injection term (\alpha) to match the residual scaling regime
- If a looped run diverges or later loops go idle, the first two knobs are DeepLoop residuals and a boundary/re-injection operator, not more width

## See Also

- [[looped-transformer]] — where re-injection appears
- [[sandwich-looping]] — the sandwich template uses re-injection
- [[deeploop]] — residual scaling for looped models
- [[recursive-reasoning]] — FPRM uses different state initialization
