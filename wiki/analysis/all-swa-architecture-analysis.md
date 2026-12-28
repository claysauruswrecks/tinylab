---
title: All-SWA Architecture Analysis
created: 2026-10-28
type: analysis
tags: [swa, simcot, codi, architecture-analysis]
sources: []
confidence: high
state: draft
sources: [raw/analysis/all-swa-analysis.md]---
updated: 2026-12-28
---

# All-SWA Architecture Analysis

## Question
Are simcot/codi pure all-SWA models, or do they use mixed architectures?

## Findings

### simcot (SimCoTModel) — NOT pure all-SWA
SimCoT uses a two-path architecture with encoder/decoder split:
- **Encoder**: n_layers SWA blocks (all SWA, no mixed types)
- **Decoder**: n_layers SWA blocks (all SWA, no mixed types)
- **Readout**: GRU memory + cross-attention projection

Both encoder and decoder use `Block(c, "swa")` — so within each path, all blocks are SWA. But the **encoder/decoder split** means not all layers are the same path. The encoder processes tokens once, then the decoder iteratively refines with GRU memory and cross-attention.

### codi (CodiModel) — NOT pure all-SWA
Codi also uses a two-path architecture:
- **Encoder**: n_layers SWA blocks
- **Decoder**: 1 layer SWA block
- **Readout**: GRU memory + discovery head with latent tokens

The decoder has only 1 layer (not n_layers), making it an asymmetric split. The discovery head adds a secondary output path for "discovery tokens" (chain-of-thought-like latent reasoning).

### fastsimcot (FastSimCoTModel) — YES, all-SWA
FastSimCoT is the **single-path all-SWA** model:
- **Single path**: n_layers SWA blocks (no encoder/decoder split)
- **Readout**: GRU memory + attention-projection
- All layers are SWA blocks in a single forward pass

### v0-allswa (Model class) — YES, all-SWA
The base `Model` class with `layer_types = ("swa", ...)` is pure all-SWA:
- Single path, all SWA blocks
- No GRU memory, no encoder/decoder split
- Standard causal language model output

## Key Architectural Differences

| Model | Path | Layers | SWA Blocks | GRU | Encoder/Decoder Split |
|-------|------|--------|------------|-----|----------------------|
| simcot | 2-path | n + n | Yes | Yes | Yes |
| codi | 2-path | n + 1 | Yes | Yes | Yes |
| fastsimcot | 1-path | n | Yes | Yes | No |
| v0-allswa | 1-path | n | Yes | No | No |

## All-SWA Variants Created

### simcot-allswa
Single-path merger of SimCoT architecture. Merges simcot's encoder/decoder into one path of SWA blocks with SimCoT-style structured memory (GRU + attention-projection readout).

**Files**: `tinylab/model/simcot_allswa_model.py`, registered as `simcot-allswa` model type.

**V36 config**: d_model=128/256, n_layers=4/6, d_mem=16/32, window=64/128/256, lr=0.0001-0.0003.

### codi-allswa
Single-path merger of Codi architecture. Merges codi's encoder/decoder into one path of SWA blocks with Codi's discovery head (latent tokens + discovery lambda).

**Files**: `tinylab/model/codi_allswa_model.py`, registered as `codi-allswa` model type.

**V37 config**: d_model=128/256, n_layers=4/6, window=64/128/256, discovery_lambda=0.1/0.5, lr=0.0001-0.0003.

## Hypothesis
The encoder/decoder split in simcot/codi may hurt autoregressive stability because:
1. The encoder processes the full sequence once (good for teacher forcing)
2. The decoder then needs to iterate autoregressively with GRU memory
3. This creates a mismatch: encoder sees full context, decoder must recover from partial predictions

A single-path all-SWA model (fastsimcot, simcot-allswa, codi-allswa) processes everything in one forward pass, so the GRU memory is trained on the same context the encoder sees. This may improve autoregressive stability.

## Status
- simcot-allswa and codi-allswa model types created and registered
- Training scripts: V36 (simcot-allswa) and V37 (codi-allswa)
- Grid config: `tinylab/bench/experiments_allswa.yaml` with 9 experiments
- Makefile target: `make train-allswa`
- Training not yet launched (pending user decision)

## References
- `tinylab/model/simcot_model.py` — original SimCoT (2-path)
- `tinylab/model/codi_model.py` — original Codi (2-path, 1-layer decoder)
- `tinylab/model/fast_simcot_model.py` — FastSimCoT (1-path all-SWA)
- `tinylab/model/simcot_allswa_model.py` — new simcot-allswa (1-path)
- `tinylab/model/codi_allswa_model.py` — new codi-allswa (1-path)

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
