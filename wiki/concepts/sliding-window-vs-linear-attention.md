---
title: Sliding-Window Attention vs Linear Attention
created: 2026-10-06
updated: 2026-11-01
type: concept
tags: [swa, linear-attention, attention-sinks, streaming-llm, kv-cache, long-context, zero-training, jolicoeur-martineau, emnlp-2026, swaa, l2a, switch-attention, lo-go, gated-delta, mini-cpm-sala, simplified-sparse-attention]
sources: [raw/articles/sliding-window-beats-linear-attention.md, raw/articles/swaa-swa-adaptation.md, raw/articles/l2a-conditional-memory-access.md, raw/articles/switch-attention.md, raw/articles/lo-go-token-level-local-global.md, raw/articles/hybrid-architectures-analysis-2026.md, raw/articles/gated-deltanet-2.md, raw/articles/mini-cpm-sala.md, raw/articles/simplified-sparse-attention-gist-tokens.md]
related: ["linear-attention", "banded-swa", "fast-weight-programmers-and-linear-transformers", "streaming-llm", "longformer", "lolcats", "qrwkv6", "context-language-models", "test-time-compute", "kv-cache-reuse", "swan-architecture", "large-window-laziness", "rattention", "pi-attention", "scout-segment-compression", "gated-deltanet-2", "mini-cpm-sala", "simplified-sparse-attention-gist-tokens"]
state: current
---
---
# Sliding-Window Attention vs Linear Attention

A static causal sliding-window mask with permanent attention-sink tokens matches or exceeds short-context recovery of most linear-attention retrofit methods and substantially outperforms them on long-context retrieval and reasoning, using constant memory and zero post-training tokens.

## Core finding

SWA(w, s) — sliding window of size w (64–512) plus s=4 fixed sink tokens — applied as a static mask to trained softmax models recovers ~93% of teacher MMLU and ~99% of short-context scores with zero training. This is the training-free alternative to [[fast-weight-programmers-and-linear-transformers]] (additive/delta-rule outer-product memory) and linear attention retrofits (QRWKV6, LoLCATs). While linear methods require distillation tokens and a weight update, SWA needs only a mask change. On long-context tasks (needle-in-a-haystack, BABILong), it outperforms linear-attention retrofits by 2–10×.

## SWA(w, s) mechanism

For query position t, the attention mask includes:
- Sink tokens: {1, ..., s} (usually s=4)
- Sliding window: {max(1, t-w+1), ..., t}

Softmax is unchanged; only the set of keys/values is restricted. After L layers the theoretical receptive field is L × w. Memory and attention FLOPs become O(w) per token, independent of total length.

## Results

| Model | Task | SWA(512,4) | Best Linear | Gap |
|---|---|---|---|---|
| Llama-3.1-8B | S-NIAH at 4k | 23% | LoLCATs(+SWA) 5.8% | 4× |
| Llama-3.1-8B | BABILong at 4k | ~25% of full-att | ~5% | 5× |
| 1.3B–70B avg | MMLU | 93.2% of teacher | QRWKV6 ~90% | marginal |

Decoding throughput exceeds full attention and tested linear kernels once window is filled. KV memory plateaus at window size.

## Why it matters

The approach shows that limited training budgets make basic windowed eviction far more effective than pursuing linear attention architectures from scratch or via heavy modifications. The mask is identical to the StreamingLLM cache policy applied as a static mask rather than a streaming decoder.

## Implementation

KV-cache: allocate fixed buffer of size s+w; never evict sink slots; ring-buffer remainder. Identical to StreamingLLM reference implementation (github.com/mit-han-lab/streaming-llm).

Recommended starting points:
- w=64 or 128: short-context parity, lowest memory
- w=256–512: needle-retrieval and multi-hop reasoning

## Caveats

- Pure window without sinks collapses (known failure mode)
- Short-context gains are marginal vs strongest retrofits (QRWKV6); long-context separation is the real story
- Results are post-hoc on already-trained softmax models; training from scratch with SWA mask is open
- No public code linked in the announcement

## 2026 Frontier: Dynamic Routing & Hybrid Architectures

### Large Window Laziness (EMNLP 2026)
Larger SWA windows delay retrieval head formation in full-attention layers. Efficient attention is an optimization prior, not the retrieval mechanism itself. Applying NoPE only to full-attention layers of a small-window SWA hybrid substantially improves long-context performance.

### Token-Level Dynamic Routing (2026)
Three independent approaches (L2A, LoGo, Switch Attention) show that per-token routing between SWA and global attention outperforms static layer-by-layer assignment:
- **L2A** (AWS): SWA + learned router + conditional global attention. ~80% of tokens skip global attention. Extends Qwen models from 32K to 128K.
- **LoGo**: Coupled local/global branches with threshold-based budget controller. Preserves Transformer scaling behavior.
- **SwiAttn**: Dynamic routing with adaptive regularization. 6.3% improvement over static hybrid on 32K context.

### SWAA — Training-Free Adaptation (EMNLP 2026)
FA Decode (SWA prefill + FA decode) + sink preservation + layer interleaving achieves 30–100% inference speedups with acceptable quality loss. Individual strategies are insufficient; synergistic combinations are required.

### Native Hybrid Attention (ACL 2026)
Single-layer design combining linear RNN KV slots + SWA tokens with one softmax. One hyperparameter (window size) controls smooth transition between pure linear and full attention. All layers structurally uniform.

### RATTENTION (2025)
SWA w=512 + residual linear attention for out-of-window tokens. Matches full-attention performance at 3B/12B scales. Superior Pareto vs Gemma-2/Mistral (which use w=4096).

### pi-Attention (2025)
Ring-local + periodic skips at stride π. Receptive field O(kL + π log L) vs O(kL) for RingAttention. 8.3% lower perplexity, 50% fewer GPUs.

### SCOUT (2025)
Segment compression into checkpoint tokens. Sub-quadratic complexity. Matches full-attention at 400M/1.3B scales with 10× compute savings.

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
