---
---
title: DeepLoop
created: 2026-09-24
updated: 2026-09-24
type: concept
tags: [architecture, looped-transformer, training, residual-scaling]
sources: [raw/articles/looped-recurrent-transformers-2026.md]
confidence: high
state: draft
---

# DeepLoop

## Overview

DeepLoop (Li, Zhang, Guo, Gu, Wang, arXiv:2607.13491) is a residual scaling method for looped Transformers that corrects the mistake of copying residual scaling rules from untied DeepNorm. In looped models with shared weights, gradients accumulate across visits, requiring different scaling exponents.

## The Correction

Naive looping often fails because residual scaling rules copied from untied DeepNorm assume each visit has its own parameters. DeepLoop corrects this:

- In untied DeepNorm: exponent is (1/4)
- In looped DeepNorm (shared weights): exponent must rise to **(1/2)**
- Sets (\alpha = (2N)^{1/2}), (\beta = (8N)^{-1/2}) for unrolled depth (N)

## Properties

- Keeps Post-LN DeepNorm structure
- Is neutral when no block is revisited (R=1)
- Helps as soon as recurrence is on (R≥2)
- Anyone training (R≥4) on a Post-LN stack should treat DeepLoop as default initialization, not an optional trick

## Why It Matters

Shared weights aggregate gradients across visits. The conservative aligned regime requires stronger residual scaling to prevent gradient explosion or vanishing. Without this correction, looped models can diverge or learn to halt early.

## See Also

- [[looped-residual-scaling]] — full comparison: DeepNorm, DeepLoop, Loop-μP, and compromise scaling (p=3/8), shallow (p=0.15)
- [[looped-scaling-analysis]] — empirical p-sweep on our model (d256, N=8): gradient flow, loss progression, model comparison
- [[looped-transformer]] — where DeepLoop applies
- [[input-reinjection]] — boundary operator is a related technique
- [[recursive-reasoning]] — FPRM uses different residual scaling
- [[curse-of-depth]] — training stability is key to depth scaling
