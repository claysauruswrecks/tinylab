---
---
title: Coconut Latent-CoT
created: 2026-09-24
updated: 2026-09-24
type: concept
tags: [architecture, latent-token-looping, recurrent-depth, test-time-compute]
sources: [raw/articles/looped-recurrent-transformers-2026.md]
confidence: high
state: draft
---

# Coconut Latent-CoT

## Overview

Coconut (Hao et al., Meta FAIR, arXiv:2412.06769) loops the last hidden state back as the next input embedding, so depth grows across generated **latent tokens** rather than inside one token's forward pass. The model keeps a continuous thought that is not forced through the vocabulary bottleneck.

## How it works

1. Encode input sequence normally through a Transformer to get `h_T`.
2. Feed `h_T` back as the embedding for the next step (latent time step 1).
3. Generate next latent state from that embedding.
4. Repeat for L_latent latent steps.
5. At each latent step, optionally produce a verbalizable thought.
6. Coda layer reads final latent state → logits.

Formally: `s_0 = Encode(x)`, `s_{t+1} = Decoder(s_t)`, `y = Coda(s_{L_latent})`.

**Key distinction:** This is **latent time**, not **latent depth**. Coconut-style continuous thoughts are not a drop-in for block looping — they scale a different axis and need their own curriculum.

Later work builds on this axis:
- **Coconut** (Hao et al., Meta FAIR, arXiv:2412.06769) — original latent token looping paper
- **CODI** (Shen et al., EMNLP 2025, arXiv:2502.21074) — compresses CoT into continuous space via self-distillation; first implicit CoT to match explicit CoT on GSM8K at GPT-2 scale (43.7%)
- **SIM-CoT** (Wei et al., ICLR 2026, arXiv:2509.20317) — step-level supervision via auxiliary decoder; boosts Coconut +8.2%, CODI +3.0%; surpasses explicit CoT by +2.1% on GPT-2
- **LOTUS** — multi-chain latent token looping (parallel chains with pool attention)

## Why it matters

- Scales compute at inference time without increasing stored parameters (same as depth-looping).
- Continuous latent space is richer than discrete token space for thought reasoning.
- Compatible with both sandwich models and plain decoder stacks.
- Different axis from depth-looping: scales *across generated tokens* rather than *within a single token's forward pass*.

## Training considerations

- Supervise latent steps so they remain aligned with verbalizable CoT.
- Need curriculum on latent step count (randomize at train, fixed at eval).
- Does not benefit from iterative supervision in the depth-looping sense (each latent step is already a full forward pass).
- Better tested as a separate axis, not mixed with depth-looping.

## See Also

- [[recurrent-depth]] — latent-token looping is the second of three axes
- [[test-time-compute]] — scaling inference compute
- [[looped-transformer]] — depth-looping (different axis)
- [[recurrent-looped-transformer]] — time-looping (different axis)
