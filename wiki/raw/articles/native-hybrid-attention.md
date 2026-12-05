# Native Hybrid Attention (NHA): Unified Linear + Full Attention Layer

Source: ACL 2026 (aclanthology.org/2026.acl-long.176)

## Key insight

NHA unifies intra-layer and inter-layer hybridization into a single layer design. It maintains long-term context in key-value slots updated by a linear RNN, then augments with short-term tokens from a sliding window. A **single softmax operation** is applied over all keys and values, enabling per-token and per-head context-dependent weighting.

## Architecture

- **Long-term memory:** Key-value slots updated by a linear RNN (recurrent state).
- **Short-term memory:** Sliding window of recent tokens.
- **Single softmax:** Applied over the union of RNN state KV slots and SWA window tokens.
- **One hyperparameter:** The sliding window size controls smooth adjustment between purely linear (large window) and full attention (small window).

## Results

- Surpasses Transformers and other hybrid baselines on recall-intensive and commonsense reasoning tasks
- Pretrained LLMs can be structurally hybridized with NHA, achieving competitive accuracy with significant efficiency gains
- All layers structurally uniform — no need to design different layer types

## Relevance to M2R

NHA's single-layer approach could simplify M2R's hybrid architecture. Instead of separate SWA and Linear layers, each layer could use NHA with a tunable window size — effectively making the SWA/Linear boundary a continuous hyperparameter rather than a discrete architectural split.

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
