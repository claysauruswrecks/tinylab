---
---
title: CastedLinear
created: 2026-09-24
updated: 2026-09-24
type: concept
tags: [architecture, bf16, memory-bandwidth, v1, cpu-native]
sources: [tinylab/model/v1/bottleneck_ffn.py]
state: [CURRENT]
---

# CastedLinear

`CastedLinear` is a Linear layer that casts weights to bf16 for the forward pass while keeping fp32 master weights for the optimizer.

## Purpose

Reduces memory bandwidth during inference without sacrificing training precision. Used by V1 models when `casted_linear: True` in config.

## Implementation

```python
class CastedLinear(nn.Module):
    # FP32 master weights
    self.weight = nn.Parameter(torch.empty(out, in, dtype=torch.float32))
    
    def forward(self, x):
        # Cast to bf16 first (memory bandwidth optimization)
        weight_bf16 = self.weight.to(torch.bfloat16)
        # Then to x's dtype for matmul
        weight_cast = weight_bf16.to(x.dtype)
        # Accumulate in float32 for bf16 input stability
        out = F.linear(x, weight_cast)
        if x.dtype == torch.bfloat16:
            return out.float()  # Stability: accumulate in fp32
        return out
```

## Properties

- **Memory savings:** bf16 weights = half the bandwidth of fp32
- **Training precision:** optimizer always sees fp32 gradients
- **Inference speed:** bf16 matmul on AMX hardware
- **Stability:** bf16 input outputs accumulated in fp32

## When to use

- V1 models with `casted_linear: True` in V1Config
- Any model where inference memory bandwidth is the bottleneck
- Mutually exclusive with `spectral_norm` — if both enabled, casted_linear wins

## Related

- [[bottleneck-ffn|Bottleneck FFN]] — V1 parameter reduction
- [[spectral-norm|Spectral Norm]] — alternative Linear weight normalization
- [[v1-improvements|V1 Improvements]] — CastedLinear is the weight optimization in V1
