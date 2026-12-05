---
---
title: Spectral Norm
created: 2026-09-24
updated: 2026-09-24
type: concept
tags: [architecture, spectral-norm, stability, v1, cpu-native]
sources: [tinylab/model/v1/spectral_norm.py]
state: [CURRENT]
---

# Spectral Norm

`SpectralNorm` applies spectral normalization to Linear layers for training stability. Constrains the largest singular value of weight matrices.

## Purpose

Prevents weight matrices from growing unbounded during training. Spectral normalization divides weights by their spectral radius (largest singular value), keeping the layer's Lipschitz constant bounded.

## Implementation

```python
class SpectralNormLinear(nn.Module):
    def __init__(self, in_features, out_features, max_val=1.0):
        self.max_val = max_val
        # Power iteration to estimate spectral radius
        self.register_buffer("u", torch.randn(out_features))
    
    def forward(self, x):
        # Compute spectral radius via power iteration
        sigma = ... # largest singular value
        # Scale weights by max_val / sigma
        W_normalized = self.weight * (self.max_val / sigma)
        return F.linear(x, W_normalized)
```

## Properties

- **Config:** `spectral_norm: True, spectral_max_val: 1.0`
- **Mutual exclusion:** cannot be used with `casted_linear` on the same layer — CastedLinear wins if both enabled
- **Layer coverage:** all Linear layers in V1 models when enabled
- **Training stability:** reduces gradient explosion without changing convergence

## When to use

- V1 models with `spectral_norm: True` in V1Config
- Training runs with unstable gradients or exploding losses
- When CastedLinear is not needed (they are mutually exclusive)

## Related

- [[v1-improvements|V1 Improvements]] — SpectralNorm is one of six V1 improvements
- [[casted-linear|CastedLinear]] — alternative Linear layer optimization, mutually exclusive
- [[qk-norm|QK Normalization]] — another V1 stability optimization
