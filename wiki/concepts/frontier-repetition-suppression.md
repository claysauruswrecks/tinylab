---
title: Frontier Repetition Suppression Methods
created: 2026-11-20
updated: 2026-11-20
type: concept
tags: [training, repetition-suppression, frontier, cpu-native]
sources: [arxiv.org/abs/2304.10611, arxiv.org/abs/2409.19877, arxiv.org/abs/2504.20131, arxiv.org/abs/2505.10860, arxiv.org/abs/2404.10830]
confidence: high
state: draft
---

# Frontier Repetition Suppression Methods

## Overview

This page consolidates all frontier methods for suppressing repetition in language models that are better or complementary to the original AMX paper's approach (sampled softmax + SFT).

## Methods Ranked by CPU Training Suitability

### 1. Unlikelihood Loss (Token-level) — arXiv:2304.10611
- **Training cost:** zero overhead vs baseline
- **Effectiveness:** cuts token repetition by 51%
- **CPU suitability:** EXCELLENT — no extra forward pass
- **Composable with:** sampled softmax, imitation loss, adaptive softmax
- **Recommended alpha:** 0.1 (matches our imitation_lambda scale)

### 2. LZ Penalty — arXiv:2504.20131
- **Training cost:** N/A (inference-time only)
- **Throughput overhead:** 0.03-0.55% on GPU
- **Effectiveness:** effectively zero degenerate repetition (better than both frequency and repetition penalties)
- **CPU suitability:** GOOD for inference, needs implementation for CPU
- **How it works:** uses LZ77 compression codelengths to modulate logits. Penalizes based on n-gram match length and recency.
- **Hyperparameters:** alpha=0.15, window=512, buffer=32 (work across models with minimal tuning)

### 3. FTPO (Final Token Preference Optimization) — arXiv:2510.15061 (Antislop, Oct 2025)
- **Source:** Paech et al., Antislop framework
- **Training cost:** Low — individual token updates, minimal gradient computation
- **Effectiveness:** 90% slop reduction while maintaining GSM8K, MMLU, creative writing scores
- **CPU suitability:** GOOD — operates on existing logits, no extra forward pass
- **Key insight:** Surgically adjusts logits only where banned pattern appeared in inference trace
- **Multi-part regularization:** Prevents degradation (unlike DPO which loses writing quality)
- **Outperforms DPO** on 30,000-token generations
- **Hyperparameters:** alpha=0.1 (MSE tether), margin=0.5 (gradient nullification)
- **Optional:** controlled by `fpto.enabled`, `fpto.alpha`, `fpto.margin` config flags

### 4. DRY-C (Exponential Count Penalty) — arXiv:2610.24715
- **Source:** "When Do Repetition Loops Lock?" (Oct 2026)
- **Implementation status:** ✅ Implemented in `inference/common.py`
- **Training cost:** N/A (inference-time only, complements LZ Penalty)
- **Effectiveness:** Cuts loops from 167 to 34 (80% reduction); cuts loops reaching length limit from 150 to 0
- **Key insight:** DRY sampler has a "blind spot" — sequence breakers cap the penalty at `λb^(g-1-a)` for loops whose longest breaker-free run has g tokens. 61% of locked units with g=6 stay locked under DRY.
- **DRY-C fix:** Add a count term that grows exponentially with the number of verbatim recurrences, up to its look-back window. This closes the blind spot.
- **Accuracy impact:** DRY's own length term costs 2.5–14.2 points on GSM8K/MATH-500; DRY-C keeps the default sampler's accuracy
- **CPU suitability:** GOOD for inference (simple counting, no compression needed)
- **Overflow protection:** Exponent clamped to 20 (2^20 = 1M), penalty clamped to 1e6
- **Composable with:** LZ Penalty (DRY-C handles training-time loops, LZ handles inference-time)
- **Optional:** controlled by `--dry-c` CLI flag, `dry_c.lambda`, `dry_c.base`, `dry_c.breakers` config flags

### 3. Unlikelihood Loss (Sequence-level) — arXiv:2304.10611
- **Training cost:** 29x slower (iterative n-gram checks)
- **Effectiveness:** cuts n-gram repetition by 90%
- **CPU suitability:** POOR — too expensive for CPU training
- **Optimization path:** could be batched or approximated on CPU

### 4. Contrastive Token Learning with Similarity Decay (CTSD) — arXiv:2409.19877
- **Training cost:** unknown (contrastive)
- **Effectiveness:** outperforms existing approaches in precision and generalizability
- **CPU suitability:** UNTESTED
- **Deployed at:** Alibaba.com (8 multilingual sites, full traffic)

### 5. DeepSeekMoE Shared Experts + Normalized Sigmoid — arXiv:2505.10860
- **Training cost:** shared experts have faster convergence (fewer tokens needed)
- **Effectiveness:** reaches final performance in 70-80% of training steps
- **CPU suitability:** GOOD — shared experts reduce dispatch count
- **Implementation:** add always-active MLP branch + normalized sigmoid gating

## Comparison to AMX Methods

| Method | Ghost Tokens | Repetition | Throughput | CPU Cost |
|--------|-------------|------------|------------|----------|
| AMX: Sampled Softmax | Reduces | Some | High | Low |
| AMX: Ban List | Blocks | Some | High | None |
| AMX: Adaptive Softmax | Eliminates | Moderate | Medium | Medium |
| Unlikelihood (token) | Training | Excellent | Low | None | Implemented: `composition_model.py::unlikelihood_loss` |
| Unlikelihood (sequence) | Training | Excellent | Low | High | Not yet implemented |
| LZ Penalty | No effect | Excellent | High | Low | Implemented: `inference/common.py::lz_penalty_logits`, CLI flags `--lz-penalty`, `--lz-alpha`, `--lz-window`, `--lz-buffer` |
| FTPO (Antislop) | No effect | Excellent | High | Low | Not yet implemented |
| DRY-C | No effect | Excellent | High | Low | Implemented: `inference/common.py::dry_c_penalty_logits`, CLI flags `--dry-c`, `--dry-c-lambda`, `--dry-c-base`, `--dry-c-breakers`, `--dry-c-lookback` |
| Imitation Loss (DySI) | No effect | Moderate | Low | High | Implemented: `composition_model.py::imitation_loss` |
| LoGo (Dynamic Local-Global) | No effect | Moderate | High | Low | Not yet implemented — token-level dynamic attention (arXiv:2608.29539) |
| NoMAD-Attention | N/A | N/A | High | Excellent | Not yet implemented — SIMD register lookups for CPU (arXiv:2403.01273) |

## Recommended Stack for CPU Training

For best quality with >20k tok/s throughput:

1. **Pretrain:** Baseline tied CE + unlikelihood token-level (alpha=0.1) — `--unlikelihood-alpha 0.1`
2. **SFT:** Sampled softmax (n_neg=128) + unlikelihood token-level (alpha=0.1) — `--unlikelihood-alpha 0.1 --adaptive-softmax-sample-softmax --n-negatives 128`
3. **Inference:** LZ penalty (alpha=0.15, window=512, buffer=32) + DRY-C (lambda=2.0, base=3)

This stack gives us:
- Ghost token mitigation (sampled softmax)
- Repetition suppression during training (unlikelihood)
- Degenerate repetition elimination at inference (LZ penalty)
- All composable and optional

## Implementation Status

1. **✅ DONE:** Token-level unlikelihood loss (zero overhead) — `composition_model.py::unlikelihood_loss`
2. **✅ DONE:** Unlikelihood loss config wiring — `config.py`, `model_kwargs.py`, `train/config.py`, `train/cli.py`, `train/models.py`, `train/loop.py`
3. **✅ DONE:** LZ penalty for inference (0.03-0.55% overhead on GPU) — `inference/common.py::lz_penalty_logits`
4. **✅ DONE:** DRY-C penalty for inference (negligible cost) — `inference/common.py::dry_c_penalty_logits`
5. **TODO:** FTPO (Antislop) — low cost, 90% slop reduction
6. **TODO:** Sequence-level unlikelihood (29x cost, needs optimization)
7. **TODO:** CTSD (untested on CPU, deployed at Alibaba)

## Related

- [[sampled-softmax]] — AMX's primary repetition solution
- [[imitation-loss]] — DySI KL divergence for quality improvement
- [[adaptive-softmax]] — trains all vocab rows
- [[block-routed-moe]] — MoE with DeepSeekMoE improvements
- [[banded-swa]] — document boundaries for long-context
- [[unlikelihood-loss]] — detailed implementation plan
- [[component-verification]] — NoPE/SWAN verified: NoPE layers interleaved with SWA-RoPE create synergistic effect — NoPE layers develop more robust representations
- [[composition-throughput-history]] — historical throughput benchmarks and scaling data
- [[best-fit-packing]] — BFD algorithm for data organization
