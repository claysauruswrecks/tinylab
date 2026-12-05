---
title: Native Hybrid Attention (NHA)
created: 2026-11-01
updated: 2026-11-01
type: concept
tags: [linear-attention, swa, unified-layer, acl-2026, hybrid-architecture]
sources: [raw/articles/native-hybrid-attention.md]
related: [hybrid-model, linear-attention, m2r-architecture, sliding-window-attention]
state: current
---
---
# Native Hybrid Attention (NHA)

A unified layer design integrating intra-layer and inter-layer hybridization of linear attention and full attention.

## Architecture

- **Long-term memory:** KV slots updated by linear RNN (recurrent state).
- **Short-term memory:** Sliding window of recent tokens.
- **Single softmax:** Applied over the union of RNN KV slots and SWA window tokens. Per-token/per-head context-dependent weighting.
- **One hyperparameter:** Window size controls smooth transition between pure linear (large window) and full attention (small window).

## Results

- Surpasses Transformers and hybrid baselines on recall-intensive and commonsense reasoning tasks.
- Pretrained LLMs structurally hybridized with NHA achieve competitive accuracy with significant efficiency gains.
- All layers structurally uniform — no different layer types needed.

## Source

ACL 2026. github.com/JusenD/NHA.

## Relevance to M2R

NHA's single-layer approach could simplify M2R's hybrid architecture. Instead of separate SWA and Linear layers, each layer could use NHA with a tunable window size — making the SWA/Linear boundary a continuous hyperparameter rather than a discrete split.

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
