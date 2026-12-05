---
---
title: Token-Adaptive Recursion
created: 2026-09-24
updated: 2026-09-24
type: concept
tags: [architecture, looped-transformer, test-time-compute, training]
sources: [raw/articles/looped-recurrent-transformers-2026.md]
confidence: high
state: draft
---

# Token-Adaptive Recursion

## Overview

Token-adaptive recursion assigns each token a variable recursion depth based on a lightweight router, rather than applying a fixed number of loops to all tokens. This is the best FLOP allocation strategy per token and sits on a better perplexity–throughput Pareto frontier than vanilla and earlier recursive baselines at matched training FLOPs.

## Mixture-of-Recursions (MoR)

The cleanest efficiency paper in the adaptive family (Bae et al., arXiv:2507.10524):

1. A shared stack is reused
2. A lightweight router assigns each token a recursion depth
3. Attention and KV cache at deep recursions are restricted to still-active tokens
4. A KV-sharing variant reuses first-recursion keys and values to cut memory

From 135M to 1.7B, MoR sits on a better perplexity–throughput Pareto frontier than vanilla and earlier recursive baselines at matched training FLOPs.

## Related Router Methods

- **AdaPonderLM** — adaptive depth routing
- **Think-at-Hard** — depth adaptation at hard examples
- **Skip-or-Loop** — test-time depth adaptation
- **MoDr** — turns Huginn's single chain into LoRA-gated multiple latent branches

## ACT Warning

Adaptive Computation Time (ACT) remains theoretically elegant and empirically brittle. Several 2026 notes report a "router trap" in which a bad halt-bias initialization collapses ponder depth. If an agent implements ACT:
- Invert the halt bias to a deep-start prior
- Warm up the ponder penalty

For production routing, MoR-style token routers with KV restriction are more operational than classical ACT.

## See Also

- [[looped-transformer]] — where token-adaptive recursion applies
- [[test-time-compute]] — FLOP allocation strategy
- [[curse-of-depth]] — why adaptive depth matters
