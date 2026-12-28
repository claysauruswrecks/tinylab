---
title: M2R Component-to-Suite Mapping
created: 2026-09-28
type: reference
tags: [component-mapping, suite, m2r]
sources: [raw/articles/grid.py]
confidence: high
state: draft
updated: 2026-12-04
---

# M2R Component-to-Suite Mapping

**Repository:** `/home/hermes/workspace/private/tinylab/tinylab`
**Date:** 2026-09-28
**Models scanned:** 28 Python files in `tinylab/model/` (+ `tinylab/model/v1/`)
**Suites analyzed:** 15 suites in `tinylab/bench/grid.py`

## Summary Statistics

| Metric | Count |
|--------|-------|
| Components (classes/modules) | 40 |
| Directly benchmarked | 31 |
| Indirectly benchmarked (used but no dedicated test) | 6 |
| Not benchmarked (no classes / utility-only) | 3 |
| Suites covering any component | 7 of 15 (1, 4, 7, 9, 10, 11, 14, 15) |

## Component Coverage Table

> **Coverage key:** `direct` = explicitly instantiated and measured in a suite; `indirect` = used internally by a benchmarked model; `none` = no test instantiation.

### Core Models & Architectures

| Component | File | Suites | Coverage |
|-----------|------|--------|----------|
| **Model** (v0) | `tinylab/model/core.py` | 1, 4 | direct |
| **V2Model** | `tinylab/model/core.py` | 11 | direct |
| **HybridModel** | `tinylab/model/core.py` | 11 | direct |
| **V1Model** | `tinylab/model/v1/core.py` | 1, 4 | direct |
| **Block** (v0 attention block) | `tinylab/model/core.py` | 1, 4 | direct |
| **LinearAttentionBlock** (v0) | `tinylab/model/core.py` | 1, 4, 14 | direct |

### v1 Subsystem

| Component | File | Suites | Coverage |
|-----------|------|--------|----------|
| **V1Config** | `tinylab/model/v1/config.py` | 1, 4, 11 | direct |
| **V1Block** | `tinylab/model/v1/block.py` | 1, 4 | direct |
| **BandedSlidingWindowAttention** | `tinylab/model/v1/banded_swa.py` | 1, 4 | direct |
| **VectorizedLinearAttention** | `tinylab/model/v1/vectorized_lin.py` | 1, 4 | direct |
| **BottleneckFFN** | `tinylab/model/v1/bottleneck_ffn.py` | 1, 4 | direct |
| **CastedLinear** | `tinylab/model/v1/bottleneck_ffn.py` | 1, 4 | direct |
| **QKNorm** | `tinylab/model/v1/qk_norm.py` | 1, 4 | direct |
| `spectral_normed_linear` | `tinylab/model/v1/spectral_norm.py` | 1, 4 | indirect |

### Variant Models (Suite 4: Architecture Comparison)

| Component | File | Suites | Coverage |
|-----------|------|--------|----------|
| **SandwichModel** | `tinylab/model/sandwich_model.py` | 4 | direct |
| **CompositionModel** | `tinylab/model/composition_model.py` | 4 | direct |
| **RLTModel** | `tinylab/model/rlt_model.py` | 4 | direct |
| **CoconutModel** | `tinylab/model/coconut_model.py` | 4 | direct |
| **LotusModel** | `tinylab/model/lotus_model.py` | 4 | direct |
| **CodiModel** | `tinylab/model/codi_model.py` | 4 | direct |
| **SimCoTModel** | `tinylab/model/simcot_model.py` | 4 | direct |
| **FPRMModel** | `tinylab/model/fprm_model.py` | 4 | direct |

### Attention Components

| Component | File | Suites | Coverage |
|-----------|------|--------|----------|
| **SlidingWindowAttention** (v0) | `tinylab/model/swa.py` | 1, 14 | direct |
| **LinearAttention** (v0) | `tinylab/model/lin_attn.py` | 14 | direct |
| **PoolAttention** | `tinylab/model/lotus_model.py` | 4 | indirect |

### FFN / MLP / Norm

| Component | File | Suites | Coverage |
|-----------|------|--------|----------|
| **RMSNorm** | `tinylab/model/mlp.py` | 1, 14 | direct |
| `ScalarRMSNorm` | `tinylab/model/mlp.py` | 1, 4 | indirect |

### Gating / Routing

| Component | File | Suites | Coverage |
|-----------|------|--------|----------|
| **MoRRouter** | `tinylab/model/mor_router.py` | 4, 9, 10 | direct |
| **MoEMLP** | `tinylab/model/moe.py` | 1, 4, 9 | direct |
| `_Gather` | `tinylab/model/moe.py` | 9 | direct |

### Recurrent / Loop

| Component | File | Suites | Coverage |
|-----------|------|--------|----------|
| **LoopBlock** | `tinylab/model/loop_block.py` | 4, 10 | direct |
| `_CoreBlockWrapper` | `tinylab/model/sandwich_model.py` | 4 | direct |

### Loss / Output

| Component | File | Suites | Coverage |
|-----------|------|--------|----------|
| **AdaptiveSoftmaxModel** | `tinylab/model/adaptive_softmax.py` | 7 | direct |
| `AdaptiveSoftmaxHead` | `tinylab/model/adaptive_softmax.py` | 7 | indirect |

### Cache / State

| Component | File | Suites | Coverage |
|-----------|------|--------|----------|
| **SlidingWindowCache** | `tinylab/model/sliding_window_cache.py` | 4, 15 | direct |
| **FixedPointState** | `tinylab/model/fprm_model.py` | 4 | indirect |

### Utility Modules (No Classes)

| Component | File | Suites | Coverage |
|-----------|------|--------|----------|
| `DepthSampler` | `tinylab/model/depth_sampler.py` | — | none |
| `RoPE functions` | `tinylab/model/rope.py` | 1, 4 | indirect |
| `iterative_supervision` | `tinylab/model/iterative_supervision.py` | — | none |
| `linear_attention` | `tinylab/model/linear_attention.py` | — | none |

## Gap List: Components Missing Direct Benchmarks

| Component | File | Why Indirect |
|-----------|------|-------------|
| `PoolAttention` | `model/lotus_model.py` | Only tested via `LotusModel` in Suite 4; no standalone forward/loss bench |
| `ScalarRMSNorm` | `model/mlp.py` | Fallback norm class; only used internally by `RMSNorm`; no standalone bench |
| `AdaptiveSoftmaxHead` | `model/adaptive_softmax.py` | Inner class of `AdaptiveSoftmaxModel`; Suite 7 benches the wrapper, not the head alone |
| `spectral_normed_linear` | `model/v1/spectral_norm.py` | v1 spectral norm utility; only exercised via `V1Model` in Suites 1/4 |
| `FixedPointState` | `model/fprm_model.py` | Inner state class of `FPRMModel`; Suite 4 benches the model, not the state |
| `DepthSampler` | `model/depth_sampler.py` | Utility module with no exported classes; no test harness |
| `iterative_supervision` | `model/iterative_supervision.py` | Utility module with no classes; no test harness |
| `linear_attention` | `model/linear_attention.py` | Utility module with no classes; no test harness |

## 4-Axis Metrics Coverage

| Axis | Suites | Components Measured | Gaps |
|------|--------|-------------------|------|
| **tok/s** (throughput) | 1, 6, 13, 14 | v0/v1 models (Suite 1), component forward ms (Suite 14), speed benchmarks (Suite 13) | No tok/s for `PoolAttention`, `FixedPointState`, `MoRRouter` |
| **loss/step** (training quality) | 1, 4, 7 | Model loss at each grid point (Suite 1), model avg loss (Suite 4), adaptive softmax loss (Suite 7) | No loss bench for `LoopBlock`, `QKNorm`, `spectral_normed_linear`, `VectorizedLinearAttention` |
| **L3 cache** (CPU cache performance) | 13 | Speed benchmark measures CPU cache effects | No cache-aware bench for v1 components (`BandedSlidingWindowAttention`, `BottleneckFFN`, etc.) |
| **tps/lps** (tokens/sec + loss/sec) | 1, 6 | Grid benchmark tps (Suite 1), optimization features (Suite 6) | No tps/lps for any variant model (Sandwich, Composition, RLT, etc.) or v1 sub-components |

### Metrics by Suite Detail

| Suite | tok/s | loss/step | L3 cache | tps/lps | Primary Focus |
|-------|-------|-----------|----------|---------|---------------|
| **Suite 1** (Grid) | ✅ | ✅ | ❌ | ✅ | v0 vs v1 throughput + loss at multiple seq_len/batch_size |
| **Suite 4** (Arch) | ❌ | ✅ | ❌ | ❌ | 10 model variants loss comparison (minibatch train) |
| **Suite 6** (Optimization) | ✅ | ❌ | ❌ | ✅ | Feature-by-feature optimization validation |
| **Suite 7** (Loss) | ❌ | ✅ | ❌ | ❌ | Cross-entropy vs adaptive-softmax loss equivalence |
| **Suite 9** (MoE) | ❌ | ❌ | ❌ | ❌ | MoE expert routing correctness only |
| **Suite 10** (LoopBlock) | ❌ | ❌ | ❌ | ❌ | Depth recursion correctness only |
| **Suite 11** (V2+Hybrid) | ❌ | ❌ | ❌ | ❌ | Build correctness only |
| **Suite 13** (Speed) | ✅ | ❌ | ✅ | ✅ | Raw speed benchmark with CPU metrics |
| **Suite 14** (Components) | ✅ | ❌ | ❌ | ❌ | Component forward ms (SWA, LinAttn, GLU-MLP, RMSNorm) |
| **Suite 15** (Data) | ❌ | ❌ | ❌ | ❌ | Data pipeline correctness only |

## Key Findings

1. **Heavy Suite 4 dependency:** 8 of 15 suites rely on Suite 4's model builders for indirect coverage. Suites 9, 10, 11, 13, and 14 are mostly correctness-only — no throughput/loss metrics.

2. **v1 sub-components lack isolation:** `BandedSlidingWindowAttention`, `VectorizedLinearAttention`, `BottleneckFFN`, `QKNorm`, and `CastedLinear` are only tested end-to-end through `V1Model`. Their individual performance characteristics are not isolated.

3. **Variant models have loss-only coverage:** SandwichModel, CompositionModel, RLTModel, CoconutModel, LotusModel, CodiModel, SimCoTModel, and FPRMModel are all tested for correctness (loss) in Suite 4 but have no throughput, tps/lps, or L3 cache benchmarks.

4. **No component-level metrics for gating/routing:** `MoRRouter`, `MoEMLP`, and `_Gather` are correctness-benchmarked (Suite 9) but have no throughput or cache measurements.

5. **Four utility modules are completely untested:** `depth_sampler`, `iterative_supervision`, `linear_attention`, and `spectral_norm.py` have no classes and no test harness coverage.


## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
