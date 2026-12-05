---
title: pi-Attention — Periodic Sparse Transformers
created: 2026-11-01
updated: 2026-11-01
type: concept
tags: [swa, sparse-attention, periodic-skips, online-attention, long-context]
sources: [raw/articles/pi-attention-periodic-sparse.md]
related: [banded-swa, sliding-window-attention, ring-attention, m2r-architecture]
state: current
---
---
# pi-Attention — Periodic Sparse Transformers

A sparse attention operator combining ring-local neighborhoods with deterministic periodic skips at stride π for efficient long-range modeling.

## Architecture

Online/streaming paradigm — never materializes a full-sequence mask:

1. **Local sweep:** Ring-local neighbors (window k) — standard FA kernels.
2. **Periodic gather:** Strided gathers at stride π (i-π, optionally i+π).
3. **Adaptive fusion gate:** Weights local vs skip-based context.

Skip attention: `A_i^π = softmax(Q_i K_{i-π}^T / sqrt(d_k)) V_{i-π}` (causal: only backward skips).

## Theory

- Receptive field growth: **O(kL + π log L)** vs **O(kL)** for plain RingAttention.
- Per-step cost: **O(k)** during streaming.

## Results

- **8.3% lower perplexity** than RingAttention
- **50% fewer GPUs** for same context length
- 4K–32K context lengths
- Head-level sparsity coordination improves effectiveness

## Source

arXiv 2511.10696v3.

## Relevance to M2R

Periodic skips could extend M2R's SWA receptive field. Adding deterministic access to tokens at fixed intervals (e.g., every 256 tokens) would increase effective context coverage without increasing window size.

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
