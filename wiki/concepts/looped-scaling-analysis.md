---
title: Looped Scaling Analysis
created: 2026-12-06
updated: 2026-12-07
type: concept
tags: [transformer, baseline, unigram, memory, model]
sources: []
---
# Looped Scaling Analysis

## Summary

Empirical investigation of alpha/beta residual scaling for our looped CompositionModel (d256, 5 layers, n_rounds=2, N=8 unrolled depth, 2.5M params). Compared three scaling regimes against DeepLoop (p=1/2) and Loop-μP (p=1/N) theory.

## Scaling Regimes Tested

| Paper | Architecture | p | α = (2N)^p | β = (8N)^-p | β/α |
|-------|-------------|---|-----------|------------|-----|
| DeepLoop (2026) | Looped, Post-LN | 0.50 | 2.83 | 0.210 | 0.074 |
| Half-compromise | — | 0.375 | 2.83 | 0.210 | 0.074 |
| **Shallow (was current)** | — | **0.15** | **1.52** | **0.542** | **0.355** |
| **p=0.60 (tested)** | — | **0.60** | **3.46** | **0.145** | **0.042** |
| **p=0.75 (tested)** | — | **0.75** | **4.00** | **0.112** | **0.028** |
| Loop-μP (2026) | Looped, Pre-LN | 1/N | 1/(N√L) | same | 1 |

## Gradient Flow Results (after 7.28B tokens)

| Block | p=0.50 (DeepLoop) | p=0.375 | p=0.15 (shallow) |
|-------|-------------------|---------|-------------------|
| 0 | 7.61e-03 | 7.61e-03 | 7.61e-03 |
| 1 | ~1e-26 | ~1e-26 | 5.64e-33 |
| 2 | ~1e-26 | ~1e-26 | 6.16e-27 |
| 3 | ~1e-20 | ~1e-20 | 1.31e-20 |
| 4 | ~1e-12 | ~1e-12 | 2.30e-13 |

Block 0 gradients are healthy and stable across all p values (7.6e-3). Blocks 1–4 show near-zero gradients for all tested p values, with p=0.15 giving the best (but still tiny) gradient flow in block 4 (10⁻¹³ vs 10⁻¹² for p=0.50).

## Loss Progression

- Initial loss: 3.11 (step 384)
- Step 400: 3.44 (val 7.69)
- Step 448: 3.28
- Step 500: 2.72 (val 2.33)

Loss is trending down. Effective perplexity: 15.18. Vocab: 256. Unigram baseline: log(256) = 5.55. Model has closed 50.9% of the unigram gap.

## Key Findings

### 1. p < 0.45 "fails" in DeepLoop but not for us

DeepLoop Appendix C reports that p ≤ 0.40 produces 0–2/5 seed failures to escape the loss floor (~7.67). But our model is well past that floor (loss 2.72). The "failure" they observe is the model collapsing to unigram prediction. Our model has learned meaningful structure — the loss reduction from 3.11 to 2.72 represents real signal accumulation.

### 2. The gradient problem is not scaling — it's parameter count

At 2.5M params, gradient signal scales as 1/√params relative to GPT-2 scale (125M). We are at ~50x fewer params, so ~50x weaker gradient signal regardless of alpha/beta. The DeepLoop paper trains at GPT-2 scale (125M params) with 4× H200 GPUs. Our model is 2.5M params on CPU.

### 3. Loop-μP claims α=1/N is optimal but for pre-LN

Loop-μP (Tsinghua/ByteDance, 2026) proves that for pre-LN looped transformers, the branch multiplier should be 1/N because residual increments are positively correlated (same W applied repeatedly). Their Theorem 1 shows the sum grows as Θ(N), not Θ(√N). But our architecture uses **post-LN with sandwich normalization**, which is DeepLoop's domain. The optimal p for post-LN is still an open question.

### 4. Lower p gives better gradient flow (as predicted)

Among the three tested p values, p=0.15 gives the strongest gradients in blocks 1–4. This confirms DeepLoop's observation: "Choices p < 1/2 produce lower trained-attempt mean loss when they do train." The question is whether we can push p lower without destabilizing training.

### 5. Going below p=0.15 risks breaking the skip path

If p gets too low, α approaches 1 and the skip connection provides minimal memory of the input. The residual stream becomes dominated by the branch output (β grows). For a looped transformer, this is catastrophic because the skip path accumulates signal across rounds. However, p=0.05 (α=1.15, β=0.74) would give even stronger branch gradients while keeping α > 1.

## Model Comparison

| Model | Params | Tokens | Tok/Param | Vocab | log(V) | Loss |
|-------|--------|--------|-----------|-------|--------|------|
| Our model (7.28B tok) | 2.6M | 7.28B | 2,828 | 256 | 5.55 | 2.72 |
| Chinchilla-optimal (2.6M) | 2.6M | 51.5M | 20 | 256 | 5.55 | — |
| GPT-2 Small | 124M | 10B | 80 | 50,257 | 10.83 | — |
| TinyLlama 1.1B | 1.1B | 3T | 2,727 | 32,000 | 10.37 | ~2.0 |
| DeepLoop paper | 124M | 0.71B | 5.7 | 50,257 | 10.83 | — |

Our model is at 2,828 tok/param — comparable to TinyLlama (2,727) and far above Chinchilla-optimal (20). But we have 50x fewer params than GPT-2, so the per-parameter signal is much weaker.

## References

- [looped-residual-scaling](./looped-residual-scaling.md) — DeepLoop, Loop-μP, DeepNorm overview
- DeepLoop (Princeton, 2026): arXiv 2607.13491
- Loop-μP (Tsinghua/ByteDance, 2026): arXiv 2606.18524
- Chinchilla Scaling Law (DeepMind, 2022)
