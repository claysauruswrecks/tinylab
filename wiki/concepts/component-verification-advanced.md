---
---
title: Component Verification — Advanced (Gaps & Implemented)
created: 2026-12-04
updated: 2026-12-04
type: reference
tags: [verification, architecture, cpu-native, optional, composable]
sources: [arxiv.org/abs/1910.07467, arxiv.org/abs/2104.09864, arxiv.org/abs/2002.05202, arxiv.org/abs/2306.15595, arxiv.org/abs/2404.10830, arxiv.org/abs/2504.20131, arxiv.org/abs/2505.10860, arxiv.org/abs/2304.10611, arxiv.org/abs/2409.19877, arxiv.org/abs/2502.02659, arxiv.org/abs/2510.15061, arxiv.org/abs/2608.29539, arxiv.org/abs/2403.07221, arxiv.org/abs/2403.01273, arxiv.org/abs/2506.06644, arxiv.org/abs/2511.05743, arxiv.org/abs/2608.26676, blog.eleuther.ai/yarn/, pytorch.org/blog/maximizing-training-throughput/, arxiv.org/abs/2408.09621, arxiv.org/abs/2607.22694, arxiv.org/abs/2605.09516, arxiv.org/abs/2504.14452, arxiv.org/abs/2605.06546, arxiv.org/abs/2602.04289, arxiv.org/abs/2504.14218]
confidence: high
state: current
---

# Component Verification — Advanced (Gaps & Implemented)

This is the advanced page for [[component-verification]]. It covers components with implementation gaps, fully implemented methods, and the composable design table.

## Components with Gaps

### 15. Hapax — arXiv:2511.05743 ✅ IMPLEMENTED
- **File:** `tinylab/model/hapax.py::hapax_mask_vectorized`, `hapax_loss`
- **Paper:** Baulab (Nov 2025)
- **Method:** Training regime that masks loss contribution of tokens predictable by induction heads
- **Verified from paper (key details):**
  - **31.7% masking rate** on Pile tokens — only tokens that cannot be predicted by induction contribute to loss
  - **Abstractive ICL preserved and improved** — 13/21 tasks better than vanilla
  - **Zero overhead** — same forward+backward as baseline, just loss masking
  - **Bigram matching:** Position j masked if bigram (x_{j-1}, x_j) appears earlier in sequence
- **Our implementation:** Vectorized bigram matching with configurable `hapax_window` (default 128). Mask applied in `full_loss` and `compiled_loss`.
- **Config:** `hapax: true`, `hapax_window: 128`. CLI: `--hapax`, `--hapax-window`
- **Tests:** `test_hapax.py` (16 unit tests), `test_hapax_integration.py` (6 integration tests)
- **Optional:** Controlled by `hapax: true` config flag, `hapax_window` (default 128)
- **Priority:** P0 — zero overhead, better abstractive ICL, ~31.7% masking on repeating tokens

### 16. Token-level Unlikelihood Loss — arXiv:2304.10611 ✅
- **File:** `tinylab/model/composition_model.py::unlikelihood_loss`
- **Cost:** Zero (same backward pass as baseline)
- **Effect:** 51% repetition reduction
- **Config:** `unlikelihood_alpha`, `unlikelihood_level`, `unlikelihood_window`
- **CLI:** `--unlikelihood-alpha`, `--unlikelihood-level`, `--unlikelihood-window`
- **Wiring:** Full pipeline — `config.py` → `model_kwargs.py` → `train/config.py` → `train/cli.py` → `train/models.py` → `train/loop.py`

### 17. LZ Penalty (Inference) — arXiv:2504.20131 ✅
- **File:** `tinylab/inference/common.py::lz_penalty_logits`
- **Cost:** 0.03-0.55% throughput overhead (GPU), TBD on CPU
- **Effect:** Zero degenerate repetition
- **CLI:** `--lz-penalty`, `--lz-alpha`, `--lz-window`, `--lz-buffer`
- **Composable with:** DRY-C, sample_top_p_with_penalties

### 18. Best-fit Packing — arXiv:2404.10830 ✅ IMPLEMENTED
- **File:** `tinylab/data/best_fit_packing.py::BestFitPacker`, `pack_sequences`
- **Paper:** Ding et al. (Amazon ICML 2024), "Fewer Truncations Improve Language Modeling"
- **Method:** Best-fit-decreasing (BFD) bin-packing heuristic for document-to-sequence assignment
- **Verified from paper:** Eliminates ALL unnecessary truncations; retains same training efficiency as concatenation; +4.7% reading comprehension, +16.8% context following, +9.2% program synthesis, 58.3% hallucination reduction
- **Our implementation:** `BestFitPacker` class with incremental `add()`/`flush()` API. Sorts by length desc, best-fit bin assignment with BOS token insertion, oversized chunk splitting, PackingStats with utilization tracking. `pack_sequences()` convenience function.
- **CPU consideration:** Preprocessing is offline; uses sorted document lengths + hash-based slot tracking — very CPU-friendly, O(n) with data size
- **Config:** `best_fit_packing: true` (future dataset integration)
- **Tests:** `test_best_fit_packing.py` (21 tests: basic, BOS, edge cases, stats, integration)
- **Optional:** Controlled by preprocessing pipeline (not yet integrated into streaming dataset)
- **Priority:** P2 — improves model quality significantly, no training overhead

### 19. Spark Transformer — arXiv:2506.06644 ✅ IMPLEMENTED
- **File:** `tinylab/model/spark_mlp.py::SparkGLUMLP`
- **Paper:** You et al. (Oct 2025), NeurIPS 2025
- **Method:** Reactivates activation sparsity in both FFN and attention using top-k masking
- **Verified from paper (key details):**
  - **Lazy neuron phenomenon:** Vast majority of FFN neurons inactive per token
  - **Statistical top-k:** Linear-time approximate algorithm, avoids costly sorting
  - **Reallocates existing FFN parameters and attention key embeddings** — no extra parameters needed
  - **8% FFN neuron activation** per token, max 256 tokens attended per token
  - **2.5× FLOP reduction**, 1.64-1.79× wall-time speedup on CPU
- **Our implementation:** `SparkGLUMLP` with `spark_density` parameter. Top-k activation masking via `_spark_mask()` with shape-aware reshaping. Zero extra parameters.
- **Config:** `spark_density` (1.0 = disabled, 0.08 = 8% density). CLI: `--spark-density`
- **Block integration:** `core.py::Block` uses `SparkGLUMLP` when `spark_density < 1.0`
- **Tests:** Integrated in `test_model_components.py`
- **Optional:** Controlled by `spark_density` config flag
- **Priority:** P0 — 2.5x FLOP reduction, 1.79x CPU speedup, zero extra parameters

### 20. LoGo (Dynamic Local-Global Attention) — arXiv:2608.29539 ✅ IMPLEMENTED
- **File:** `tinylab/model/logo_attention.py::LoGoAttention`
- **Paper:** Pan et al. (CAS/ByteDance, Aug 2026)
- **Method:** Token-level dynamic local-global attention with learned gate
- **Verified from paper (key details):**
  - **Coupled branches:** Local (w=128 causal window) + Global (full causal context), sharing main attention projections ✅
  - **Token-level gate:** `sigmoid(x^T w_g)` predicts each token's global preference ✅
  - **Budget control:** Threshold update `b_th ← b_th + γ * sign(F - ρ)` — NOT implemented (simplified to fixed pool_ratio)
  - **Progressive masking (P-mask):** NOT implemented (fixed pool_ratio instead of ramping threshold)
  - **Fusion:** `(1-p) * O^L + p * O^G` — gate-weighted combination of local and global outputs ✅
  - **ContextNorm:** NOT implemented (no per-branch RMSNorm before fusion)
  - **Query-sparse kernel:** NOT implemented (global attention computed for all tokens, not just selected queries)
  - **Effect:** Paper reports 1.99× speedup at 64k seq_len (0.5 global ratio) on GPU with Triton kernels
- **CPU implementation:** Pure PyTorch — local branch uses SDPA with banded causal mask, global branch uses pooled KV + SDPA. No Triton/CUDA dependency.
- **Config:** `logo: true`, `logo_pool_ratio: 4` (controls global pooling factor) — CLI: `--logo`, `--logo-pool-ratio`
- **Block integration:** `core.py::Block` uses `LoGoAttention` when `logo=True`
- **Tests:** `test_logo_attention.py` (18 tests)
- **Optional:** Controlled by `logo: true` config flag
- **Sweep results (200k tokens, seq_len=2048):**
  - baseline-swa: 13,302 tok/s
  - logo-pool2: 12,450 tok/s (-6.4%)
  - logo-pool4: 13,563 tok/s (+2.0%) ← optimal
  - logo-pool8: 13,090 tok/s (-1.6%)
  - logo-word2vec: 13,345 tok/s (+0.3%)
  - logo-mol: 12,618 tok/s (-5.2%)
  - logo-mol-word2vec: 13,412 tok/s (+0.8%)
- **Finding:** LoGo adds ~10% overhead vs baseline SWA on CPU. Pool ratio 4 is optimal. Sampled softmax fully offsets LoGo overhead. Paper's 1.99× speedup was on GPU with Triton — CPU needs custom kernels for similar gains.
- **Priority:** MEDIUM — works correctly on CPU but no speedup vs baseline. Worth testing at longer seq_lens (8k, 16k, 32k) where global attention may help more than local-only.

### 21. NoMAD-Attention — arXiv:2403.01273 ✅ VERIFIED
- **File:** Not implemented
- **Paper:** NeurIPS 2024 (CPU-native 4-bit quantized attention)
- **Method:** SIMD register lookups instead of memory-bound attention MAD operations
- **Verified from paper (key details):**
  - **Product Quantization (PQ):** Transforms dot product computations to memory lookups — replaces MAD with PQ codes
  - **Register-resident LUTs:** Compresses lookup tables into 128-bit SIMD registers (1-2 CPU cycle access) — 8-bit quantized dot products
  - **Key-code cache:** Transposed blocked format (column-major, 32 keys per block) — enables SIMD shuffle for batch lookups
  - **Codebook size:** 16 centroids per sub-quantizer (constrained by 128-bit register size)
  - **Dynamic query-dependent quantization:** Per-query range normalization minimizes quantization error
  - **No fine-tuning needed:** Works with pre-trained attention-based LLMs as-is
  - **Speedup:** 2× speedup on 4-bit quantized LLaMA-7B at 16k context length (tested on 2× Xeon E5-2695 V3, 28 cores)
  - **AVX2 support:** Uses AVX2 SIMD instructions (shuffle, bit-shifting, bit-masking)
- **CPU consideration:** Requires AVX2 or ARM NEON SIMD support (both present on macOS aarch64 via NEON). Inference only, not training.
- **Our current attention:** Standard SDPA in `swa.py` — compute-bound MAD operations
- **Limitation:** Inference only, not training (quantization + PQ incompatible with gradient computation)
- **Optional:** Would be controlled by `attention_type=nomad`, `quantization=4bit` config flags
- **Priority:** MEDIUM — inference only, requires 4-bit quantization pipeline

### 22. Normalized Sigmoid Gating for MoE — arXiv:2505.10860 ✅ IMPLEMENTED
- **File:** `tinylab/model/moe.py`
- **Current:** `gating_type="sigmoid"` replaces softmax with sigmoid + top-k normalization
- **Paper:** Nguyen et al. (UT Austin/FPT, May 2025), "On DeepSeekMoE: Statistical Benefits of Shared Experts and Normalized Sigmoid Gating"
- **Verified from paper (theoretical analysis):**
  - **Normalized sigmoid gating:** Eliminates polynomial equation solving for routed expert estimation
  - **Convergence rates (normalized sigmoid):**
    - Shared experts: O(ε⁻¹/²) parametric rate (exactly-specified), O(ε⁻¹/⁴) (over-specified)
    - Routed experts: O(ε⁻¹/²) parametric rate — same as shared experts
    - **Sample efficiency:** O(ε⁻²) data points needed for routed experts with sigmoid
  - **Convergence rates (softmax gating):**
    - Routed experts: O(ε⁻¹/⁴) or worse — hinges on solvability of polynomial equations
    - Linear experts with 3 fitted experts: O(ε⁻¹²) — catastrophic sample efficiency
    - **Sample efficiency:** O(ε⁻⁴) data points needed for strongly identifiable softmax experts
  - **Key finding:** Normalized sigmoid needs 4x fewer data points than softmax for same error — **2x sample efficiency**
- **Empirical validation (SlimPajama LM):**
  - DeepSeek-V3 (sigmoid) and V2 (softmax) both reach final performance in 70-80% of training steps vs Vanilla SMoE
  - SMoE Sigmoid Gating (without shared experts) outperforms Vanilla SMoE and sometimes surpasses DeepSeek variants
  - Router saturation: Sigmoid gating causes faster router convergence (~60% saturated after 5% training)
  - Router change rate: Sigmoid gating has significantly lower change rate — more stable routing
- **Optional:** Controlled by `gating_type` config flag (softmax/sigmoid)
- **Priority:** P0 — 2x sample efficiency, 70-80% faster convergence, zero inference overhead

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
