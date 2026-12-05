---
title: L2A — Conditional Memory Access
created: 2026-11-01
updated: 2026-11-01
type: concept
tags: [swa, conditional-routing, token-level-gating, icml-2026, dynamic-attention]
sources: [raw/articles/l2a-conditional-memory-access.md]
related: [sliding-window-attention, switch-attention, lo-go-token-level-local-global, m2r-architecture, hybrid-model]
state: current
---
---
# L2A — Conditional Memory Access for Long-Context LLMs

A layer that enables token-wise conditional long-range memory access — deciding **when** to invoke global attention, not just **what** to retrieve from it.

## Architecture

Each L2A layer:
1. **SWA** processes all tokens locally (recent past).
2. **Router** (linear + sigmoid, init=0) decides per-token whether global attention is needed.
3. **Global attention** activates only for tokens with routing decision d_t=1.

Tokens with d_t=0 bypass global attention entirely, retaining only local representations.

## Results

- Extends Qwen2.5/Qwen3 from 32K to **128K tokens**
- Matches continued long-context pretraining (CLP) to within **1.5–3%**
- Skips global attention for **~80% of tokens**
- **2× training throughput** via custom Triton kernels (10× speedup over FA-2 at 90% sparsity)
- Post-training pruning: ≥95% sparse layers → local-only cache (4K), **50% KV cache reduction** at 128K with ≤1% loss

## Evaluation

HELMET (RAG, ICL, Cite, Re-rank), BabiLong (fact chaining, QA1–QA5), MRCR. Models: Qwen2.5 1.5B/7B, Qwen3.

## Source

arXiv 2603.17484v2, ICML 2026. github.com/awslabs/hybrid-model-factory (Apache 2.0).

## Relevance to M2R

L2A's token-wise routing could replace M2R's fixed SWA/Linear layer assignment. Instead of layers 0-2 always SWA and 3-5 always Linear, a learned router could dynamically route each token to the appropriate branch based on long-range dependency needs.

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
