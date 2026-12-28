---
source_url: local ingest (no URL recorded)
ingested: 2026-11-01
sha256: 5d1daec4c28772d2183d70e80b6584660bdbbe91c7e0aea4508163eb4d9133f4
---
# LoGo: Token-Level Dynamic Local-Global Attention

Source: arXiv 2608.29539, 2026

## Key insight

Standard local-global hybrids allocate attention span statically across layers or heads. LoGo uses a learned gate at the **token level** to activate global attention only for tokens requiring long-range information.

## Architecture

Each LoGo layer contains coupled local and global branches:

1. **Local branch:** All tokens receive efficient local attention over a restricted context window (SWA).
2. **Global branch:** A learned gate activates full-context global attention only for tokens that need long-range information.
3. **Threshold-based budget controller:** Maintains a target global ratio without auxiliary losses.
4. **Progressive masking schedule:** Stabilizes training before sparse routing takes effect.

## Implementation

Custom query-sparse Triton kernels convert reduced global-attention computation into practical speedups.

## Results

- Preserves the scaling behavior of full-attention Transformers across model sizes
- Improves over full-attention Transformer and matched-budget static local-global hybrids
- Clear gains on long-range retrieval tasks
- Learns interpretable span allocation patterns

## Relevance to M2R

LoGo validates the principle that dynamic per-token routing between local and global attention is more effective than static layer-by-layer assignment. For M2R, this suggests the SWA/Linear layer boundary (layers 2→3) could be replaced with learned token-level gating.

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
