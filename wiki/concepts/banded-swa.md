---
---
title: Banded Sliding Window Attention
created: 2026-09-24
updated: 2026-09-24
type: concept
tags: [architecture, attention, banded, sliding-window, o-l-w, cpu-native]
sources: [tinylab/model/v1/banded_swa.py]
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
- **RoPE:** full-sequence positions, not chunk-local like V0. Verified against arXiv:2104.09864. Our RoPE uses the standard half-split rotation with base=10000.
- **QKNorm:** applied after Q/K projection, before SDPA (optional)
- **GQA:** uses `enable_gqa=True` for key/value head sharing
- **Grouped-Query Attention (GQA):** Our implementation uses GQA where multiple query heads share the same key/value head. This reduces KV memory by a factor of the group size while maintaining attention quality close to multi-head attention. GQA is used by Llama-3, Mistral, and other frontier models. On CPU, GQA reduces memory bandwidth pressure (the dominant bottleneck) without significant quality loss.

## RoPE + SWA Integration

Our SWA layer applies RoPE to Q and K before the banded attention. This is the standard RoPE approach (arXiv:2104.09864): only Q and K are rotated, V is unchanged. The rotation ensures the attention inner product depends only on relative position offset.

### YaRN Extension (Not Yet Fully Implemented)
Our SWA supports YaRN-style RoPE scaling via `extension_mode` config:
- `rope_with_ntk()`: simple base-frequency scaling (implemented)
- `rope_with_ntk_by_parts()`: dimension-wise ramp blending (implemented)
- **Missing:** YaRN temperature scaling (`sqrt(1/t) = 0.1 * ln(s) + 1`)
- **Missing:** Dynamic scaling (adaptive s based on current sequence length)

These would be added as optional flags to the SWA layer.

arXiv:2404.10830 (Amazon, ICML 2024) shows that document boundaries are critical for long-context learning. Their "Best-fit Packing" method eliminates unnecessary truncations while retaining training efficiency. Key finding: models trained with fewer truncations achieve +4.7% reading comprehension, +16.8% context following, and +9.2% program synthesis.

**For our SWA implementation:**
- Document isolation via `doc_ids()` is correct — prevents cross-document attention
- BOS tokens between documents provide explicit boundaries
- Sliding window within documents is the right approach for CPU throughput
- Best-fit Packing could replace our concatenation-based data packing for even better results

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
