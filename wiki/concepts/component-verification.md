---
title: Component Verification Status
created: 2026-11-20
updated: 2026-11-20
type: reference
tags: [verification, architecture, cpu-native, optional, composable]
sources: [arxiv.org/abs/1910.07467, arxiv.org/abs/2104.09864, arxiv.org/abs/2002.05202, arxiv.org/abs/2306.15595, arxiv.org/abs/2404.10830, arxiv.org/abs/2504.20131, arxiv.org/abs/2505.10860, arxiv.org/abs/2304.10611, arxiv.org/abs/2409.19877, arxiv.org/abs/2502.02659, arxiv.org/abs/2510.15061, blog.eleuther.ai/yarn/, pytorch.org/blog/maximizing-training-throughput/, arxiv.org/abs/2408.09621]
confidence: high
state: current
---

# Component Verification Status

## Overview

This page tracks the verification status of every component in the CompositionModel architecture against its original paper/source. Each entry shows whether our implementation matches, has documented simplifications, or has gaps.

## Verified Components (Exact Match)

### 1. RMSNorm — arXiv:1910.07467 ✅
- **File:** `tinylab/model/mlp.py::RMSNorm`
- **Paper:** Zhang & Sennrich, NeurIPS 2019
- **Formula:** `x / RMS(x) * weight`, RMS(x) = sqrt(mean(x^2))
- **Our implementation:** Exact match using PyTorch `F.rms_norm`
- **Key property:** Invariant to input/weight rescaling (proven in paper)
- **Simplifications:** None
- **Optional:** Always enabled (no flag needed)

### 2. RoPE (Rotary Position Embedding) — arXiv:2104.09864 ✅
- **File:** `tinylab/model/rope.py::rope`
- **Paper:** Su et al., RoFormer (2021)
- **Formula:** Split d into d/2 pairs, rotate by `m * 10000^(-2i/d)`
- **Our implementation:** Exact match
- **Key property:** Inner product depends only on relative offset `n-m`
- **Optional:** Always enabled in SWA layers (no flag needed)

### 3. Boundary Operator — arXiv:2609.19107 ✅
- **File:** `tinylab/model/sandwich_model.py`
- **Paper:** Chen et al. (2026)
- **Formula:** `alpha_reinject * e_prelude + RMSNorm(h_core)`
- **Our implementation:** Exact match
- **Zero new parameters**

### 4. DeepLoop Scaling — arXiv:2607.13491 ✅
- **File:** `tinylab/model/sandwich_model.py`
- **Paper:** Zhang et al. (2026)
- **Formula:** `alpha = sqrt(2N)`, `beta = 1/sqrt(8N)`
- **Our implementation:** Exact match

### 5. Banded SWA — AMX Paper (Diamos 2026) ✅
- **File:** `tinylab/model/swa.py`
- **Paper:** Diamos blog (2026)
- **Method:** Single SDPA call with banded causal mask
- **Memory:** O(L·W)
- **GQA:** 2:1 kv:q heads
- **Doc isolation:** Via `doc_ids()`
- **Optional:** Controlled by layer type config

### 6. Linear Attention — FWP/Delta Rule Family ✅
- **File:** `tinylab/model/linear_attention.py`
- **Method:** Chunked prefix-scan, O(T) forward+backward
- **Per-head decay:** Sigmoid gate with document boundary reset
- **Position encoding:** Learned PE (not RoPE, which competes with decay)

### 7. NoPE (Attention without Positional Encoding) — SWAN EMNLP 2025 ✅
- **File:** `tinylab/model/nope_attention.py::NoPEAttention`
- **Paper:** SWAN (EMNLP 2025)
- **Formula:** Full causal attention, no positional encoding, no RoPE, no bias
- **Our implementation:** Exact match — pure causal attention matrix with document isolation via `doc_ids()`
- **Key property:** NoPE layers interleaved with SWA-RoPE layers create synergistic effect — NoPE layers develop more robust representations than RoPE-only layers
- **Doc isolation:** Via `doc_ids()` — same as SWA
- **Optional:** Controlled by `nope_layers` config (0 = all SWA-RoPE, >0 = interleaved NoPE/SWA-RoPE)

## Verified with Documented Simplifications

### 8. MoRRouter (Mixture-of-Recursions) — arXiv:2507.10524 ⚠️
- **File:** `tinylab/model/mor_router.py`
- **Paper:** Bae et al. (2025)
- **Core idea:** Token-level adaptive recursion via lightweight router ✅
- **Simplifications:**
  - No expert-choice routing
  - No KV cache sharing
  - Hard top-k instead of continuous relaxation
  - Single head instead of multi-head routing
- **Gap:** We have token-level routing, not block-level routing

### 9. Adaptive Softmax — AMX Paper ⚠️
- **File:** `tinylab/model/adaptive_softmax.py`
- **Paper:** Diamos blog (2026)
- **Method:** Factorized softmax head with cluster hierarchy
- **Simplification:** Equal-size clusters (paper uses frequency-based)
- **Sampled softmax:** Implemented in `forward_sampled` ✅
- **Double-backward bug:** Fixed (centroids detach, emb clone, forward clone) ✅

### 10. GLU Variants — arXiv:2002.05202 ⚠️
- **File:** `tinylab/model/core.py::Block` (SiLU gate), `tinylab/model/moe.py` (ReLU²)
- **Paper:** Shazeer (2020)
- **Our Block:** Uses SiLU-gated linear unit (SwiGLU variant) ✅
- **Our MoE:** Uses ReLU² (not SiLU) for CPU throughput
- **Trade-off:** SwiGLU/GEGLU better perplexity, ReLU² better CPU throughput
- **Paper results:** SwiGLU 1.944, GEGLU 1.942, ReLU² (baseline) 2.011

### 11. DeepSeekMoE Shared Experts + Normalized Sigmoid — arXiv:2505.10860 ⚠️
- **File:** `tinylab/model/moe.py::MoEMLP`
- **Paper:** Nguyen et al. (2025)
- **Shared experts:** Implemented (via `n_shared` env var/config) ✅
- **Normalized sigmoid gating:** NOT implemented (we use softmax)
- **Result:** Shared experts have 70-80% faster convergence

## Components with Gaps

### 12. RoPE YaRN Extensions — arXiv:2306.15595 ⚠️
- **File:** `tinylab/model/rope.py` + `tinylab/model/swa.py`
- **Implemented:**
  - `rope_with_ntk()`: simple base-frequency scaling ✅
  - `rope_with_ntk_by_parts()`: dimension-wise ramp blending ✅
  - **Temperature scaling:** `scale /= c.yarn_temp` in SWA forward ✅ (partial — manual scale override, not YaRN's formula)
- **Missing:**
  - **YaRN temperature formula:** `sqrt(1/t) = 0.1 * ln(s) + 1` (we accept manual `yarn_temp` but don't compute the formula)
  - **Dynamic scaling:** adaptive s based on current sequence length (not implemented)
  - **YaRN defaults:** alpha=0.1, beta=1.0 (paper uses alpha=1, beta=32 for Llama)
- **Optional:** Controlled by `extension_mode` config

### 13. Sampled Softmax Proposal Distribution — Diamos Blog 🔲
- **File:** `tinylab/model/adaptive_softmax.py`
- **Paper:** Uses `q ∝ count^0.75` for negative sampling
- **Our implementation:** Defaults to uniform when `neg_prob=None`
- **Gap:** Should compute proposal from training data frequencies
- **Impact:** 147 zero-count vocab rows dominated decoder (Diamos)
- **Optional:** Controlled by `neg_prob` parameter

### 14. Token-level Unlikelihood Loss — arXiv:2304.10611 ✅
- **File:** `tinylab/model/composition_model.py::unlikelihood_loss`
- **Cost:** Zero (same backward pass as baseline)
- **Effect:** 51% repetition reduction
- **Config:** `unlikelihood_alpha`, `unlikelihood_level`, `unlikelihood_window`
- **CLI:** `--unlikelihood-alpha`, `--unlikelihood-level`, `--unlikelihood-window`
- **Wiring:** Full pipeline — `config.py` → `model_kwargs.py` → `train/config.py` → `train/cli.py` → `train/models.py` → `train/loop.py`

### 15. LZ Penalty (Inference) — arXiv:2504.20131 ✅
- **File:** `tinylab/inference/common.py::lz_penalty_logits`
- **Cost:** 0.03-0.55% throughput overhead (GPU), TBD on CPU
- **Effect:** Zero degenerate repetition
- **CLI:** `--lz-penalty`, `--lz-alpha`, `--lz-window`, `--lz-buffer`
- **Composable with:** DRY-C, sample_top_p_with_penalties

### 16. Best-fit Packing — arXiv:2404.10830 🔲
- **File:** Not implemented (offline preprocessing only)
- **Cost:** Zero training overhead
- **Effect:** +4.7% reading comprehension, +16.8% context following
- **Optional:** Would be a preprocessing step
- **Priority:** MEDIUM (offline, no training impact)

### 17. Normalized Sigmoid Gating for MoE — arXiv:2505.10860 🔲
- **File:** `tinylab/model/moe.py`
- **Current:** Uses softmax gating
- **Paper:** Normalized sigmoid gating eliminates polynomial equation solving
- **Effect:** Faster convergence, better routing stability
- **Optional:** Would be controlled by `moe.gate` config flag

## Optional + Composable Design

All AMX features in our codebase are optional and composable:

| Feature | Config Flag | Default | Throughput Impact |
|---------|------------|---------|-------------------|
| `adaptive_softmax` | `model.adaptive_softmax` | false | -32% |
| `sample_softmax` | `model.sample_softmax` | false | -50% (with adaptive) |
| `route_stat` | `model.route_stat` | "prefix" | None (just routing input) |
| `imitation_lambda` | `model.imitation_lambda` | None | -75% (with MSE) |
| `imitation_use_hidden_mse` | `model.imitation_use_hidden_mse` | false | +100% (extra forward) |
| `extension_mode` | `model.extension_mode` | "auto" | None (RoPE scaling) |
| `yarn_factor` | `model.yarn_factor` | None | None (RoPE scaling) |
| `unlikelihood_alpha` | `model.unlikelihood_alpha` | 0.0 | None (zero overhead) |
| `unlikelihood_level` | `model.unlikelihood_level` | "token" | None |
| `unlikelihood_window` | `model.unlikelihood_window` | 128 | None |
| `lz_penalty` | Inference CLI | false | 0.03-0.55% overhead |
| `dry_c` | Inference CLI | false | Negligible overhead |
| `enable_gqa` | `model.enable_gqa` | True | -50% KV memory |
| `n_shared` | `model.n_shared` | 0 | +70-80% faster convergence |
| `logos.enabled` | Plan Phase 4 | false | TBD (1.99x at 64k) |
| `ffn_type` | Plan Phase 4 | "gemm" | TBD (LookupFFN) |
| `attention_type` | Plan Phase 4 | "standard" | TBD (NoMAD) |

### Composable Combinations

The best throughput/quality trade-off for CPU training:

1. **Maximum throughput (>20k tok/s):** Baseline + SWA + RoPE (no AMX features)
2. **Best quality/throughput (15k-20k tok/s):** Baseline + sampled softmax (SFT only) + unlikelihood (pretrain)
3. **Maximum quality (8k-15k tok/s):** Adaptive softmax + sampled softmax + unlikelihood + route_stat
4. **Research mode (4k-8k tok/s):** Full stack including imitation loss
5. **Future CPU-native (Phase 4):** LoGo + LookupFFN + NoMAD-Attention + Flash Attention CPU (up to 3.27x speedup)

## Related

- [[m2r-architecture]] — full architecture overview
- [[amx-throughput-analysis]] — throughput benchmarks
- [[frontier-repetition-suppression]] — frontier methods ranked
- [[cpu-native-optimizations]] — CPU-specific training/inference methods
- [[unlikelihood-loss]] — UL implementation plan
- [[best-fit-packing]] — BFD algorithm details
- [[sampled-softmax]] — sampled softmax details
- [[adaptive-softmax]] — adaptive softmax details
- [[block-routed-moe]] — MoE architecture
- [[banded-swa]] — sliding window attention
- [[composition-execution-paths]] — execution path trace
- [[composition-throughput-history]] — historical throughput benchmarks and scaling data
