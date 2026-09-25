---
title: V1 Improvements
created: 2026-09-24
updated: 2026-09-24
type: concept
tags: [architecture, v1, cpu-native, amx, parameter-reduction, o-l-w, vectorized]
sources: [m2r/m2r/model/v1/block.py, m2r/m2r/model/v1/config.py]
state: [CURRENT]
---

# V1 Improvements

V1 architecture builds on V0 with six major improvements for AMX-optimized CPU training:

## 1. Banded Sliding Window Attention

Replaces V0's chunked SDPA with a single SDPA call on the full sequence using a banded causal mask (i >= j and i - j < window). O(L·W) memory, no chunk boundary overhead.

- [[banded-swa|BandedSlidingWindowAttention]]
- Block layer type: `"banded_swa"`

## 2. Vectorized Linear Attention

Replicates V0's chunked linear attention formulas on the full sequence using block-diagonal operations. Eliminates Python loop overhead while keeping the same math.

- [[vectorized-linear-attention|VectorizedLinearAttention]]
- Block layer type: `"vectorized_lin"`

## 3. Bottleneck FFN

Replaces dense GLU-MLP with bottleneck architecture through smaller latent space. ~4.2x parameter reduction with d_latent = d_model // 2.

- [[bottleneck-ffn|BottleneckFFN]]
- Config: `bottleneck_ffn: True, latent_dim: 128`

## 4. QK Normalization

Normalizes Q and K after projection but before SDPA. Requires d_head divisible by 32. Improves attention stability.

- [[qk-norm|QKNorm]]
- Config: `qk_norm: True, qk_norm_eps: 1e-6`

## 5. CastedLinear

Linear layer that casts weights to bf16 for forward pass, keeping fp32 master weights for optimizer. Reduces inference memory bandwidth.

- [[casted-linear|CastedLinear]]
- Config: `casted_linear: True`

## 6. Spectral Norm

Applies spectral normalization to all Linear layers for training stability. Mutually exclusive with CastedLinear — if both enabled, CastedLinear wins.

- [[spectral-norm|SpectralNorm]]
- Config: `spectral_norm: True, spectral_max_val: 1.0`

## Layer Configuration

V1 default alternates banded_swa and vectorized_lin:

```python
layer_types = (
    "banded_swa", "vectorized_lin",
    "banded_swa", "vectorized_lin",
    "banded_swa", "vectorized_lin",
)
```

Total: 6 layers, d_model=256, vocab_size=16384 (Unicode tokenizer).

## Related

- [[banded-swa|Banded Sliding Window Attention]]
- [[vectorized-linear-attention|Vectorized Linear Attention]]
- [[bottleneck-ffn|Bottleneck FFN]]
- [[qk-norm|QK Normalization]]
- [[casted-linear|CastedLinear]]
- [[spectral-norm|Spectral Norm]]
- [[v1-tokenizer-comparison|V1 Tokenizer]] — V1 uses Unicode, not BPE
