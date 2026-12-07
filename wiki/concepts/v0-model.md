---
---
title: V0 Model — AMX Paper Replication
created: 2026-12-04
updated: 2026-12-04
type: concept
tags: [model, architecture, v0, amx, cpu-native, replication]
sources: [tinylab/model/core.py, tinylab/config.py, entities/amx-reasoning-v1-instruct.md]
confidence: high
state: [CURRENT]
---

# V0 Model — AMX Paper Replication

## Boundary

V0 is **our reproduction** of the AMX paper model. It is not the AMX paper itself; it is our code that implements the same architecture. When a claim says "the V0 model does X," it refers to our implementation, not the original paper.

## Source

- **Class:** `Model` in `tinylab/model/core.py`
- **Config:** `ModelConfig` in `tinylab/config.py`
- **Catalog family:** `"v0"` (uses `amx_bpe` tokenizer)
- **Tokenizer:** BPE, 16,384 tokens — copied from the AMX paper vocab

## Architecture (Matches AMX Paper)

- 6 layers: `[lin, swa, swa, lin, swa, lin]`
- `d_model=256`, `d_ff=640`, `d_head=32`
- Sliding-window attention (window=256) + log-decay linear attention (`d_state=32`)
- ReLU² activation (AMX paper default), tied embeddings, GQA (2:1 kv:q heads)
- RMSNorm (eps=1e-6), RoPE (base=10000)
- `doc_isolation: true` — prevents cross-document state leakage
- Sampled softmax with importance correction

## What We Changed from the Paper

| Aspect | AMX Paper | Our V0 |
|---|---|---|
| Training code | Vendored repo (`vendor/amx-reasoning-v1-instruct/`) | `tinylab/train/` — full rewrite |
| Loss | Paper uses sampled softmax | Same, but we also support CE, focal, label smoothing |
| Tokenizer | AMX BPE (16,384 tokens) | `amx_bpe` — same vocab, loaded via tinylab's tokenizer system |
| Checkpoint format | Paper's `.pt` | Our snapshot system in `tinylab/train/snapshot.py` |
| Evaluation | Paper's eval scripts | `tinylab/train/eval.py` + benchmark harness |
| MoE | Paper used 128-expert MoE in pretrain | Supported but not used in the instruct checkpoint |

## What Is the Same

- Layer topology: 6 layers, same interleaving pattern
- Hyperparameters: `d_model=256`, `d_ff=640`, `d_head=32`, window=256
- Activation: ReLU² (not SwiGLU)
- Embeddings: tied readout
- doc_isolation: enabled

## Tokenizer

V0 uses the `amx_bpe` tokenizer — the same 16,384-token vocabulary from the AMX paper. This is the only tinylab model that uses BPE by default. All other families use the Unicode byte encoder.

## Related

- [[amx-paper]] — the original AMX paper and repo
- [[amx-reasoning-v1-instruct]] — the original checkpoint's evaluation results
- [[v1-model]] — V1: six improvements on V0 (banded SWA, vectorized linear, etc.)
- [[factory-pattern]] — `_min_cfg()` factory for V0 configs
- [[m2r-architecture]] — V0 is the first of four base model variants
