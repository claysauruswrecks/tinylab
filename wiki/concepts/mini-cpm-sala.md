---
title: MiniCPM-SALA
created: 2026-11-10
updated: 2026-11-10
type: concept
tags: [hybrid, sparse-attention, linear-attention, long-context, transformer-to-hybrid, 9b, infllm-v2]
sources: [raw/articles/mini-cpm-sala.md]
confidence: medium
state: current
---
---
# MiniCPM-SALA

A 9B-parameter hybrid architecture integrating sparse attention (InfLLM-V2) for high-fidelity long-context modeling with linear attention (Lightning Attention) for global efficiency.

## Architecture

- **75% layers:** Lightning Attention (linear, O(N) global mixing)
- **25% layers:** InfLLM-V2 (sparse attention for distant-token retrieval)
- **HyPE:** Hybrid Positional Encoding for short+long context harmony
- **Learned layer-placement:** 1:3 sparse-to-linear ratio determined by algorithm, not hand-tuned

## Transformer-to-Hybrid Paradigm

Transforms pre-trained Transformer models into hybrid architectures via architectural transformation on pre-trained weights. Reduces training cost to ~25% vs training from scratch.

## Results

- 89.37 on RULER at 128K context
- 3.5× inference speed vs full-attention at 256K tokens
- Supports 1M token context at inference
- General capabilities comparable to full-attention Qwen3-8B

## Relevance to M2R

Demonstrates that compressed global memory + selective token-level retrieval complement each other. The principle (not the exact 1:3 ratio) transfers to tiny models. The transformer-to-hybrid paradigm could work for small models too.

## Caveats

- NoLiMa score at 128K is only 23.86 — context length ≠ single capability number
- GPU-focused (A6000D); CPU performance not reported
- 9B scale — not yet tested at tiny model sizes

## Related

- [[linear-attention]] — the linear component
- [[sliding-window-attention]] — SWA alternative for local mixing
- [[gated-deltanet-2]] — recurrent+SWA hybrid (closer to M2R's pattern)
- [[simplified-sparse-attention-gist-tokens]] — gist-token sparse access
- [[hybrid-model]] — M2R's existing V1 hybrid design
