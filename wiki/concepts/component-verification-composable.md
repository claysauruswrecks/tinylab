---
---
title: Component Verification — Composable Design & Implemented Methods
created: 2026-12-04
updated: 2026-12-04
type: reference
tags: [verification, architecture, cpu-native, optional, composable]
sources: [arxiv.org/abs/1910.07467, arxiv.org/abs/2104.09864, arxiv.org/abs/2002.05202, arxiv.org/abs/2306.15595, arxiv.org/abs/2404.10830, arxiv.org/abs/2504.20131, arxiv.org/abs/2505.10860, arxiv.org/abs/2304.10611, arxiv.org/abs/2409.19877, arxiv.org/abs/2502.02659, arxiv.org/abs/2510.15061, arxiv.org/abs/2608.29539, arxiv.org/abs/2403.07221, arxiv.org/abs/2403.01273, arxiv.org/abs/2506.06644, arxiv.org/abs/2511.05743, arxiv.org/abs/2608.26676, blog.eleuther.ai/yarn/, pytorch.org/blog/maximizing-training-throughput/, arxiv.org/abs/2408.09621, arxiv.org/abs/2607.22694, arxiv.org/abs/2605.09516, arxiv.org/abs/2504.14452, arxiv.org/abs/2605.06546, arxiv.org/abs/2602.04289, arxiv.org/abs/2504.14218]
confidence: high
state: current
---

# Component Verification — Composable Design & Implemented Methods

This is the third page for [[component-verification]] and [[component-verification-advanced]]. It covers the composable design table, priority ordering, and fully implemented methods.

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
| `gating_type` | `model.gating_type` | "softmax" | 2x sample efficiency (sigmoid) |
| `logos.enabled` | Plan Phase 4 | false | TBD (1.99x at 64k) |
| `ffn_type` | Plan Phase 4 | "gemm" | TBD (LookupFFN: 6x FLOP reduction) |
| `attention_type` | Plan Phase 4 | "standard" | TBD (NoMAD: 2x inference) |
| `global_ratio` | Plan Phase 4 | 0.5 | TBD (LoGo: sparse global) |
| `spark_density` | Plan Phase 4.4 | 1.0 (disabled) | ✅ Implemented (0.08 = 92% sparsity) |
| `hapax` | Plan Phase 4.5 | disabled | ✅ Implemented — zero overhead, ~31.7% masking on repeating tokens |
| `lookup_ffn` | Plan Phase 4.6 | disabled | ✅ Implemented — 6x FLOP reduction, 2.51x CPU speedup |
| `stochastic_act` | Phase 4.7 | disabled | ✅ Implemented — Bernoulli SiLU/ReLU mixture, 90% sparsity |
| `stochastic_sparsity` | Phase 4.7 | 0.9 | ✅ Implemented (paired with stochastic_act) |
| `venom_sparsity` | Phase 4.8 | 0.0 | ✅ Implemented — structured 2:4 activation sparsity |
| `wasi_rank` | Phase 4.9 | 0 | ✅ Implemented — SVD subspace iteration, 62x memory reduction |
| `fpto` | Plan Phase 3 | disabled | TBD (FTPO: 90% slop reduction) |

### Composable Combinations

The best throughput/quality trade-off for CPU training:

1. **Maximum throughput (>20k tok/s):** Baseline + SWA + RoPE (no AMX features)
2. **Best quality/throughput (15k-20k tok/s):** Baseline + sampled softmax (SFT only) + unlikelihood (pretrain) — **SWEPT: 15,987 tok/s with full AMX**
3. **Maximum quality (8k-15k tok/s):** Adaptive softmax + sampled softmax + unlikelihood + route_stat
4. **Research mode (4k-8k tok/s):** Full stack including imitation loss
5. **Future CPU-native (Phase 4):** LoGo + LookupFFN + NoMAD-Attention (up to 3.27x speedup at 64k)
6. **Best-fit Packing (Phase 2):** Offline document packing to reduce truncation and improve context following — ✅ IMPLEMENTED

### Priority Order for Phase 2-4 Implementation

Based on ROI (impact × feasibility × CPU suitability):

| Priority | Method | Expected Impact | CPU Suitability |
|----------|--------|----------------|-----------------|
| ✅ DONE | Normalized Sigmoid Gating | 2x sample efficiency, 70-80% faster convergence | GOOD |
| P0 | **Spark Transformer** | ✅ IMPLEMENTED — `spark_density` flag, 2.5x FLOP reduction, 1.79x CPU speedup | **DONE** |
| P0 | **Hapax** | ✅ IMPLEMENTED — `hapax: true` flag, zero overhead, ~31.7% masking on repeating tokens | **DONE** |
| P1 | **LookupFFN** | ✅ IMPLEMENTED — `lookup_ffn: true` flag, 6x FLOP reduction, 2.51x CPU speedup | **DONE** |
| P2 | LoGo | 1.99x speedup at 64k, best long-range recall | GOOD |
| P3 | FTPO (Antislop) | 90% slop reduction, maintains cross-domain | GOOD |
| P4 | NoMAD-Attention | 2x inference on 4-bit quantized | EXCELLENT (inference only) |
| P5 | Best-fit Packing | ✅ IMPLEMENTED — `BestFitPacker` class, BFD algorithm, 21 unit tests | **DONE** |

## Implemented Methods

### LookupFFN — arXiv:2403.07221 ✅ IMPLEMENTED
- **File:** `tinylab/model/lookup_ffn.py::LookupFFN`
- **Paper:** Zeng et al., ICML 2024
- **Formula:** Replace GEMM FFN with Hadamard projection → quantization → hash-table lookup → weighted sum
- **Our implementation:** Full module with `hadamard_transform()` (Sylvester butterfly, O(d log d)), `LookupFFN` class with learnable hash table, bucket weights, and output projection
- **Priority:** P1 — 6x FLOP reduction, 2.51x CPU speedup
- **Optional:** Controlled by `lookup_ffn: true` config flag + `lookup_hash_bits` + `lookup_n_hashes`
- **Composable:** Takes priority over SparkTransformer and plain GLU in Block
- **Config wiring:** `config.py` (lookup_ffn, lookup_hash_bits, lookup_n_hashes), `model_kwargs.py`, `cli.py` (--lookup-ffn, --lookup-hash-bits, --lookup-n-hashes), `train/config.py`, `train/models.py`
- **Block integration:** `core.py::Block` uses `LookupFFN` when `lookup_ffn=True`
- **Tests:** `test_lookup_ffn_integration.py` (7 tests: forward, backward, full_loss, param_count, block_creation, composition_model, no_spark_override)

### Bayesian Repetition Penalty — arXiv:2607.22694 ⬜ TODO
- **Paper:** Fan, Ma, Li (Jul 2026)
- **Formula:** `R = f(m,n,p) / f(np,n,p)` — self-normalising penalty ratio from adjacent-conditional probability theory
- **CPU suitability:** EXCELLENT — O(V) time, frozen bias, no gradient computation needed
- **Key innovation:** Can rescue models already trapped in collapsed attractors (2-gram rep 0.073 → ~0)
- **Requires:** (1) corpus prior estimation, (2) EMA bias accumulator in output layer, (3) adjacent-conditional probability computation
- **Optional:** Controlled by `bayesian_penalty.enabled`, `bayesian_penalty.window`, `bayesian_penalty.ema_alpha`

### Mixture of Layers (MoL) — arXiv:2605.09516 ✅ IMPLEMENTED
- **Source:** Ternovtsii, Bilak (May 2026)
- **Status:** ✅ Implemented in `tinylab/model/mixture_of_layers.py`
- **Components:** `SparseDispatch`, `ThinBlock`, `SplitStage`, `SplitStageHybrid`, `DeltaNetHead` (SDPA replacement)
- **Tests:** 25 unit tests pass (`test_mixture_of_layers.py`)
- **Config wiring:** `mol_enabled`, `mol_d_thin`, `mol_n_blocks`, `mol_k_active`, `mol_d_ff`, `mol_n_shared`, `mol_load_balancing_coef`, `mol_layers`
- **CLI flags:** `--mol-enabled`, `--mol-d-thin`, `--mol-n-blocks`, `--mol-k-active`, `--mol-d-ff`, `--mol-n-shared`, `--mol-load-balancing-coef`, `--mol-layers`
- **Benchmarks:** Added to `bench_layers.py` — see frontier-repetition-suppression.md
- **⚠️ NOT recommended for CPU training** — scatter/gather overhead makes it 2.45x slower than baseline
- **Paper:** Ternovtsii, Bilak (May 2026)
- **Formula:** K parallel thin blocks (d_thin << d_model), learned down/up projections, top-k block routing
- **Hybrid attention:** shared softmax block + Gated DeltaNet in routed blocks
- **Speedup:** 4.9x forward-pass at 10% active (torch.compile)
- **Requires:** (1) thin block decomposition, (2) DeltaNet integration, (3) top-k block routing
- **Composable with:** Spark (sparsity compounds), LookupFFN (thin blocks reduce FFN compute)

### Token-Superposition Training (TST) — arXiv:2605.06546 ⬜ TODO
- **Paper:** Peng et al. (May 2026, NeurIPS 2026 Poster)
- **Formula:** Two-phase training. Phase 1: fold contiguous tokens into bags (size s=4-8), train with multi-hot cross-entropy. Phase 2: revert to standard next-token prediction.
- **Effect:** 2.5x reduction in total pre-training time at 10B-A1B scale. HellaSwag 71.2 (+1.1), ARC-Challenge 47.3 (+1.0), MMLU 39.0 (+1.6).
- **CPU suitability:** EXCELLENT — same FLOPs per step but processes more data tokens. Drop-in replacement for standard training loop.
- **Requires:** Two-phase training schedule, multi-hot CE objective, phase transition at r fraction of steps.
- **No architectural changes** — only training loop modification.
- **Composable with:** All AMX features, Spark Transformer, Best-fit Packing.

### Proxy Compression — arXiv:2602.04289 ⬜ TODO
- **Paper:** Zheng et al. (ICML 2026)
- **Formula:** Mixed-representation training. 90% samples in compressed form (tokenizer/neural proxy), 10% as raw bytes. Joint training on both representations.
- **Effect:** 2.9x compression rate. At scale, matches or surpasses tokenizer-based models. Strong cross-representation transfer.
- **CPU suitability:** MEDIUM — requires offline preprocessing. No architectural changes.
- **Requires:** Offline compressor preprocessing, mixed-representation dataloader, warm-up phase with in-context translation pairing.
- **Composable with:** Best-fit Packing (both are data preprocessing methods).

### Repetition Features via SAEs — arXiv:2504.14218 ⬜ TODO
- **Paper:** Kaust PRADA Lab (Apr 2025)
- **Formula:** SAE-based feature extraction to identify "Repetition Features" in intermediate/final layers. "Duplicatus Charm" method induces repetition to locate features.
- **Effect:** 88.9% SOTA repetition reduction via feature deactivation. No perplexity degradation.
- **CPU suitability:** GOOD for inference (SAE steering pass). For training: could guide loss masking design.
- **Requires:** SAE training/inference pipeline, logit analysis for feature location, activation manipulation.
- **Composable with:** Hapax (SAE features could inform masking strategy), Bayesian Penalty (both are feature-level interventions).

### Stochastic Activations — arXiv:2509.22358 ✅ IMPLEMENTED
- **File:** `tinylab/model/stochastic_act.py::StochasticActivation`
- **Paper:** "Stochastic activations" — Bernoulli SiLU/ReLU mixture during pretrain, ReLU-only at inference (Sep 2025)
- **Effect:** 90% activation sparsity → 1.65x FFN speedup on CPU. Replaces `relu2`/`silu` with stochastic variant.
- **CPU suitability:** EXCELLENT — ReLU sparsity directly benefits CPU (memory bandwidth bound).
- **Composable with:** Spark Transformer (sparsity compounds), Hapax, LookupFFN.
- **Priority:** HIGH — zero architectural changes, matches our ReLU2 approach.
- **Config:** `stochastic_act: true`, `stochastic_sparsity: 0.9`. CLI: `--stochastic-act`, `--stochastic-sparsity`
- **Block integration:** `core.py::Block` applies `StochasticActivation` when `stochastic_act=True` (after MLP, before residual).
- **Tests:** Unit tests in `test_stochastic_act.py`.

### WASI (Weight-Activation Subspace Iteration) — ICLR 2026 (arXiv:2510.09160) ✅ IMPLEMENTED
- **File:** `tinylab/model/wasi_attention.py::WASIAttention`
- **Paper:** "Efficient Resource-Constrained Training of Transformers via Subspace Optimization" (ICLR 2026)
- **Effect:** 62x memory reduction, 2x FLOP reduction, 1.4x speedup on Raspberry Pi 5. SVD-based decomposition.
- **CPU suitability:** EXCELLENT — SVD-based decomposition is CPU-friendly. Designed for resource-constrained edge devices.
- **Composable with:** All methods (orthogonal to sparsity, routing, attention).
- **Priority:** HIGH — directly addresses CPU constraint.
- **Config:** `wasi_rank: 64` (>0 to enable). CLI: `--wasi-rank`
- **Block integration:** `core.py::Block` uses `WASIAttention` when `wasi_rank > 0` (replaces `SlidingWindowAttention` in SWA blocks).
- **Tests:** Unit tests in `test_wasi_attention.py`.

### 2:4 Activation Sparsity (Venom) — arXiv:2602.06183 (Jan 2026, Meta) ✅ IMPLEMENTED
- **File:** `tinylab/model/venom_sparsity.py::VenomSparsity`
- **Paper:** "To 2:4 Sparsity and Beyond: Neuron-level Activation Function to Accelerate LLM Pre-Training" (Jan 2026, Meta)
- **Effect:** 1.4–1.7x end-to-end training speedup. Venom sparse GEMMs up to 7x faster than dense.
- **CPU suitability:** MODERATE — structured sparsity benefits CPU (less memory bandwidth). Hardware acceleration on A100+ for full benefit.
- **Priority:** MEDIUM — requires custom kernels on CPU for full benefit.
- **Config:** `venom_sparsity: 0.5` (0-1 float). CLI: `--venom-sparsity`
- **Block integration:** `core.py::Block` applies `VenomSparsity` to MLP output when `venom_sparsity > 0`.
- **Tests:** Unit tests in `test_venom_sparsity.py`.
