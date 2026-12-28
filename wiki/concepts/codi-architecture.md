---
title: CODI (Cooperative Discovery Inference) Architecture
created: 2026-12-04
type: concept
tags: []
state: current
sources: []
updated: 2026-12-04
---

# CODI (Cooperative Discovery Inference) Architecture

## Overview

CODI (Cooperative Discovery Inference) is a transformer architecture with cooperative discovery heads that learn to attend to novel token patterns beyond the standard sliding window.

## Model Classes

| Class | File | Description |
|-------|------|-------------|
| `CodiModel` | `tinylab/model/codi_model.py` | Base CODI with standard attention + discovery head |
| `CodiAllSWAModel` | `tinylab/model/codi_allswa_model.py` | CODI with all-sliding-window attention (no linear attention blocks) |

## Key Parameters

- **discovery_lambda** (float, default 0.1): Weight of the cooperative discovery loss. Controls how strongly the model learns to attend to novel tokens.
- **n_layers** (int, default 6): Number of transformer layers.
- **d_model** (int): Model dimension.
- **d_ff** (int): Feed-forward dimension.
- **window** (int, default 64): Sliding window size for local attention.

## Architecture

```
Input → Embedding → [Layer × n_layers] → Output
                  ├── Standard SWA
                  └── Discovery Head (λ = discovery_lambda)
```

The discovery head computes a secondary attention pattern that encourages the model to notice tokens not covered by the standard sliding window. The cooperative loss is a KL divergence between the primary attention and the discovery attention, weighted by `discovery_lambda`.

## Training

Register as `codi-allswa` in the model registry:

```python
model = build_model(config, "codi-allswa", n_layers=6, discovery_lambda=0.1)
```

## Relation to SimV1

SimV1 uses a similar all-SWA approach but without the discovery head. CODI adds the cooperative discovery mechanism on top of the SimV1-style attention.

## Performance

The discovery head adds minimal compute overhead (one extra attention pass) but can improve performance on tasks requiring long-range pattern recognition.

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
