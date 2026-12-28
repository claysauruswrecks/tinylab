---
source_url: local ingest (no URL recorded)
ingested: 2026-11-01
sha256: f431f68b071c612c6c6c5281c36d4a983ee9d9078a2c81d54fa8bf6e8f6e064f
---
# SCOUT: Segment Compression for Optimized Utility in Transformers

Source: arXiv 2509.00935, 2025

## Key insight

Instead of attending to all previous tokens or just a local window, SCOUT compresses tokens into **checkpoint summaries** and attends only to those checkpoints. This provides global coverage with sub-quadratic cost.

## Architecture

1. **Local mixing:** Each token embedding is enriched via a linear local mixer (Mamba or SWA) that integrates recent context.
2. **Segment compression:** Tokens are grouped into fixed-size segments; each segment is compressed into a checkpoint token.
3. **Checkpoint attention:** Each token attends only to itself and a small set of preceding checkpoints — no interaction with other tokens in its own segment.

## Complexity

- Sub-quadratic growth rate
- Slightly higher memory than purely linear models (stores checkpoints)
- Far more scalable than full Transformers
- 10× savings in compute and memory over full attention

## Results

- Evaluated at 400M and 1.3B scales
- With both Mamba and SWA mixers: outperforms strong long-sequence baselines under same compute budget
- Matches full-attention Transformers on language modeling and common-sense reasoning
- Higher end-to-end throughput than SOTA linear models
- Comparable results on long sequence benchmarks

## Relevance to M2R

SCOUT avoids full attention layers entirely — it uses compressed checkpoints instead. For M2R, this suggests an alternative to the SWA/Linear split: compress segments into checkpoints and attend to checkpoints, combining the efficiency of both SWA and linear approaches.

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
