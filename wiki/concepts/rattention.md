---
title: RATTENTION — Minimal SWA with Residual Linear Attention
created: 2026-11-01
updated: 2026-11-01
type: concept
tags: [swa, linear-attention, residual, minimal-window, ruler-benchmark]
sources: [raw/articles/rattention-minimal-window.md]
related: [linear-attention, sliding-window-attention, hybrid-model, m2r-architecture, vectorized-linear-attention]
state: current
---
---
# RATTENTION — Minimal SWA with Residual Linear Attention

A variant of local attention integrated with a Residual Linear Attention (RLA) module to capture out-of-window tokens, enabling small windows (w=512) to match full-attention performance.

## Architecture

- **SWA layer:** Standard sliding window attention.
- **RLA module:** Specialized linear attention for "residual tokens" beyond the SWA window.

RLA provides:
1. Constant-memory property (crucial for efficient decoding with SWA).
2. Better zero-shot length generalization vs SWA alone (less reliance on positional embeddings).

## Results

- 3B and 12B scale pretraining
- **w=512** consistently matches full-attention performance
- Superior Pareto tradeoff vs Gemma-2/Mistral (which use conservative w=4096)
- Enhanced long-context performance on RULER benchmark
- Open-sourced Pallas kernels and model code

## Source

arXiv 2506.15545.

## Relevance to M2R

Shows that small windows can match full attention when paired with the right residual mechanism. M2R's SWA layers (w=256) could potentially use even smaller windows if paired with a residual linear component, freeing capacity for Linear attention layers.

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
