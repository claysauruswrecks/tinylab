---
source_url: local ingest (no URL recorded)
ingested: 2026-11-27
sha256: cbe77528c0be7f15465ac4855ede4cec07ee3b1664a79c300b7a6a598af95a86
---
# GeNE: Context Length Extension via Generalized Extrapolation Scale

Source: Findings of ACL 2024, "Context Length Extension via Generalized Extrapolation Scale"

Authors: Linhan Li, Huaping Zhang — Beijing Institute of Technology

## Method

Generalized extrapolatioN scalE (GeNE) randomly scales the extrapolation ratio during fine-tuning to make the model adapt to denser position embedding patterns.

### Batch-wise Random Scaling

- For interpolation-based methods, longer test contexts produce denser position embeddings (especially for dimensions above the critical dimension), leading to higher perplexity
- GeNE randomly increases the extrapolation ratio in each batch so it exceeds N_train / N_0
- Formula: r̃ = s̃ · r, where s̃ is sampled from {1, ..., s} uniformly
- The extrapolation ratio s = r · s enables adaptation to denser patterns, while r ensures the model doesn't forget the max range
- The range between r and r·s serves as a gradual transition

### Interpolation Method

GeNE adopts NTK-by-parts interpolation (same as YaRN's approach):
- Low-frequency dimensions (below critical): full extrapolation
- High-frequency dimensions (above critical): interpolation
- Middle dimensions: linear ramp between

## Results (PPL on test set)

| Method | Proof-pile 4k | 8k | 16k | 32k | 64k |
|---|---|---|---|---|---|
| PI | 2.94 | 2.72 | 2.57 | 2.59 | 3.48 |
| Dy-NTK | 3.10 | 2.71 | 2.56 | 2.47 | 2.67 |
| YaRN | 2.84 | 2.63 | 2.54 | 2.39 | 2.44 |
| CLEX | 3.26 | 2.62 | 2.534 | 2.37 | 2.43 |
| **GeNE** | **2.91** | **2.64** | **2.535** | **2.38** | **2.40** |

GeNE achieves stable extrapolation on 64K contexts by training on 16K length.

## Relevance to M2R

GeNE's **batch-wise random scaling** is exactly the "BRS" (Batch-wise Random Scaling) mentioned in our wiki's `context-window-extension.md` as a potential improvement. It is the same idea as GeNE: randomly sample the extrapolation ratio per batch.

For our implementation:
- The `yarn_factor` config currently uses a fixed scale
- Adding `yarn_random_scale` would implement GeNE's batch-wise random scaling
- Sample s̃ from {1, ..., yarn_factor} per batch and multiply the extrapolation ratio

## See Also

- [[architecture-search-methodology]]
- [[no-positional-encoding]]
- [[yarn-rope-extension]]
