---
title: LoGo — Token-Level Dynamic Local-Global Attention
created: 2026-11-01
updated: 2026-11-01
type: concept
tags: [swa, dynamic-routing, token-level-gating, icml-2026, local-global]
sources: [raw/articles/lo-go-token-level-local-global.md]
related: [l2a-conditional-memory-access, switch-attention, native-hybrid-attention, m2r-architecture]
---
# LoGo — Token-Level Dynamic Local-Global Attention

A token-level dynamic local-global attention mechanism using attention span as a proxy for budget allocation.

## Architecture

Each LoGo layer:
1. **Local branch:** SWA for all tokens.
2. **Global branch:** Learned gate activates full-context attention only for tokens needing long-range info.
3. **Threshold-based budget controller:** Maintains target global ratio without auxiliary losses.
4. **Progressive masking schedule:** Stabilizes training before sparse routing.

Custom query-sparse Triton kernels convert reduced computation into speedups.

## Results

- Preserves full-attention Transformer scaling behavior across model sizes.
- Improves over full-attention and static local-global hybrids.
- Clear gains on long-range retrieval.
- Learns interpretable span allocation patterns.

## Source

arXiv 2608.29539, 2026.

## Relevance to M2R

Validates dynamic per-token routing. Suggests replacing M2R's fixed SWA/Linear layer boundary with learned token-level gating based on long-range dependency needs.
