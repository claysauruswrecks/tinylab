---
---
title: Recurrent Looped Transformer (RLT)
created: 2026-09-24
updated: 2026-09-24
type: concept
tags: [architecture, time-looping, recurrent-depth, test-time-compute]
sources: [raw/articles/looped-recurrent-transformers-2026.md]
confidence: high
state: draft
---

# Recurrent Looped Transformer

## Overview

Recurrent Looped Transformer (Zhang, Feng, Qin, September 2026) carries a high-level state from token `t` to token `t+1`, trading physical depth for time. The sequence length itself becomes unrolled depth.

## How it works

1. **Causal encoder:** Builds global KV cache over the full input sequence.
2. **Recurrent decoder:** Carries final hidden state and per-layer sliding-window cache across every prompt and response token.
3. Each token generation step reuses the previous token's hidden state as initialization.
4. Per-layer sliding-window cache maintains O(window) state instead of O(seq_len) KV cache.

Formally: `h_0 = Encoder(x)`, `h_{t+1} = Decoder(h_t, x_t)`, where `h_t` is carried across tokens.

**Example:** RLT with 5+3 split held perfect accuracy on 256-bit parity where a matched 8-layer Transformer fell to chance.

## Why it matters

- Scales compute by trading **time** for **depth** — each token generation step reuses computation.
- Memory-efficient: O(window) KV cache per layer instead of O(seq_len).
- Different axis from depth-looping: carries state across token boundaries rather than repeating within a token.
- Can be combined with depth-looping in the decoder recurrent blocks.
- Natural fit for long-context tasks and state-tracking problems.

## Training considerations

- Requires causal encoder to build initial global context before recurrent decoding begins.
- Sliding-window cache must be managed carefully — too small and long-range dependencies are lost.
- Training curriculum: start with short sequences, gradually increase length.
- Can be tested as a separate benchmark axis alongside depth-looping and latent-token looping.

## See Also

- [[recurrent-depth|Recurrent Depth]] — time-looping is the third of three axes
- [[looped-transformer|Looped Transformer]] — depth-looping (different axis)
- [[coconut-latent-cot|Coconut Latent-CoT]] — latent-token looping (different axis)
- [[test-time-compute|Test-Time Compute]] — scaling inference compute
