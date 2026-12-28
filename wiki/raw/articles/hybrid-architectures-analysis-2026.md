---
source_url: local ingest (no URL recorded)
ingested: 2026-11-01
sha256: 4d8cfa381b38bf370fa90211c5055ba7d65a89bdc871fd6dad6ab9ab4c09d93b
---
# Rethinking the Role of Efficient Attention in Hybrid Architectures

Source: EMNLP 2026, main track. ACL anthology 2026.emnlp-main.2275

Authors: Qiao, Xu, Xiao, Su, Zhou, Chen, Xu, Han, Liu

## Core findings

### 1. Long-range retrieval is done by full attention, not efficient attention

Through receptive field constraint and layer-wise probing experiments, long-range information is carried primarily by full attention layers, even recurrent sequence mixers with in-principle unbounded receptive fields. Different hybrids converge to similar long-context levels because they share the same full-attention component.

### 2. Efficient attention is an optimization prior

Efficient attention does not directly determine long-context capability. It shapes how quickly full attention develops its long-range retrieval behavior during training. This explains why hybrids with different efficient attention designs converge to similar levels but at different rates.

### 3. Large Window Laziness

Larger SWA windows delay the formation of retrieval heads in full attention layers. Once the local window already covers many useful dependencies, the gradient signal pushing full attention to learn long-range retrieval weakens. Retrieval heads form noticeably later in hybrid models with larger SWA windows.

### 4. NoPE on full-attention layers improves long-context

Applying No Positional Encoding (NoPE) only to the full-attention layers of a small-window SWA hybrid substantially improves long-context performance with negligible short-context impact.

## Scaling behavior

- Efficient-attention design has little effect on validation Loss (short-context).
- Pronounced differences in log(LongPPL) (long-context proxy).
- Under limited training budgets, large-window SWA hybrids perform notably worse.
- Under sufficient training, gaps shrink significantly — hybrids approach similar levels.

## Architecture design implications

Design should focus less on increasing the intrinsic capability of efficient attention and more on helping full attention learn long-range retrieval more effectively. The practical bottleneck is not how powerful the efficient-attention module is, but how it affects the emergence of long-range retrieval in full attention.

## Relevance to M2R

M2R's Linear attention layers already serve as position-agnostic context integrators (conceptually equivalent to NoPE layers). The Large Window Laziness finding suggests that M2R's SWA window size (w=256) is well-chosen — if it were larger, the Linear layers might develop retrieval capabilities more slowly.

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
