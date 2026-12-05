---
---
title: LinearAttentionBlock
created: 2026-09-24
updated: 2026-09-24
type: concept
tags: [architecture, linear-attention, o-t, cpu-native, learned-pe]
sources: [tinylab/model/linear_attention.py]
state: [CURRENT]
---

# LinearAttentionBlock

`LinearAttentionBlock` is the core attention block used in V2Model and HybridModel. It implements O(T) gated linear attention with learned positional encodings.

## Architecture

```
x -> RMSNorm -> LinearAttentionBlock -> +
         -> RMSNorm -> MLP -> +
```

The LinearAttentionBlock itself:

```
x -> LinearAttention(wq, wk, wv, wg) -> output
```

## LinearAttention math

S_t = a_t * S_{t-1} + k_t^T * v_t,  o_t = q_t * S_t

where a_t = log_sigmoid(wg(x_t)) is a per-head decay factor (<= 0).

Fully parallel over chunks — the chunk-level recurrence is linear, so the computation is one masked matmul over the chunk axis. Every exponent is <= 0, which keeps it stable.

## Key properties

- **O(T) complexity:** no quadratic attention matrix, scales linearly with sequence length
- **No RoPE:** uses learned positional encodings (unlike SWA which uses RoPE)
- **No masking:** LinearAttentionBlock ignores mask — no causal mask needed for linear attention
- **Chunk size:** C = 64, same as V0 LinearAttention
- **State:** maintains hidden state for continuation across batches
- **Doc isolation:** decay reset at document boundaries (DOC_RESET = -30.0)

## Differences from V1 VectorizedLinearAttention

V1's VectorizedLinearAttention processes all chunks simultaneously using block-diagonal operations (no Python loop).

V2's LinearAttentionBlock processes the sequence sequentially, maintaining state across batches for continuation at inference.

## When to use

- V2Model: all layers are LinearAttentionBlock
- HybridModel: layers 3-5 are LinearAttentionBlock
- Any model where sequence length is long and O(T²) is prohibitive

## Related

- [[v2-model|V2Model]] — uses LinearAttentionBlock for all layers
- [[hybrid-model|HybridModel]] — uses LinearAttentionBlock for 3 of 6 layers
- [[linear-attention|Linear Attention]] — V0's chunked linear attention (precursor)
- [[vectorized-linear-attention|Vectorized Linear Attention]] — V1's version of the same math
- [[fast-weight-programmers-and-linear-transformers]] — FWP/delta-rule update rules
- [[m2r-architecture|Architecture Overview]] — LinearAttentionBlock is used in V2 and Hybrid
