---
title: INTRA — Interleaved Non-contiguous Token spaRse Attention
created: 2026-11-10
updated: 2026-11-10
type: concept
tags: [sparse-attention, static-pattern, scatter-gather, interleaved, hardware-aware, nyu-2026]
sources: [raw/articles/intra-interleaved-sparse-attention.md]
related: [lo-go-token-level-local-global, simplified-sparse-attention-gist-tokens, mini-cpm-sala, gated-deltanet-2, sliding-window-vs-linear-attention]
state: current
---
---
# INTRA — Interleaved Non-contiguous Token spaRse Attention

Static sparse attention using complementary Scatter/Gather relay groups for global reachability without recurrent memory. NYU, October 2026.

## Architecture

INTRA replaces direct all-to-all sparse coverage with **relay communication paths**:

1. **Scatter layers:** Same-position tokens across neighborhoods form groups; each group has one representative per neighborhood.
2. **Gather layers:** Reconnect Scatter channels in subsequent layers with complementary partitioning.
3. **Two-layer reachability:** If every Scatter group intersects every Gather group, any source can reach any target in two layers.

## Hardware Design: CQS

Computational Query Set (CQS) constraints for FlashAttention-style execution:

- **Coverage:** Union of all CQSs covers all query tokens
- **Structured indexing:** Key indices from structured mappings (not input-dependent)
- **Dense shared-memory packing:** Non-contiguous tokens packed for efficient compute
- **Scatter-back:** Results written to original token positions

## Results

| Model | Speedup | Notes |
|-------|---------|-------|
| FLUX.1-dev (2K) | 1.53× | After LoRA self-distillation, better quality than CLEAR |
| Wan2.2-TI2V-5B | 1.43× | 704×1280, 121 frames; 1.88× DiT forward at 241 frames |
| LLaMA-3.1-8B | 3.6–8.4× | vs MoBA on attention-only benchmarks |
| LLaMA-3.1-8B | 7.3–10.4× | vs density-constrained NSA |

## Relevance to M2R

INTRA provides **direct token-level long-range paths** without recurrent memory capacity limits. This is a third option between:

- **Recurrent state** (Gated DeltaNet-2): bounded memory, linear scaling, compressed history
- **Sparse softmax** (LoGo): exact full-context access, O(mN) cost for selected queries
- **Static sparse relay** (INTRA): exact token-level access, no recurrent state, no per-token routing overhead

For M2R's 64-token-window setup, INTRA-style relay groups could replace recurrent state while providing provable global reachability through complementary layer interleaving.

## Tradeoffs vs Alternatives

- **vs LoGo:** INTRA is static (no learned gating); LoGo is dynamic per-token routing. INTRA needs no training; LoGo requires coupled branches.
- **vs SSA/Gist Tokens:** INTRA uses explicit token-level relay; SSA uses learned gist summaries. INTRA preserves exact token values; SSA compresses via summaries.
- **vs MiniCPM-SALA:** INTRA uses static interleaved patterns across layers; SALA uses per-layer static assignment. Both avoid recurrent state.
- **vs Gated DeltaNet-2:** INTRA preserves exact token-level access; DeltaNet-2 compresses history into bounded recurrent state. INTRA needs GPU for sparse kernel; DeltaNet-2 works on CPU.

## See Also

- [[architecture-search-methodology]]
- [[no-positional-encoding]]
- [[yarn-rope-extension]]
