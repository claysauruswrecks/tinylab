---
---
title: AMX Paper / amx-reasoning-v1-instruct
created: 2026-12-04
updated: 2026-12-04
type: entity
tags: [model, architecture, amx, cpu-native, tiny-models]
sources: [entities/amx-reasoning-v1-instruct.md, raw/articles/outrageously-small-amx-lm-wiki-brief.md]
confidence: high
state: [CURRENT]
---

# AMX Paper / amx-reasoning-v1-instruct

## Boundary

This page documents the **original AMX research** by Gregory Diamos et al. — the source of truth for what the AMX paper claims. Everything in tinylab that is not explicitly marked as "AMX paper" is our work, not theirs.

## What It Is

- **Paper:** arXiv:1910.09362 — "Outrageously Small Neural Networks" (Diamos et al., 2026)
- **Model card:** [gdiamos/amx-reasoning-v1-instruct](https://huggingface.co/gdiamos/amx-reasoning-v1-instruct) (Apache-2.0)
- **Repo:** Vendored in `vendor/amx-reasoning-v1-instruct/`
- **Scale:** 7.5M total params, 3.3M active params
- **Training:** One Intel AMX core, ~5.4B tokens over three stages

## Architecture (AMX Paper Original)

- 6 layers: `[lin, swa, swa, lin, swa, lin]`
- `d_model=256`, `d_ff=640`, `d_head=32`
- GQA (2:1 kv:q heads), sliding window=256, linear attention `d_state=32`
- ReLU² activation (AMX paper default — tinylab switched to GELU for CompositionModel on 2026-12-07), RMSNorm, RoPE base=10000, tied embeddings
- `doc_isolation: true`
- **Shipped checkpoint:** dense hybrid (no MoE, `n_experts=0`), despite pretrain experiments using 128-expert MoE

## What We Replicated (V0)

See [[v0-model]] for the full description of our replication. Key points:

- We reproduced the AMX paper's architecture in `tinylab/model/core.py` as the `Model` class
- The AMX paper used BPE tokenizer (16,384 tokens); our V0 uses `amx_bpe` tokenizer from the same vocab
- The AMX paper's training code is in the vendored repo; our training loop is in `tinylab/train/`
- We kept the architecture (6-layer hybrid, same hyperparameters) but the training infrastructure is entirely our own

## What Is NOT the AMX Paper

- V1, V2, Hybrid, Composition, and all other model families are tinylab extensions
- The training grid, benchmark harness, and all 54 suites are tinylab
- The LoGo attention, SSD global branch, MoL, and all post-V0 components are tinylab
- The LittleCurriculum dataset and all synthetic data pipelines are tinylab

## Related

- [[v0-model]] — our replication of the AMX paper model
- [[amx-reasoning-v1-instruct]] — model card and evaluation results for the original checkpoint
- [[cpu-native-training]] — where the AMX paper was trained
- [[intel-emerald-rapids]] — the hardware platform
- [[2026-12-09-amx-throughput-optimization|AMX Throughput Optimization — GEMM and Dispatch Strategies]] — Diamos blog post analysis: dispatch floor, GEMM size requirements, ReLU² vs SiLU, fused kernels. Applied to our SSD re-inject architecture.
- [[2026-12-09-frontier-throughput-research|Frontier Research — Throughput Optimization]] — 8 recent papers (Sep–Nov 2026): AttnFuse (fused attention DSL, 2.1×), Mamba-3 MIMO (decode arithmetic intensity), Hyperscale Lottery (MIMO hurts B=1), Fused-Softmax (softmax on matrix cores), TLX GLU fusion (1.8× MLP), PyTorch Inductor epilogue fusion, TileGEMD (AMX tile reuse). Prioritized action items for our SSD re-inject architecture.
