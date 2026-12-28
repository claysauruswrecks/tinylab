---
source_url: local ingest (no URL recorded)
ingested: 2026-11-01
sha256: 56a83eed8d74c6242f2b4cdb8e433fa11c0aa774d6fe346bd7596caf8990b469
---
# L2A: Learning When to Attend — Conditional Memory Access for Long-Context LLMs

Source: arXiv 2603.17484v2, presented at ICML 2026

Authors: Choudhary, Chattopadhyay, Zancato, Nunez, Trager, Xia, Soatto (Purdue / AWS Agentic AI)

## Key insight

Most tokens do not need global attention over the entire sequence and can rely on local context. L2A enables **token-wise conditional** long-range memory access — deciding **when** to invoke global attention, not just **what** to retrieve from it.

## Architecture

Each L2A layer consists of three modules:

1. **Local Attention** (SWA): All tokens are first processed by sliding window attention over the recent past.
2. **Router**: A learned function (linear projection + sigmoid, weights initialized to zero) decides per-token whether Global Attention is required.
3. **Global Attention**: Only tokens with routing decision d_t=1 invoke full-context attention. Tokens with d_t=0 bypass it and retain only local representations.

## Results

- Extends Qwen2.5 and Qwen3 models from **32K to 128K tokens**
- Matches performance of standard long-context training (CLP) to within **1.5–3%**
- Skips Global Attention for **~80% of tokens**
- Custom Triton kernels achieve **~2× training throughput** and **~10× speedup** over FlashAttention-2 at 90% sparsity
- Post-training pruning: layers with ≥95% global attention sparsity can drop to local-only cache (4K tokens), reducing KV cache by **up to 50%** at 128K with ≤1% performance loss

## Evaluation

Tested on HELMET (RAG, ICL, Cite, Re-rank), BabiLong (fact chaining, relational reasoning), MRCR benchmarks. Tested on Qwen2.5 1.5B and 7B, Qwen3 models.

## Key distinction

Existing sparse attention methods compute attention for every query over a sparsified set of past KV tokens (focus: **what** to access). L2A computes exact attention over the full context but only for a sparse subset of query tokens (focus: **when** to access).

## Relevance to M2R

L2A's router could replace M2R's fixed SWA/Linear layer assignment. Instead of layers 0-2 always being SWA and layers 3-5 always being Linear, a router could dynamically route each token to the appropriate branch based on whether it needs long-range retrieval.

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
