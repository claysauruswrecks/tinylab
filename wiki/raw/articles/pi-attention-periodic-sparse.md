---
source_url: local ingest (no URL recorded)
ingested: 2026-11-01
sha256: 901baea089c9e7a8f773c4d8405e8ac82b2c2fde3520e0922464f2b1cea27879
---
# pi-Attention: Periodic Sparse Transformers for Long-Context Modeling

Source: arXiv 2511.10696v3, 2025

## Key insight

RingAttention's local windows have limited receptive fields. pi-Attention adds **deterministic periodic skips** at fixed stride π to enable efficient long-range modeling with linear per-step cost.

## Architecture

Each pi-Attention layer computes attention on a streaming working set:

1. **Local sweep:** Ring-local neighbors (window size k) — same kernels as RingAttention.
2. **Periodic gather:** Strided gathers at stride π (positions i-π and optionally i+π for bidirectional).
3. **Adaptive fusion gate:** Learns to weight local vs skip-based context.

The skip attention computes: `A_i^π = softmax(Q_i K_{N_π(i)}^T / sqrt(d_k)) V_{N_π(i)}` where N_π(i) = {i-π} for causal decoding.

## Theory

- Receptive field growth: **O(kL + π log L)** vs **O(kL)** for RingAttention.
- Per-step cost: **O(k)** — constant during streaming.
- The parameter π is a positive integer controlling the long-range fetch period — not the mathematical constant.

## Results

- 8.3% lower perplexity than RingAttention
- 50% fewer GPUs for the same context length
- Tested across 4K–32K context lengths
- Consistent gains on language modeling, Long Range Arena, and efficiency profiling
- Head-level sparsity coordination improves effectiveness

## Implementation

Online/streaming paradigm — never materializes a full-sequence mask. At each step t, streams a working set of local neighbors plus a π-indexed long-range partner, fuses adaptively on the fly.

## Relevance to M2R

pi-Attention's periodic skips could be applied to M2R's SWA layers to give each SWA layer deterministic access to tokens at fixed intervals, effectively increasing the receptive field without increasing window size.

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
