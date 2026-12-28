---
source_url: local ingest (no URL recorded)
ingested: 2026-11-01
sha256: c1a74e92e0ab6be7e5adcb0e8099f68c2c31d05bfedab83936d5ced3ad2e628a
---
# Switch Attention (SwiAttn): Dynamic Fine-Grained Hybrid Transformers

Source: ACL 2026 (aclanthology.org/2026.acl-long.176 and arXiv 2603.26380)

## Key insight

Static hybrid schemes (alternating FA/SWA with fixed ratio) limit efficient allocation of computation. SwiAttn enables **dynamic routing** between full attention and SWA for each token at each layer.

## Architecture

- A router is inserted before each attention module.
- For each token at each transformer layer, the router dynamically decides whether to process by full-attention branch (global aggregation) or SWA branch (efficient local matching).
- Adaptive regularization objective encourages the model toward efficiency (SWA branch).
- Continual pretraining transfers knowledge from pretrained FA models to the hybrid architecture.

## Results

- Tested on **23 benchmark datasets** across 4K and 32K context lengths
- **6.3% improvement** over StaticHybrid baseline on long-context understanding
- Uses full attention less frequently while achieving better performance
- Kernel implementation available at github.com/YushengZhao/SwitchAttention

## Relevance to M2R

SwiAttn validates the dynamic routing paradigm. For M2R, instead of fixed layers 0-2 being SWA and 3-5 being Linear, a learned router could dynamically select between SWA and Linear attention per token per layer.

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
