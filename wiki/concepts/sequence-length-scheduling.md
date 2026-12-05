---
title: Sequence Length Scheduling in LLM Training
created: 2026-11-12
updated: 2026-11-12
type: concept
tags: [training, pretrain, curriculum-design, optimization, efficiency, stability]
sources: [raw/articles/outrageously-small-amx-lm-wiki-brief.md]
confidence: high
state: current
---
---

# Sequence Length Scheduling in LLM Training

A family of training strategies that vary the sequence length (context window) used during pre-training over time, rather than keeping it fixed. The goal is to reduce compute cost, improve training stability, or both.

## Why It Matters

Self-attention is quadratic in sequence length, so training at long contexts is expensive. Training at short contexts is cheap but may not teach the model to attend over long distances. Sequence length scheduling tries to get both: cheap early training + long-range capability at the end.

## Methods

### Variable Sequence Length (VSL) — Cerebras, 2023

Two-stage hard switch from short to long sequence length.

- **Stage-1:** Train with short sequences (e.g., 512 or 2K tokens) for the bulk of training.
- **Stage-2:** Switch to target long sequences (e.g., 8K) for a small fraction of remaining steps.
- No architectural changes or hyperparameter tuning between stages.
- **Cerebras results (GPT-3 125M, Pile dataset):** 2K→8K uses **29% fewer FLOPs** than training at 8K all the way through, with **equal model quality**. 512→2048 uses **13.8% fewer FLOPs**.
- The Stage-1 model only learns to attend up to its training length. Stage-2 adapts it to longer sequences.
- VSL compounds with better position embeddings (ALiBi) and Flash Attention.
- [Cerebras blog post](https://www.cerebras.ai/blog/variable-sequence-length-training-for-long-context-large-language-models)

### Sequence Length Warmup — Stability-Efficiency Dilemma, NeurIPS 2022

Gradual linear increase of sequence length over the first portion of training.

- **Pacing function (linear):** `seq_len(t) = start + (end - start) × min(t/T, 1)`
  - `start` = minimum sequence length (typically 8 or small value)
  - `end` = full target sequence length
  - `T` = warmup duration (a few multiples of LR warmup steps)
- **Motivation:** Long sequences at the start of training produce extreme gradient variance, causing instability. Starting short stabilizes gradients; ramping up preserves efficiency.
- **GPT-2 117M results:** Enables **8× larger batch size** and **4× larger learning rate** without divergence. Reduces training tokens by **2.2×** and wall-clock time by **3.7×**.
- **GPT-3 125M results:** Enables **8× larger batch size** and **40× larger learning rate**. Retains **99% of zero-shot accuracy** using **10× less data** and **17× less time**. Baseline diverges under same settings.
- Tuning strategy: Start with `seqlens=8`, find longest `T` that does not cause validation perplexity to fluctuate more than 1.3× during first 10K steps.
- [Paper: The Stability-Efficiency Dilemma](https://proceedings.neurips.cc/paper_files/paper/2022/file/aac02401755a65904cf977a33136af4a-Paper-Conference.pdf)

### Length Curriculum + Randomized YaRN — 2025

Combines YaRN positional extrapolation with a curriculum that gradually exposes the model to longer positional distributions.

- During short-context training, tokens are assigned YaRN positional encodings sampled from a **larger position range** than their actual position.
- Length curriculum gradually increases the maximum sampling length across epochs (8K → 16K → 24K → ...).
- At inference, standard YaRN is used.
- **Results:** Consistent improvements on BABILong and MRCR benchmarks at lengths from 16K to 128K. Gains largest at far out-of-distribution lengths.
- The key insight: progressively exposing models to OOD positional distributions improves length generalization.
- [Paper: Randomized YaRN](https://arxiv.org/abs/2606.23687)

### ProLong Two-Stage Training — Princeton, 2024/2025

Continued training at progressively longer sequence lengths with RoPE base and LR resets. See [[prolong-long-context-training]].

- **Stage-1:** 20B tokens at **64K** sequence length (initialized from Llama-3-8B-Instruct).
- **Stage-2:** 20B tokens at **512K** sequence length.
- **RoPE base reset:** Changed from 8×10⁶ (64K) to 1.28×10⁸ (512K) between stages.
- **LR schedule reset** between stages.
- **Key finding — longer training length helps:** Training at 512K improved performance at 64K evaluation length on every metric (Recall 98.5 vs 95.0, RAG 56.9 vs 56.4, Re-rank 32.9 vs 28.0, ICL 79.2 vs 78.8).
- **Key finding — only-long-data hurts:** Training only on long-context data degrades both long and short context performance. Optimal mix: **60% long data + 40% short data**.
- **Hypothesis for why longer helps:** A document of length `n×d` has `(n-1)(d-1)` more dependencies of distance `d` than `n` documents of length `d`.
- [Paper: How to Train Long-Context Language Models (Effectively)](https://arxiv.org/abs/2410.02660)

### Randomized YaRN — 2026

Combines YaRN positional extrapolation with randomized positional encoding and a length curriculum during fine-tuning. See [[randomized-yarn]].

- During short-context training, tokens get YaRN positional encodings sampled from a **larger position range** than their actual position
- Length curriculum gradually increases the maximum sampling length across epochs (8K → 16K → 24K → ...)
- At inference, standard YaRN is used
- **Results:** Randomized YaRN achieves 90.3% accuracy on BABILong (vs 42.4% for Trained YaRN) on OOD 16K-128K. Gains largest at far out-of-distribution lengths.
- **Key insight:** Progressively exposing models to OOD positional distributions improves length generalization.
- [Paper: Randomized YaRN Improves Length Generalization for Long-Context Reasoning](https://arxiv.org/abs/2606.23687)

### CLEX — 2023

Found proportional scaling law for context extension.

- To scale context from 4K → 64K, train proportionally at 16K (4× scaling).
- Scaling training data size does NOT directly affect extrapolation ability.
- Models trained with 0.25B or 2B tokens at 4K sequence length achieve comparable PPLs when evaluated at 16K or 32K.
- [Paper: CLEX](https://arxiv.org/abs/2310.16450)

### Dataset Decomposition — 2024

Variable sequence length curriculum for faster training.

- Uses variable sequence lengths during training to speed up LLM training.
- Reports significant speedups at longer context lengths.
- [Paper: Dataset Decomposition](https://arxiv.org/abs/2405.13226)

## AMX Paper Context

The AMX model (Diamos, Sep 2026) was trained at a **fixed 4096 sequence length** throughout all 4.91B pretrain tokens. No sequence length scheduling was used. Their focus was on roofline-optimized architecture (few large GEMMs on one AMX core) and data curation, not context length extension. The model ships with a 4K context window.

## Practical Recommendations

For a composition model targeting 64K inference context:

1. **Pretrain at 16K for the bulk of tokens**, then switch to 64K for the final fraction. This follows the VSL pattern and saves compute.
2. **Consider gradual ramp** (Sequence Length Warmup) over 30% of remaining steps instead of a hard switch — reduces gradient variance spikes.
3. **Reset RoPE frequency base** when switching to longer sequences (ProLong practice).
4. **Reset LR schedule** at stage boundaries.
5. **Mix in short data** during the long-stage — training only at long sequences degrades short-context retention.
6. **No embedding retraining needed** — all cited methods continue from a trained checkpoint without rebuilding embeddings.
7. **16K→64K is the standard pattern** — Cerebras showed 2K→8K saves 29% FLOPs with equal quality. Our 16K→64K would follow the same pattern.

## Key Trade-offs

| Approach | Compute Savings | Stability | Complexity | Best For |
|---|---|---|---|---|
| VSL (hard switch) | 14–29% FLOPs | Neutral | Low | Budget-constrained pretrain |
| Seq Len Warmup | Enables 8–40× larger batch/LR | High | Medium | Preventing divergence at scale |
| Length Curriculum + YaRN | Neutral | High | Medium | Long-context generalization |
| ProLong (longer-than-target) | More compute, better results | Neutral | Medium | Maximum long-context quality |

## See Also

- `[[recurrent-looped-transformer]]` — mentions curriculum: start with short sequences, gradually increase length
- `[[exposure-bias-literature-review]]` — mentions curriculum: start with short sequences, increase length over time
- `[[outrageously-small-amx-lm-wiki-brief]]` — AMX model trained at fixed 4096 sequence length
- `[[kaplan-hoffmann-scaling]]` — compute-optimal training ratios
- `[[swa-architecture-reasoning-research]]` — mentions adaptive curriculum in generator training
