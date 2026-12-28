---
title: SimV1 Architecture
created: 2026-12-04
type: concept
tags: []
state: current
sources: []
updated: 2026-12-04
---

# SimV1 Architecture

## Overview

SimV1 is a simplified all-sliding-window transformer that replaces the hybrid attention pattern of SimCoT with uniform local attention across all layers.

## Model Class

| Class | File | Description |
|-------|------|-------------|
| `SimV1Model` | `tinylab/model/simv1_model.py` | SimV1 with uniform sliding window attention |
| `SimCoTAllSWAModel` | `tinylab/model/simcot_allswa_model.py` | SimCoT with all-SWA + memory tokens |

## Key Parameters

- **n_layers** (int, default 6): Number of transformer layers.
- **d_mem** (int, default d_model): Memory token dimension (for SimCoT-AllSWA only).
- **d_model** (int): Model dimension.
- **d_ff** (int): Feed-forward dimension.
- **window** (int, default 64): Sliding window size.

## Architecture

```
Input → Embedding → [Layer × n_layers] → Output
                  └── All Sliding Window Attention
```

All layers use sliding window attention only (no linear attention, no global attention). This simplifies the attention pattern and can improve throughput on hardware with good SWA support.

## Training

Register as `simv1` or `simcot-allswa`:

```python
# SimV1 (no memory tokens)
model = build_model(config, "simv1", n_layers=6)

# SimCoT-AllSWA (with memory tokens)
model = build_model(config, "simcot-allswa", n_layers=6, d_mem=256)
```

## Relation to SimCoT

SimCoT uses a hybrid pattern: 3 layers of sliding window + 3 layers of linear attention. SimV1 replaces this with 6 layers of sliding window only.

## Throughput

All-SWA models typically achieve higher throughput than hybrid models on AMX-enabled hardware, since the attention pattern is uniform and can be optimized with a single kernel.

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
