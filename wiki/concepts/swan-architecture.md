---
title: SWAN Architecture
created: 2026-11-01
updated: 2026-11-01
type: concept
tags: [swa, no-positional-encoding, length-extrapolation, emnlp-2026, hybrid-architecture]
sources: [raw/articles/swan-nope-swa-interleaving.md]
related: [sliding-window-attention, no-positional-encoding, m2r-architecture, hybrid-model, context-window-extension]
---
# SWAN Architecture

A decoder-only Transformer that interleaves NoPE (no positional encoding, global attention) and SWA-RoPE (sliding window + rotary positional encodings) layers to achieve robust length extrapolation without long-context training.

## Architecture pattern

1 NoPE layer + 3 SWA-RoPE layers, repeated throughout the network.

- **NoPE layers:** Unrestricted global attention, no positional encodings. Develop implicit positional awareness through the causal mask.
- **SWA-RoPE layers:** Fixed window of 512 tokens with RoPE. Bounded inter-token distances = bounded rotation angles = inherently robust to arbitrary sequence lengths.

## Results

- Trained on 1,024-token sequences
- NIAH scores at **16× training length** without any long-context training
- Robust at **32× training length** with logarithmic attention scaling
- Computationally efficient: lower training cost, higher throughput than standard Transformer
- Adaptable to existing pretrained models with minimal continued training

## Dynamic attention scaling

Logarithmic scaling function `log_a(a + n)` applied to NoPE layer attention logits during inference. Improves NIAH from 0.171→0.957 at 8K context (Llama-3.1-8B base).

## Source

EMNLP 2026, main track. ACL anthology 2026.emnlp-main.123.

## Relevance to M2R

SWAN formalizes the interleaving principle: local positional structure (SWA-RoPE) + global context integration (NoPE) is the winning pattern. M2R's hybrid (3 SWA + 3 Linear) already follows this pattern, with Linear layers serving the same role as NoPE layers (position-agnostic, unrestricted context).
