---
---
title: HybridModel
created: 2026-09-24
updated: 2026-11-01
type: concept
tags: [architecture, hybrid, swa, linear-attention, cpu-native, v1, emnlp-2026, dynamic-routing]
sources: [tinylab/model/core.py, raw/articles/hybrid-architectures-analysis-2026.md]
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

## 2026 Research: Is Static Assignment Optimal?

The EMNLP 2026 analysis ("Rethinking the Role of Efficient Attention in Hybrid Architectures") reveals that under sufficient training, all hybrid architectures converge to similar long-context performance regardless of efficient-attention design. The bottleneck is how efficiently attention shapes the emergence of long-range retrieval in the global component.

This finding is reinforced by three 2026 papers proposing **token-level dynamic routing** between attention types:
- **L2A**: Per-token conditional global attention (~80% skip rate)
- **LoGo**: Coupled local/global branches with learned gating
- **Switch Attention**: Router between FA and SWA per token per layer

**NHA** (ACL 2026) proposes an even more radical simplification: a single unified layer combining linear RNN state + SWA tokens with one softmax, controlled by a single window-size hyperparameter.

**Implication for M2R:** The fixed SWA/Linear layer boundary (layers 2→3) may be suboptimal. Token-level routing or NHA-style unified layers could improve the performance-efficiency tradeoff.

## Related

- [[banded-swa|Banded Sliding Window Attention]] — used in SWA layers
- [[linear-attention-block|LinearAttentionBlock]] — used in attention layers
- [[m2r-architecture|Architecture Overview]] — HybridModel is one of four model variants
- [[v1-improvements|V1 Improvements]] — LinearAttentionBlock borrows from V1
