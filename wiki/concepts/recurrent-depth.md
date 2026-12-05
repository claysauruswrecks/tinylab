---
---
title: Recurrent Depth
created: 2026-09-24
updated: 2026-09-24
type: concept
tags: [architecture, looped-transformer, recursive-reasoning, test-time-compute]
sources: [raw/articles/looped-recurrent-transformers-2026.md]
confidence: high
state: draft
---

# Recurrent Depth

## Overview

Recurrent depth is the umbrella concept for trading physical model depth for serial computation. It encompasses three distinct axes that should never be collapsed into one another. Understanding which axis a method operates on is essential for fair comparison.

## Three Axes

### 1. Depth-Looping (Looped Transformer)
Repeatedly apply a small physical stack of blocks within a single token's forward pass. A conventional decoder applies distinct blocks (L_1,...,L_n) once. A looped model applies a smaller stack (K) times for (R) rounds, giving unrolled depth N=KR.

**Example:** Huginn-0125 with K=6 blocks × R=32 loops = ~200 unrolled applications.

### 2. Latent-Token Looping (Coconut)
Feed the last hidden state back as the next input embedding, so depth grows across generated latent tokens rather than inside one token's forward pass. The model keeps a continuous thought that is not forced through the vocabulary bottleneck.

**Key distinction:** This is latent time, not latent depth. Coconut-style continuous thoughts are not a drop-in for block looping — they scale a different axis and need their own curriculum.

### 3. Time-Looping (Recurrent Looped Transformer)
Carry a high-level state from token (t) to token (t+1), trading physical depth for time. A causal encoder builds global KV, a recurrent decoder carries final hidden state and per-layer sliding-window cache across every prompt and response token, so sequence length itself becomes unrolled depth.

**Example:** RLT with 5+3 split held perfect accuracy on 256-bit parity where a matched 8-layer Transformer fell to chance.

## Why It Matters

Production depth of ordinary frontier LLMs is still roughly 60–126 unique layers. The live architectural movement is not 10,000 distinct layers. It is a small number of unique blocks executed more than once, sometimes with a router. Looping buys serial reasoning at fixed parameters, while MoE buys memory at fixed active FLOPs. The interesting 2026 systems combine both.

## Negative Results

- Small controlled studies still find width-matched vanilla models winning next-token loss when token budgets are unequal
- Final-only supervision prevents depth extrapolation
- ACT routers collapse without a deep-start prior
- Excess inference loops overthink
- Pre-LN stacks waste unique depth, so looping a cursed stack does not magically create usable depth

## See Also

- [[looped-transformer]] — depth-looping specifically
- [[coconut-latent-cot]] — latent-token looping
- [[recurrent-looped-transformer]] — time-looping
- [[test-time-compute]] — scaling inference compute
- [[curse-of-depth]] — motivation for recurrent depth
