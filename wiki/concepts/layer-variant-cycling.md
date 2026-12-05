---
---
title: Layer Variant Cycling
type: concept
tags: [benchmark, grid, architecture-search, layer-variants, training]
created: 2026-09-29
updated: 2026-09-29
sources: [raw/articles/layer-variant-cycling.md]
state: draft
---

# Layer Variant Cycling (TODO)

## Status

**TODO: Not yet implemented in training grid.**

## Overview

The `train.py` `build_model` function supports 14 layer variants for the base v0 model. These variants override the default model configuration (d_model, n_layers, window, d_ff, all_swa flag) to test different architectural choices:

## Available Layer Variants (v0 only)

| Model Name | d_model | n_layers | window | d_ff | all_swa |
|---|---|---|---|---|---|
| v0-allswa | 128 | 2 | 512 | 512 | true |
| v0-allswa-4l | 128 | 4 | 512 | 512 | true |
| v0-allswa-3l | 128 | 3 | 512 | 512 | true |
| v0-allswa-2l | 128 | 2 | 512 | 512 | true |
| v0-allswa-2l-d128 | 128 | 2 | 512 | 512 | true |
| v0-allswa-2l-f1024 | 128 | 2 | 512 | 1024 | true |
| v0-allswa-2l-w128 | 128 | 2 | 128 | 512 | true |
| v0-d192 | 192 | 2 | 512 | 512 | false |
| v0-allswa-2l-w64 | 128 | 2 | 64 | 512 | true |
| v0-allswa-2l-w128-f1024 | 128 | 2 | 128 | 1024 | true |
| v0-allswa-3l-w128 | 128 | 3 | 128 | 512 | true |
| v0-allswa-6l-d192 | 192 | 6 | 512 | 512 | true |
| v0-allswa-2l-d192 | 192 | 2 | 512 | 512 | true |
| v0-allswa-1l | 128 | 1 | 512 | 512 | true |

## Scope

These layer variants only apply to the base v0 `Model` class. The following model types do NOT cycle layer variants:

- **v1**: Uses `V1Model` with `banded_swa` + `vectorized_lin` layers internally
- **v2**: Uses `V2Model` with fixed `LinearAttentionBlock` layers
- **hybrid**: Uses `HybridModel` with both attention types
- **lotus**: Uses its own SWA-based chain architecture
- **codi**: Uses SWA blocks for encoder/decoder
- **simcot**: Uses SWA blocks with memory
- **composition**: Uses SWA blocks with expert routing

## Implementation

To add a layer variant to the training grid, add an experiment to `experiments_grid_all.yaml` with:

```yaml
- name: all-v0-allswa-2l-w64
  model: v0-allswa-2l-w64
  d_model: 128
  n_layers: 2
  window: 64
  d_ff: 512
  all_swa: true
```

The `build_train_args` function in `launch.py` will pass all non-None override fields as CLI arguments to `train.py`.

## TODO

1. Add all 14 layer variants to the training grid
2. Consider whether v1/v2 should get their own layer variant systems
3. Consider whether specialized models should get architecture sweeps

## See Also

- [[training-grid-sweep]] — Suite 18 training sweep
- [[grid-bench-overview]] — full suite list
- [[models|V0 Model]] — base model architecture
