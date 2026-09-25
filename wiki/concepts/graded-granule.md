---
title: GradedGranule
created: 2026-09-24
updated: 2026-09-24
type: concept
tags: [architecture, loss-optimization, checkpointing, cpu-native, efficiency]
sources: [m2r/m2r/model/core.py]
state: [CURRENT]
---

# GradedGranule

`GradedGranule` is a scored-position optimization that selects only high-confidence positions for loss computation, reducing training memory pressure.

## Purpose

During sampled softmax loss computation, not all positions contribute equally. GradedGranule filters to only the positions that matter, reducing the loss computation from O(T) to O(T * keep_fraction).

## Implementation

```python
# In sampled_loss/full_loss methods:
if GRADED_GRANULE and loss_mask is not None:
    keep = torch.nonzero(w, as_tuple=True)[0]  # Non-zero positions
    n = int(keep.numel())
    if 0 < n < w.numel():
        cap = min(-(-n // GRADED_GRANULE) * GRADED_GRANULE, w.numel())
        if cap > n:
            pad = torch.zeros(cap - n, dtype=keep.dtype, device=keep.device)
            sel = torch.cat([keep, pad])
        else:
            sel = keep
        h, t, w = h[sel], t[sel], w[sel]
```

## Properties

- **Config:** `GRADED_GRANULE` — granule size for padding selection
- **Effect:** selects only masked (non-zero) positions for loss computation
- **Interaction:** only active when `loss_mask is not None`
- **Memory savings:** reduces intermediate tensor sizes during backward pass

## When to use

- Long sequences where full-sequence loss is memory-intensive
- Training runs with gradient checkpointing enabled
- When loss computation dominates forward pass time

## Related

- [[l3-cache-optimization|L3 Cache Optimization]] — memory reduction strategies
- [[l3-cache-optimization|Gradient Checkpointing]] — another memory reduction technique
- [[v2-optimization|V2 Optimization]] — gradient checkpointing and mixed precision
