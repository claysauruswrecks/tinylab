---
title: Switch Attention (SwiAttn)
created: 2026-11-01
updated: 2026-11-01
type: concept
tags: [swa, dynamic-routing, hybrid-architecture, acl-2026, token-level-gating]
sources: [raw/articles/switch-attention.md]
related: [l2a-conditional-memory-access, lo-go-token-level-local-global, native-hybrid-attention, m2r-architecture, hybrid-model]
state: current
---
---
# Switch Attention (SwiAttn)

A hybrid transformer enabling dynamic, fine-grained routing between full attention and SWA for each token at each layer.

## Architecture

- Router inserted before each attention module.
- Per token per layer: router chooses full-attention branch (global aggregation) or SWA branch (local matching).
- Adaptive regularization encourages efficiency (SWA branch).
- Continual pretraining transfers FA knowledge to hybrid architecture.

## Results

- 23 benchmark datasets across 4K and 32K context lengths.
- **6.3% improvement** over StaticHybrid on long-context understanding.
- Uses full attention less frequently while achieving better results.
- Kernel implementation: github.com/YushengZhao/SwitchAttention

## Source

ACL 2026. arXiv 2603.26380.

## Relevance to M2R

Validates dynamic per-token routing between attention types. For M2R, replaces fixed SWA/Linear layer boundaries with learned token-level gating.

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
