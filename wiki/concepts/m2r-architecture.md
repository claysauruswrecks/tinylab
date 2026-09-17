---
title: M2R Architecture
created: 2026-09-07
updated: 2026-09-07
type: concept
tags: [architecture, transformer, linear-attention, moe, cpu-native]
sources: [raw/articles/outrageously-small-amx-lm-wiki-brief.md]
confidence: high
---

# M2R Architecture

## Overview
A family of tiny causal language models designed for one-core AMX training. Not Hugging Face Transformers-native. The name refers to the model code in the `m2r/` directory.

## Two Variants

### Dense Hybrid (Instruct Checkpoint)
Used in [[amx-reasoning-v1-instruct]]:
- 6 layers: `[lin, swa, swa, lin, swa, lin]`
- `d_model=256`, `d_ff=640`
- Sliding-window attention (window=256) + log-decay linear attention (`d_state=32`)
- No MoE: `n_experts=0`, but leftover knobs exist in config
- ~3.3M active params, 7.5M stored params

### Block-Routed MoE (Pretrain Experiments)
Described in thread/paper but not shipped as weights:
- 128 experts, block-routed
- ~3.65M active params
- `route_block=1024` — one routing decision per 1024 tokens
- `balance_coef=0.01`, `route_stat=prefix`, `grow_by=0.6`
- Gate: softmax, `e_start=0`

## Design Philosophy
The architecture is a **compiler/roofline paper wearing an LM costume**. Choices are justified in microseconds of GEMM dispatch and L2 residency, not in "we tried GQA because Llama did."

### Key Design Decisions
1. **Few layers (6)** — reduces dispatch overhead per sequence
2. **Hybrid linear/SWA attention** — avoids full softmax quadratic cost at 4k context
3. **ReLU² activation** — cheaper, AMX-friendly, no gate projection (vs SwiGLU)
4. **Tied embeddings** — reduces param count
5. **GQA-ish (2:1)** — balances attention quality with memory bandwidth
6. **doc_isolation** — critical for packed multi-doc sequences (SWA leaks otherwise)

### Why Linear + SWA at This Size?
Full softmax attention at 4k with d=256 is a dispatch/bandwidth loser on one core. This is the same pressure that produced Mamba, Griffin, Hymba, Nemotron-H — but here the constraint is one TMUL, not an H100.

## Related
- [[linear-attention]] — the `lin` layer technique
- [[sliding-window-attention]] — the `swa` layer technique
- [[block-routed-moe]] — MoE variant
- [[amx-reasoning-v1-instruct]] — trained model using this architecture
- [[cpu-native-training]] — where this architecture is trained
