---
---
title: Factory Pattern — _min_cfg()
created: 2026-09-29
updated: 2026-09-29
type: concept
tags: [model, config, factory]
sources: [tinylab/bench/utils/min_cfg_factory.py]
state: draft
---

# Factory Pattern — _min_cfg()

## Summary

The `_min_cfg()` factory (in `tinylab/bench/utils/min_cfg_factory.py`) creates minimal model configs for rapid benchmarking. Instead of each model having its own default config function, one factory handles all 14 model types (13 via ModelConfig + 1 V1Config).

## Usage

```python
from tinylab.bench.utils.min_cfg_factory import _min_cfg

cfg = _min_cfg("model")       # minimal v0 config (ModelConfig)
cfg = _min_cfg("V1Model")     # minimal v1 config (V1Config)
cfg = _min_cfg("CoconutModel")  # coconut config
# ... all 14 model types
```

## Supported Models

model, V1Model, CoconutModel, CodiModel, SimCoTModel, CompositionModel, RLTModel, FPRMModel, SandwichModel, ChainPoolModel, LotusModel, SpecRouterModel, BestBlockModel, UltraModel

## Design Notes

- FPRMModel does not take a ModelConfig — it takes init_std, fp_thresh, etc. directly.
- V1Model uses V1Config (not ModelConfig) with d_model=256, d_head=32, latent_dim=128 as defaults.
- All model constructor defaults were set to minimal sizes (n_layers=1, latent_tokens=1) in Phase 1.1a.

## See Also

- [[grid-bench-overview]] — where _min_cfg() is used in Suite 4
- [[model-composition-hierarchy]] — the 16 models built via this factory
