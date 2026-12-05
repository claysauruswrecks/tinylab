---
title: SCOUT — Segment Compression for Transformers
created: 2026-11-01
updated: 2026-11-01
type: concept
tags: [swa, segment-compression, checkpoint-attention, sub-quadratic, mamba]
sources: [raw/articles/scout-segment-compression.md]
related: [hybrid-model, sliding-window-attention, mamba, linear-attention, banded-swa]
state: current
---
---
# SCOUT — Segment Compression for Optimized Utility in Transformers

A hybrid architecture that compresses tokens into checkpoint summaries and attends only to those checkpoints, providing global coverage with sub-quadratic cost.

## Architecture

1. **Local mixing:** Linear local mixer (Mamba or SWA) integrates recent context per token.
2. **Segment compression:** Tokens grouped into fixed-size segments; each segment compressed into a checkpoint token.
3. **Checkpoint attention:** Each token attends to itself and a small set of preceding checkpoints. No interaction with other tokens in its segment.

## Complexity

- Sub-quadratic growth rate
- Slightly higher memory than purely linear models (stores checkpoints)
- 10× savings in compute and memory vs full attention

## Results

- 400M and 1.3B scales
- Both Mamba and SWA mixers: outperforms strong baselines under same compute budget
- Matches full-attention Transformers on language modeling and reasoning
- Higher end-to-end throughput than SOTA linear models

## Source

arXiv 2509.00935, 2025.

## Relevance to M2R

Avoids full attention layers entirely — uses compressed checkpoints instead. For M2R, an alternative to SWA/Linear split: compress segments and attend to checkpoints.

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
