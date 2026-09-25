---
title: HybridModel
created: 2026-09-24
updated: 2026-09-24
type: concept
tags: [architecture, hybrid, swa, linear-attention, cpu-native, v1]
sources: [m2r/m2r/model/core.py]
state: [CURRENT]
---

# HybridModel

HybridModel combines V0's SWA attention learning capacity with V1's LinearAttention throughput in a single model.

## Architecture

3 SWA layers (learning) + 3 LinearAttentionBlock layers (speed):

- **SWA layers (0-2):** Block with banded attention, proven learning capacity — selective reinforcement and forgetting
- **LinearAttentionBlock layers (3-5):** O(T) throughput for long-range accumulation, no RoPE, learned positional encodings

## Rationale

SWA layers provide softmax attention's learning capacity — the model can selectively reinforce or forget information. Linear attention layers provide O(T) throughput — they accumulate long-range context without the quadratic cost. The hybrid aims to combine V0's convergence rate with V2's speed.

## Implementation

```python
class HybridModel(nn.Module):
    def __init__(self, c: ModelConfig):
        self.blocks = nn.ModuleList()
        for i in range(c.n_layers):
            if i < 3:  # SWA layers
                block = Block(c, "swa", moe=i in c.moe_layers)
            else:  # Linear attention layers
                block = LinearAttentionBlock(c, max_seq_len=16384)
        self.blocks.append(block)
```

## Key properties

- **Readout:** tied embedding only (like V1)
- **MoE support:** SWA layers can use MoEMLP, LinearAttentionBlock does not
- **Sequence length:** hardcoded 16384 for LinearAttentionBlock max_seq_len
- **Mask:** passed to SWA layers, ignored by LinearAttentionBlock
- **Checkpointing:** wraps each block in checkpoint if enabled

## When to use

- When you want the best of both attention types
- Training runs where SWA convergence matters but long sequences dominate
- Ablation studies comparing pure SWA vs pure Linear vs hybrid

## Related

- [[banded-swa|Banded Sliding Window Attention]] — used in SWA layers
- [[linear-attention-block|LinearAttentionBlock]] — used in attention layers
- [[m2r-architecture|Architecture Overview]] — HybridModel is one of four model variants
- [[v1-improvements|V1 Improvements]] — LinearAttentionBlock borrows from V1
