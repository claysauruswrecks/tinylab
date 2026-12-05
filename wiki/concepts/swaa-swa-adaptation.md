---
title: SWAA — Sliding Window Attention Adaptation
created: 2026-11-01
updated: 2026-11-01
type: concept
tags: [swa, fa-decode, training-inference-mismatch, emnlp-2026, sink-tokens]
sources: [raw/articles/swaa-swa-adaptation.md]
related: [sliding-window-attention, attention-sinks, streaming-llm, hybrid-model, fa-decode]
state: current
---
---
# SWAA — Sliding Window Attention Adaptation

A plug-and-play toolkit for adapting FA-pretrained models to SWA without costly retraining. Requires neither architectural modifications nor extensive training.

## Problem

Naively applying SWA to FA-pretrained models causes catastrophic long-context collapse due to training-inference mismatch. No single strategy recovers performance.

## Five synergistic strategies

1. **FA Decode:** SWA during prefilling, full attention during autoregressive decoding. "Read casually, think carefully."
2. **Sink preservation:** Permanently retain attention to first k tokens (extends StreamingLLM to prefilling stage via custom FA-2 kernel).
3. **Interleave FA/SWA layers:** Mix FA and SWA layers spatially (e.g., SWA on odd layers like Gemma-2).
4. **Chain-of-Thought:** Extended generation compensates for SWA-constrained prefilling.
5. **SWA fine-tuning:** Lightweight SFT on long-context data.

## Key finding

Individual methods are **insufficient**. Only synergistic combinations recover long-context performance. Optimal configurations achieve **30–100% inference speedups** with acceptable quality retention.

## Source

EMNLP 2026. github.com (SWAA toolkit).

## Relevance to M2R

SWAA's FA Decode strategy aligns with M2R's design: SWA layers handle prefill efficiently, Linear layers handle decode with position-agnostic context. SWAA validates this temporal separation of SWA and full-access attention.

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
