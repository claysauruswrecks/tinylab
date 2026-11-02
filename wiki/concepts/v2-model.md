---
title: V2Model
created: 2026-09-24
updated: 2026-09-24
type: concept
tags: [architecture, v2, linear-attention, o-t, cpu-native, baseline]
sources: [m2r/m2r/model/core.py]
state: [CURRENT]
---

# V2Model

V2Model replaces every layer in V0 with LinearAttentionBlock — pure linear attention, O(T) throughput for all layers, no SWA.

## Architecture

- **Embedding:** Xavier-ish init, std = d_model^(-0.5)
- **Blocks:** nn.ModuleList of LinearAttentionBlock (n_layers of them)
- **Final norm:** RMSNorm
- **Readout:** tied embedding (only mode supported)
- **Logit bias:** optional unigram bias (same as V1)
- **MoE:** not supported

## Key properties

- **No RoPE:** LinearAttentionBlock uses learned positional encodings
- **No masking:** LinearAttentionBlock doesn't need attention masks
- **No SWA:** pure linear attention, no sliding window
- **Gradient checkpointing:** supported via torch.utils.checkpoint
- **Sampled softmax:** same pool-based loss as V0
- **Empirical throughput:** peaks at 108,285 tok/s (d128 1l seq512), degrades to 25k at 12 layers. See [[nemotron-throughput-empirical-results]] for full data.

## Implementation

```python
class V2Model(nn.Module):
    def __init__(self, c: ModelConfig, max_seq_len=None):
        self.emb = nn.Parameter(torch.randn(c.vocab_size, c.d_model) * (c.d_model ** -0.5))
        self.blocks = nn.ModuleList(
            LinearAttentionBlock(c, max_seq_len=max_seq_len)
            for _ in range(c.n_layers)
        )
        self.nf = RMSNorm(c.d_model, c.rms_eps)
```

## When to use

- Baseline for comparing linear vs SWA attention
- Long sequences where O(T²) is prohibitive
- Ablation studies on attention type

## Related

- [[linear-attention-block|LinearAttentionBlock]] — the single block type used in V2
- [[banded-swa|Banded Sliding Window Attention]] — V0/V1 attention type
- [[hybrid-model|HybridModel]] — 3 SWA + 3 LinearAttention
- [[m2r-architecture|Architecture Overview]] — V2 is one of four model variants
