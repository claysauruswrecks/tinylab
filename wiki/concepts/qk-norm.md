---
---
title: QK Normalization
created: 2026-09-24
updated: 2026-09-24
type: concept
tags: [architecture, qk-norm, stability, attention, v1, cpu-native]
sources: [tinylab/model/v1/qk_norm.py]
state: [CURRENT]
---

# QK Normalization

`QKNorm` normalizes query and key vectors after projection but before the SDPA dot product. This improves attention stability and gradient flow.

## Purpose

After computing Q = W_q @ x and K = W_k @ x, QKNorm applies per-head normalization:

```
Q = Q / (Q.pow(2).mean(-1, keepdim=True) + eps).sqrt()
K = K / (K.pow(2).mean(-1, keepdim=True) + eps).sqrt()
```

This prevents the dot products Q@K^T from having unbounded magnitude, which stabilizes the softmax and its gradients.

## Implementation

```python
class QKNorm(nn.Module):
    def __init__(self, c: ModelConfig, eps=1e-6):
        # Per-head gains (learnable)
        self.q_weight = nn.Parameter(torch.ones(c.q_heads, c.d_head))
        self.k_weight = nn.Parameter(torch.ones(c.kv_heads, c.d_head))
    
    def forward(self, q, k):
        # Normalize along last axis (d_head) per head
        q = F.normalize(q, dim=-1)
        k = F.normalize(k, dim=-1)
        return q * self.q_weight[None, :, None, :], k * self.k_weight[None, :, None, :]
```

## Properties

- **Applies to:** BandedSlidingWindowAttention only (VectorizedLinearAttention has no dot product)
- **Config:** `qk_norm: True, qk_norm_eps: 1e-6`
- **Constraint:** d_head must be divisible by 32
- **Learnable:** per-head gain parameters (q_weight, k_weight)

## When to use

- V1 models with `qk_norm: True` in V1Config
- Any model where attention logits have high variance
- When training stability is a concern with large batch sizes

## Related

- [[v1-improvements|V1 Improvements]] — QKNorm is one of six V1 improvements
- [[banded-swa|Banded Sliding Window Attention]] — the only attention type that uses QKNorm
- [[casted-linear|CastedLinear]] — another V1 stability optimization
