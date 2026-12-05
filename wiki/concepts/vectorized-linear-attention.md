---
---
title: Vectorized Linear Attention
created: 2026-09-24
updated: 2026-09-24
type: concept
tags: [architecture, linear-attention, vectorized, o-t, chunked-scan, cpu-native]
sources: [tinylab/model/v1/vectorized_lin.py]
state: [CURRENT]
---

# Vectorized Linear Attention

`VectorizedLinearAttention` replicates V0's per-chunk linear attention formulas but applies them to the full sequence using block-diagonal operations, eliminating Python loop overhead.

## Key difference from V0 LinearAttention

V0 (`LinearAttention`): processes chunks sequentially with per-chunk concatenation and state management.

V1 (`VectorizedLinearAttention`): same chunk-based cumsum, intra-chunk attention, cross-chunk block-scan — but all chunks processed simultaneously via full-sequence block operations.

## Implementation

```python
class VectorizedLinearAttention(nn.Module):
    def forward(self, x, state=None, doc=None):
        # Same formulas as v0 but full-sequence block operations
        # 1. Project Q, K, V to chunk layout [B, nc, C, h, ds]
        # 2. Compute per-position decay via log_sigmoid
        # 3. Intra-chunk attention: rel = exp(L[t] - L[j])
        # 4. Cross-chunk scan: block-scan with Wt = exp(Gm1 - G)
        # 5. Reshape, normalize, readout
        return self.wo(attn.to(x.dtype)), S_out
```

## Properties

- **Chunk size:** C = min(64, max(1, T // 2))
- **Math:** S_t = a_t * S_{t-1} + k_t^T * v_t, o_t = q_t * S_t
- **State:** returns (output, final_state) for continuation
- **No dot product:** linear attention avoids O(T²) Q@K intermediate
- **Doc isolation:** decay reset at document boundaries via DOC_RESET = -30.0
- **Per-head output norm:** no_weight parameter prevents raw output from drowning mixed stack

## When to use

- V1 models that need O(T) attention throughput
- Replacement for V0 `LinearAttention` when the same formulas are needed but with better vectorization
- Works with GQA head sharing

## Related

- [[banded-swa|Banded Sliding Window Attention]] — V1's attention improvement
- [[linear-attention|Linear Attention]] — V0 chunked linear attention
- [[cpu-native-training|CPU-Native Training]] — V1 attention is AMX-optimized
