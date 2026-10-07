---
title: Banded Sliding Window Attention
created: 2026-09-24
updated: 2026-09-24
type: concept
tags: [architecture, attention, banded, sliding-window, o-l-w, cpu-native]
sources: [m2r/m2r/model/v1/banded_swa.py]
state: [CURRENT]
---

# Banded Sliding Window Attention

`BandedSlidingWindowAttention` replaces the V0 chunked SDPA approach with a single SDPA call using a banded causal mask.

## Key difference from V0

V0 (`SlidingWindowAttention`): splits sequence into W-sized chunks, each attends to itself and the previous chunk via multiple SDPA calls with chunk boundary handling.

V1 (`BandedSlidingWindowAttention`): creates a banded causal mask where position (i, j) is valid iff i >= j and i - j < window. Single SDPA call on the full sequence.

## Implementation

```python
class BandedSlidingWindowAttention(nn.Module):
    # Banded mask: valid if i >= j and i - j < W
    i = torch.arange(T, device=dev)
    j = torch.arange(T, device=dev)
    banded_mask = (i[:, None] >= j[None, :]) & (i[:, None] - j[None, :] < W)
    banded_mask = torch.where(banded_mask, zeros, -1e9)
    # Single SDPA call
    o = F.scaled_dot_product_attention(q, k, v, attn_mask=banded_mask,
                                       scale=c.d_head ** -0.5, enable_gqa=True)
```

## Properties

- **Memory:** O(L·W) non-zeros in mask, no intermediate state materialization
- **Doc isolation:** pairwise doc comparison along [B, T, T] dimensions before SDPA
- **RoPE:** full-sequence positions, not chunk-local like V0
- **QKNorm:** applied after Q/K projection, before SDPA (optional)
- **GQA:** uses `enable_gqa=True` for key/value head sharing

## When to use

- Long sequences where chunk boundary overhead matters
- When O(L·W) memory is acceptable (W = window size, typically 256)
- Replacement for V0 `SlidingWindowAttention` in V1 models

## Related

- [[linear-attention|Linear Attention]] — O(T) alternative with no window parameter
- [[sliding-window-vs-linear-attention]] — static sink+window mask outperforms linear retrofits on long-context with zero training
- [[sliding-window-attention|Sliding Window Attention]] — V0 chunked SDPA approach
- [[v1-improvements|V1 Improvements]] — BandedSWA is the primary attention improvement in V1
- [[cpu-native-training|CPU-Native Training]] — BandedSWA is AMX-optimized
