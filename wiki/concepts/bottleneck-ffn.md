---
---
title: Bottleneck FFN
created: 2026-09-24
updated: 2026-09-24
type: concept
tags: [architecture, bottleneck, ffn, parameter-reduction, cpu-native, v1]
sources: [tinylab/model/v1/bottleneck_ffn.py]
state: [CURRENT]
---

# Bottleneck FFN

`BottleneckFFN` replaces the dense GLU-MLP with a bottleneck architecture that projects through a smaller latent space, reducing FLOPs while maintaining representational capacity.

## Architecture

The v0 MLP uses 3 * d_model * d_ff params per layer (GLU: gate, up, down). For d_model=256, d_ff=640: 491,520 params per layer.

The v1 BottleneckFFN projects through a latent space (d_latent < d_model):

1. up(x) = W_up @ x              [B, T, d_latent]
2. gate(x) = W_gate @ x         [B, T, d_latent]
3. gated = SiLU(up) * gate       [B, T, d_latent]
4. normalized = LayerNorm(gated) [B, T, d_latent]
5. out = W_down @ normalized      [B, T, d_model]
6. return x + out                residual connection

With d_latent = d_model // 2 = 128: 116,736 params — a ~4.2x reduction.

## Implementation

```python
class BottleneckFFN(nn.Module):
    def __init__(self, c: ModelConfig, latent_dim: int = None):
        # latent_dim defaults to d_model // 2 = 128
        self.up = nn.Linear(d_model, latent_dim, bias=False)
        self.gate = nn.Linear(d_model, latent_dim, bias=False)
        self.down = nn.Linear(latent_dim, d_model, bias=False)
        self.norm = nn.LayerNorm(latent_dim)
```

## Properties

- **Parameter reduction:** ~4.2x fewer params when latent_dim = d_model / 2
- **SiLU gating:** gate = SiLU(up) * gate (not ReLU² like V0 MoE)
- **LayerNorm in latent space:** normalization before down projection
- **Residual connection:** x + out (standard)
- **Configurable latent_dim:** defaults to d_model // 2, can override

## When to use

- V1 models where parameter budget is tight
- When memory bandwidth is the bottleneck during inference
- Replacement for dense GLU-MLP in any transformer block

## Related

- [[banded-swa|Banded Sliding Window Attention]] — V1 attention component
- [[casted-linear|CastedLinear]] — V1 weight casting optimization
- [[v1-improvements|V1 Improvements]] — BottleneckFFN is the parameter reduction feature in V1
