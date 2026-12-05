---
title: MiniCPM-SALA — Hybridizing Sparse and Linear Attention
created: 2026-11-10
ingested: 2026-11-10
sha256: 84f295293ba053ff8a37e2e9adb9aeffbd404b764e196abd340925cef04b9065
---
# MiniCPM-SALA: Hybridizing Sparse and Linear Attention for Efficient Long-Context Modeling

**arXiv: 2602.11761v2** [cs.CL], 28 Feb 2026
**Authors:** MiniCPM Team (OpenBMB)
**Model:** https://huggingface.co/openbmb/MiniCPM-SALA
**Code:** https://github.com/OpenBMB/MiniCPM

## Abstract

A 9B-parameter hybrid architecture integrating sparse attention (InfLLM-V2) for high-fidelity long-context modeling with linear attention (Lightning Attention) for global efficiency. Uses a learned layer-placement procedure to integrate these mechanisms in a 1:3 ratio (25% sparse / 75% linear).

## Architecture

- **75% layers:** Lightning Attention (linear, O(N) global mixing)
- **25% layers:** InfLLM-V2 (sparse attention for distant-token retrieval)
- **HyPE:** Hybrid Positional Encoding to harmonize short and long context performance
- **Transformer-to-hybrid paradigm:** Architectural transformation on pre-trained weights, reducing training cost to ~25% vs training from scratch

## Results

- **9B model** scoring 89.37 on RULER at 128K context
- NoLiMa score at 128K: 23.86 (warning: context length ≠ single capability number)
- **3.5× inference speed** vs full-attention Qwen3-8B at 256K tokens (single A6000D GPU)
- Supports **1M token context** at inference (where Qwen3-8B OOMs)
- General capabilities comparable to full-attention models (knowledge, math, coding)

## Key Design Principle

```
Linear attention: maintain inexpensive global context
Sparse attention: retrieve selected distant token-level details
```

The sparse branch avoids making all long-range information pass through one fixed-size recurrent memory. The linear branch supplies inexpensive broad-context mixing.

## Relevance to Tiny Models

- Demonstrates that compressed global memory + selective token-level retrieval complement each other
- The 1:3 ratio is illustrative; the principle (not the exact ratio) transfers
- Transformer-to-hybrid paradigm could work for small models too (transform existing SWA+Linear into sparse+linear hybrid)

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
