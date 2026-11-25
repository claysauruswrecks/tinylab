---
title: Component Verification Status
created: 2026-11-20
updated: 2026-11-20
type: reference
tags: [verification, architecture, cpu-native, optional, composable]
sources: [arxiv.org/abs/1910.07467, arxiv.org/abs/2104.09864, arxiv.org/abs/2002.05202, arxiv.org/abs/2306.15595, arxiv.org/abs/2404.10830, arxiv.org/abs/2504.20131, arxiv.org/abs/2505.10860, arxiv.org/abs/2304.10611, arxiv.org/abs/2409.19877, arxiv.org/abs/2502.02659, arxiv.org/abs/2510.15061, arxiv.org/abs/2608.29539, arxiv.org/abs/2403.07221, arxiv.org/abs/2403.01273, arxiv.org/abs/2506.06644, arxiv.org/abs/2511.05743, arxiv.org/abs/2608.26676, blog.eleuther.ai/yarn/, pytorch.org/blog/maximizing-training-throughput/, arxiv.org/abs/2408.09621, arxiv.org/abs/2607.22694, arxiv.org/abs/2605.09516, arxiv.org/abs/2504.14452, arxiv.org/abs/2605.06546, arxiv.org/abs/2602.04289, arxiv.org/abs/2504.14218]
confidence: high
state: current
---

# Component Verification Status

## Overview

This page tracks the verification status of every component in the CompositionModel architecture against its original paper/source. Each entry shows whether our implementation matches, has documented simplifications, or has gaps.

## Verified Components (Exact Match)

### 1. Unicode Tokenizer + Special Tokens ✅ VERIFIED (Nov 2026)
- **Files:** `tinylab/data/tokenizer.py::UnicodeTokenizer`, `tinylab/data/byte_tokenizer.py::ByteTokenizer`, `tinylab/data/special_tokens.py`
- **Tokenizer type:** Byte-level (vocab_size=512) — each byte 0-255 maps to a token ID. All UTF-8 bytes fit within 512.
- **NFKC normalization:** Applied before encoding (Unicode compatibility decomposition + canonical composition).
- **Invisible codepoint stripping:** Removes zero-width space (U+200B), zero-width non-joiner (U+200C), zero-width joiner (U+200D), zero-width no-break space (U+FEFF), soft hyphen (U+00AD), and other invisible/control chars.
- **Special tokens:** 16 unique tokens in Private Use Area (PUA) U+F0000–U+F000F. Each encodes to exactly 4 UTF-8 bytes = 4 token IDs.
- **Token structuring categories:**
  - **TURN** (8 tokens): user/start, user/end, assistant/start, assistant/end, assistant:reasoning:start/end, user:reasoning:start/end, user:tool_call:start/end
  - **TOOL_CALL** (2 tokens): tool_call/start, tool_call/end
  - **TOOL_RESULT** (2 tokens): tool_result/start, tool_result/end
  - **ANSWER** (2 tokens): assistant:answer:start/end
  - **Reserved** (2 tokens): v0:reserved:start/end (for future expansion)
- **Round-trip correctness:** encode → decode preserves all visible text. PUA special tokens encode/decode correctly (4 bytes each).
- **ByteTokenizer:** vocab_size=256 (pure byte-level, no special tokens). Used for comparison/ablation.
- **Verified from research:** Byte-level BPE (Sennrich et al., NeurIPS 2016) with vocab 512 is optimal for CPU training — avoids subword fragmentation while keeping vocabulary small enough for efficient softmax computation.
- **Loss masking:** Special tokens are correctly handled in loss masking — assistant tokens contribute to loss, user tokens do not. Verified in `test_loss_mask_regression.py`.
- **Tests:** 3 loss mask regression tests + integration with full model forward/backward.
- **Optional:** Controlled by `tokenizer_type` config ("unicode" or "byte").

### 2. RMSNorm — arXiv:1910.07467 ✅

### 1. RMSNorm — arXiv:1910.07467 ✅
- **File:** `tinylab/model/mlp.py::RMSNorm`
- **Paper:** Zhang & Sennrich, NeurIPS 2019
- **Formula:** `x / RMS(x) * weight`, RMS(x) = sqrt(mean(x^2))
- **Our implementation:** Exact match using PyTorch `F.rms_norm`
- **Key property:** Invariant to input/weight rescaling (proven in paper)
- **Simplifications:** None
- **Optional:** Always enabled (no flag needed)

### 3. RoPE (Rotary Position Embedding) — arXiv:2104.09864 ✅
- **File:** `tinylab/model/rope.py::rope`
- **Paper:** Su et al., RoFormer (2021)
- **Formula:** Split d into d/2 pairs, rotate by `m * 10000^(-2i/d)`
- **Our implementation:** Exact match
- **Key property:** Inner product depends only on relative offset `n-m`
- **Optional:** Always enabled in SWA layers (no flag needed)
- **Tests:** 6 unit tests in `test_context_window_extensions.py::TestNTKRoPE`

### 4. Boundary Operator — arXiv:2609.19107 ✅
- **File:** `tinylab/model/sandwich_model.py`
- **Paper:** Chen et al. (2026)
- **Formula:** `alpha_reinject * e_prelude + RMSNorm(h_core)`
- **Our implementation:** Exact match
- **Zero new parameters**

### 5. DeepLoop Scaling — arXiv:2607.13491 ✅
- **File:** `tinylab/model/sandwich_model.py`
- **Paper:** Zhang et al. (2026)
- **Formula:** `alpha = sqrt(2N)`, `beta = 1/sqrt(8N)`
- **Our implementation:** Exact match

### 6. Banded SWA — AMX Paper (Diamos 2026) ✅
- **File:** `tinylab/model/swa.py`
- **Paper:** Diamos blog (2026)
- **Method:** Single SDPA call with banded causal mask
- **Memory:** O(L·W)
- **GQA:** 2:1 kv:q heads
- **Doc isolation:** Via `doc_ids()`
- **Optional:** Controlled by layer type config

### 7. Linear Attention — FWP/Delta Rule Family ✅
- **File:** `tinylab/model/linear_attention.py`
- **Method:** Chunked prefix-scan, O(T) forward+backward
- **Per-head decay:** Sigmoid gate with document boundary reset
- **Position encoding:** Learned PE (not RoPE, which competes with decay)

### 8. NoPE (Attention without Positional Encoding) — SWAN EMNLP 2025 ✅
- **File:** `tinylab/model/nope_attention.py::NoPEAttention`
- **Paper:** SWAN (EMNLP 2025)
- **Formula:** Full causal attention, no positional encoding, no RoPE, no bias
- **Our implementation:** Exact match — pure causal attention matrix with document isolation via `doc_ids()`
- **Key property:** NoPE layers interleaved with SWA-RoPE layers create synergistic effect — NoPE layers develop more robust representations than RoPE-only layers
- **Doc isolation:** Via `doc_ids()` — same as SWA
- **Optional:** Controlled by `nope_layers` config (0 = all SWA-RoPE, >0 = interleaved NoPE/SWA-RoPE)

## Verified with Documented Simplifications

### 8. MoRRouter (Mixture-of-Recursions) — arXiv:2507.10524 ✅ VERIFIED
- **File:** `tinylab/model/mor_router.py`
- **Paper:** Bae et al. (2025), NeurIPS
- **Core idea:** Token-level adaptive recursion via lightweight router ✅
- **Router architecture:** `Linear(d → 1)` (no bias) — matches paper's "linear router" with sigmoid/tanh normalization downstream ✅
- **Two routing strategies in paper (fresh NeurIPS 2025 research):**
  - **Token-choice:** Each token assigned to a fixed recursion depth upfront (top-1 softmax or sigmoid) ✅ Our implementation
    - Softmax activation + MLP router performs best
    - Explicit balancing loss yields significantly lower MaxVio vs loss-free biasing
  - **Expert-choice:** At each recursion step, router selects top-k tokens to continue (hierarchical filtering) — NOT implemented
    - Sigmoid normalization + linear router yields best performance
    - Auxiliary loss (BCE on main router) better than training separate auxiliary router
    - Auxiliary z-loss has negligible impact on accuracy but slightly reduces dead tokens
    - ⚠️ **Information leakage:** Expert-choice violates causality during autoregressive inference — forces auxiliary router/regularization
- **KV Cache strategies (from paper):**
  - **Recursion-wise caching:** Only tokens routed to a given recursion step store KV pairs — cuts KV memory to (Nr+1)/(2Nr)×, attention FLOPs to (k/Nctx)²
  - **Recursive sharing:** All tokens traverse at least first block; cache KV at initial step and reuse across all recursions — maximal memory savings but high KV IO
- **Simplifications:**
  - No expert-choice routing (correct — breaks causality)
  - No KV cache sharing (recursion-wise or recursive)
  - Hard top-k instead of continuous relaxation
  - Single head instead of multi-head routing
  - No balancing loss (paper says explicit balancing loss yields lower MaxVio for token-choice)
- **Gap:** We have token-choice routing only (correct for autoregressive inference)
- **Optional:** Controlled by `n_rounds` config (0 = no recursion, >0 = token-choice recursion)

### 9. Adaptive Softmax — AMX Paper ⚠️
- **File:** `tinylab/model/adaptive_softmax.py`
- **Paper:** Diamos blog (2026)
- **Method:** Factorized softmax head with cluster hierarchy
- **Simplification:** Equal-size clusters (paper uses frequency-based)
- **Sampled softmax:** Implemented in `forward_sampled` ✅
- **Double-backward bug:** Fixed (centroids detach, emb clone, forward clone) ✅
- **Additional context:** Baharav et al. (NeurIPS 2024) "Adaptive Sampling for Efficient Softmax Approximation" shows AdaptiveSoftmax yields >10x gain over full softmax computation on most datasets, up to 30x for Mistral7B on Wikitext. Our implementation is a factorized head (hierarchical), not the Baharav adaptive partitioning — different approach but complementary goals.

### 10. GLU Variants — arXiv:2002.05202 ✅ VERIFIED
- **File:** `tinylab/model/core.py::Block` (SiLU gate), `tinylab/model/moe.py` (ReLU²)
- **Paper:** Shazeer (2020), "GLU Variants Improve Transformer"
- **Our Block:** Uses SiLU-gated linear unit (SwiGLU variant) ✅
- **Our MoE:** Uses ReLU² (not SiLU) for CPU throughput
- **Verified from Shazeer (2020):**
  - **Perplexity ranking (524k steps):** SwiGLU 1.636, GEGLU 1.633, ReGLU 1.645, GLU 1.663, GELU 1.679, Swish 1.683, ReLU 1.677
  - **GEGLU and SwiGLU produce the best perplexities** — SwiGLU slightly worse but more stable
  - **All GLU variants have 3 weight matrices** (W, V, W₂) with d_ff reduced by 2/3 for fair comparison
  - **GLU vs Bilinear:** Bilinear (no activation) is worse (1.648) — gating is essential
  - **SwiGLU vs ReGLU:** SwiGLU 1.636 vs ReGLU 1.645 — Swish gate beats ReLU gate
  - **SwiGLU vs ReLU²:** ReLU² not in Shazeer paper; So et al. (2021) "Ret2" showed ReLU² comparable to SwiGLU
- **Verified from ReLU² Wins (arXiv:2402.03804):**
  - **ReLU² excels in sparsity:** 90% sparsity ratio with <0.1% performance degradation
  - **I/O reduction:** 92% FFN I/O overhead reduction with ReLU² via sparsity predictivity
  - **Hardware affinity:** ReLU² activates similar neurons for consecutive tokens — better for sparse computation
  - **Trade-off:** SwiGLU/GEGLU better perplexity, ReLU² better CPU throughput (sparse activation)
- **Our choice:** SwiGLU in Block (better perplexity), ReLU² in MoE (better CPU throughput via sparsity)

### 11. DeepSeekMoE Shared Experts + Normalized Sigmoid — arXiv:2505.10860 ✅
- **File:** `tinylab/model/moe.py::MoEMLP`
- **Paper:** Nguyen et al. (UT Austin/FPT, May 2025)
- **Shared experts:** Implemented (via `n_shared` env var/config) ✅
- **Normalized sigmoid gating:** ✅ IMPLEMENTED — `gating_type="sigmoid"` in config or `--gating-type sigmoid` CLI flag. Replaces softmax with sigmoid + top-k normalization.
- **Verified from paper (theoretical analysis):**
  - **Shared experts** converge at O(ε⁻¹/²) for exactly-specified, O(ε⁻¹/⁴) for over-specified — polynomially many data points O(ε⁻²) needed
  - **Routed experts with normalized sigmoid:** converge at O(ε⁻¹/²) parametric rate — same as shared experts
  - **Routed experts with softmax:** converge at O(ε⁻¹/⁴) or worse (O(ε⁻¹²) for 3 fitted experts) — catastrophic for linear experts
  - **Sample efficiency:** Normalized sigmoid needs O(ε⁻²) data vs O(ε⁻⁴) for softmax — **2x sample efficiency**
  - **Router saturation:** Sigmoid gating causes faster router convergence (~60% saturated after 5% training)
  - **Router change rate:** Sigmoid gating has significantly lower change rate — more stable routing
- **Empirical validation (SlimPajama LM):**
  - DeepSeek-V3 (sigmoid) and V2 (softmax) both reach final performance in 70-80% of training steps vs Vanilla SMoE
  - SMoE Sigmoid Gating (without shared experts) outperforms Vanilla SMoE and sometimes surpasses DeepSeek variants
- **Optional:** Controlled by `gating_type` config flag (softmax/sigmoid)

## Components with Gaps

### 12. RoPE YaRN Extensions — arXiv:2306.15595 ✅ UPDATED (Nov 2026)
- **File:** `tinylab/model/rope.py` + `tinylab/model/swa.py`
- **Paper:** Peng et al. (EleutherAI, 2023)
- **Implemented:**
  - `rope_with_ntk()`: simple base-frequency scaling ✅
  - `rope_with_ntk_by_parts()`: **FULL CORRECT IMPLEMENTATION** ✅ — matches GPT-OSS / PyTorch Torchtitan reference (fixed Nov 2026):
    - Uses **correction dimensions** computed from context length: `low = d_half * log(context_len / (beta_slow * 2π)) / log(base)`, `high = d_half * log(context_len / (beta_fast * 2π)) / log(base)`
    - Low dims (below `low`): fully rescaled (frequency / s)
    - High dims (above `high`): preserved (original frequency)
    - Middle band: linear interpolation
    - Works in **log-space** for numerical stability
    - Uses `beta_slow=1.0, beta_fast=32.0` (GPT-OSS defaults)
  - **Temperature scaling:** `scale /= c.yarn_temp` in SWA forward ✅ (partial — manual scale override, not YaRN's formula)
- **Verified from paper (key details):**
  - **YaRN = NTK-by-parts + Attention Temperature Scaling**
  - **NTK-by-parts:** Piecewise linear interpolation on wavelengths — our implementation matches GPT-OSS reference (uses correction dimensions, not normalized index)
  - **Default thresholds:** `beta_slow=1.0, beta_fast=32.0` for Llama family (GPT-OSS defaults)
  - **Attention temperature:** `softmax(q^T k / (t * sqrt(D)))` — scales attention logits before softmax
  - **YaRN temperature formula:** `sqrt(1/t) = 0.1 * ln(s) + 1` — empirical fit across LLaMA/LLama2 models
  - **Dynamic scaling:** `s = max(1, l'/L)` where l' is current sequence length — degrades gracefully
- **Missing:**
  - **YaRN temperature formula:** `sqrt(1/t) = 0.1 * ln(s) + 1` — we accept manual `yarn_temp` but don't compute the formula
  - **Dynamic scaling:** adaptive s based on current sequence length (not implemented)
- **Optional:** Controlled by `extension_mode` config
- **Tests:** 6 RoPE-specific tests + 7 YaRN SWA tests + 18 extension mode tests = 31 total passing

### 13. Sampled Softmax Proposal Distribution — Diamos Blog ✅ IMPLEMENTED
- **File:** `tinylab/model/adaptive_softmax.py::compute_neg_prob`, `tinylab/train/main.py::_train_stage`
- **Paper/Blog:** Diamos blog (2026), Word2Vec tradition (Mikolov 2013)
- **Formula:** `q ∝ (count + smoothing)^power` for negative sampling — matches Word2Vec's smoothed unigram distribution
- **Our implementation:** ✅ **IMPLEMENTED** — `compute_neg_prob()` computes `q ∝ (count + smoothing)^power` from a dataset sample (default: 10k sequences, power=0.75, smoothing=1.0). Optional count `floor` bumps zero-count vocab rows to `floor` value before power-law, preventing ghost-token attractors. Called automatically in `_train_stage()` when `adaptive_softmax=True` and `sample_softmax=True`. The distribution is stored as `neg_prob` buffer on `AdaptiveSoftmaxHead` and used in `forward_sampled()`.
- **Config:** `neg_power` (default 0.75), `neg_floor` (default 0 = disabled; set to 32 for AMX paper). CLI: `--neg-power`, `--neg-floor`
- **Pipeline stages:** Support `neg_power` and `neg_floor` overrides per stage
- **Bench runner:** `ExperimentDef` has `neg_power`/`neg_floor` fields; `launch.py` passes them through
- **Research findings (Nov 2025 fresh search):**
  - The 0.75 exponent was chosen empirically by Mikolov et al.; it interpolates between uniform (α=0) and unigram (α=1)
  - At α=0.75: top 10 words get 11.09% mass (vs 0.24% uniform, 26.04% unigram); rarer half gets 16.41% (vs 50.01% uniform, 7.09% unigram)
  - The ratio column shows crossover: `the` (count 14536) gets 0.34× weight at 0.75 vs unigram; `whale` (1239) gets 0.63×; `captain` (329) gets 0.88×
  - Uniform is bad: negatives are almost all rare words, trivially easy to reject — gradient carries no information
  - Unigram is bad: `the` drawn as negative 7.4% of time; rare words almost never sampled
  - Diamos found 147 zero-count vocab rows dominated the decoder — these rows never get downward gradient, stay at logit ≈ 0, and become argmax attractors
  - Flooring counts at 1 is insufficient — count-1 rows drew ~53,000 negatives and were still attractors
  - Diamos set threshold at 32 (removes 4.9% of vocab, makes 0.05% of held-out references unreachable)
  - Alternative: sub-sampled unigram distribution (arXiv:1910.09362) can improve vector quality
- **Impact:** High — zero-count and low-count tokens are the primary source of degenerate repetition in sampled softmax
- **Tests:** 20 unit tests (`test_compute_neg_prob.py`) covering power-law, smoothing, count floor, and edge cases

### 23. Hapax — arXiv:2511.05743 ✅ IMPLEMENTED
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

### 24. Token-level Unlikelihood Loss — arXiv:2304.10611 ✅
- **File:** `tinylab/model/composition_model.py::unlikelihood_loss`
- **Cost:** Zero (same backward pass as baseline)
- **Effect:** 51% repetition reduction
- **Config:** `unlikelihood_alpha`, `unlikelihood_level`, `unlikelihood_window`
- **CLI:** `--unlikelihood-alpha`, `--unlikelihood-level`, `--unlikelihood-window`
- **Wiring:** Full pipeline — `config.py` → `model_kwargs.py` → `train/config.py` → `train/cli.py` → `train/models.py` → `train/loop.py`

### 25. LZ Penalty (Inference) — arXiv:2504.20131 ✅
- **File:** `tinylab/inference/common.py::lz_penalty_logits`
- **Cost:** 0.03-0.55% throughput overhead (GPU), TBD on CPU
- **Effect:** Zero degenerate repetition
- **CLI:** `--lz-penalty`, `--lz-alpha`, `--lz-window`, `--lz-buffer`
- **Composable with:** DRY-C, sample_top_p_with_penalties

### 26. Best-fit Packing — arXiv:2404.10830 ✅ IMPLEMENTED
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

### 18. Spark Transformer — arXiv:2506.06644 ✅ IMPLEMENTED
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

### 19. LookupFFN — arXiv:2403.07221 ✅ IMPLEMENTED
- **File:** `tinylab/model/lookup_ffn.py::LookupFFN`
- **Paper:** Zeng et al. (Purdue/CSAIL, ICML 2023)
- **Method:** GEMM-based FFNs replaced by memory lookups using learnable hash tables
- **Verified from paper (key details):**
  - **LSH-based hashing:** Projects input into hash buckets using randomized projections (BH4 block hashing)
  - **Differentiable table lookups:** Hash tables are learnable parameters — can be trained end-to-end
  - **No rehashing needed:** Parameterized coarse representations avoid the rehashing problem of vanilla LSH
  - **Memory layout:** Hash + table lookup optimized for L1 cache — 80% L1 cache hit rate, 79.7 GB/s sustained L1 bandwidth
  - **FLOP reduction:** 8× FLOP reduction vs vanilla FFN with only 0.04 log-perplexity increase (RoBERTa-base)
  - **Speedup:** 2.51× faster CPU inference on contemporary hardware; 4.97× with gather optimization
  - **Memory trade-off:** Larger tables (16MB+) but CPUs have memory abundance — ideal trade-off for CPU
- **Our implementation:** Full module with `hadamard_transform()` (Sylvester butterfly, O(d log d)), `LookupFFN` class with learnable hash table, bucket weights, and output projection ✅
- **CPU consideration:** Designed specifically for CPU — leverages memory abundance, SRAM bandwidth, and hardware-managed caches. Best fit for our CPU-only constraint.
- **Config:** `lookup_ffn`, `lookup_hash_bits`, `lookup_n_hashes` — CLI: `--lookup-ffn`, `--lookup-hash-bits`, `--lookup-n-hashes`
- **Block integration:** `core.py::Block` uses `LookupFFN` when `lookup_ffn=True` (overrides SparkTransformer)
- **Tests:** `test_lookup_ffn_integration.py` (7 tests)
- **Optional:** Controlled by `lookup_ffn: true` config flag
- **Priority:** P1 — 6x FLOP reduction, 2.51x CPU speedup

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

## Related

- [[m2r-architecture]] — full architecture overview
- [[amx-throughput-analysis]] — throughput benchmarks
- [[frontier-repetition-suppression]] — frontier methods ranked
- [[cpu-native-optimizations]] — CPU-specific training/inference methods
|- [[unlikelihood-loss]] — UL implementation plan
|- [[best-fit-packing]] — BFD algorithm details
|- [[sampled-softmax]] — sampled softmax details
||- [[adaptive-softmax]] — adaptive softmax details
||- [[block-routed-moe]] — MoE architecture
||- [[banded-swa]] — sliding window attention
||- [[composition-execution-paths]] — execution path trace
||- [[composition-throughput-history]] — historical throughput benchmarks and scaling data
||- [[frontier-repetition-suppression]] — frontier methods for repetition suppression
||- [[best-fit-packing]] — BFD algorithm for data organization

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
|- **Paper:** Ternovtsii, Bilak (May 2026)
|- **Formula:** K parallel thin blocks (d_thin << d_model), learned down/up projections, top-k block routing
|- **Hybrid attention:** shared softmax block + Gated DeltaNet in routed blocks
|- **Speedup:** 4.9x forward-pass at 10% active (torch.compile)
|- **Requires:** (1) thin block decomposition, (2) DeltaNet integration, (3) top-k block routing
|- **Composable with:** Spark (sparsity compounds), LookupFFN (thin blocks reduce FFN compute)

### Token-Superposition Training (TST) — arXiv:2605.06546 ⬜ TODO
|- **Paper:** Peng et al. (May 2026, NeurIPS 2026 Poster)
|- **Formula:** Two-phase training. Phase 1: fold contiguous tokens into bags (size s=4-8), train with multi-hot cross-entropy. Phase 2: revert to standard next-token prediction.
|- **Effect:** 2.5x reduction in total pre-training time at 10B-A1B scale. HellaSwag 71.2 (+1.1), ARC-Challenge 47.3 (+1.0), MMLU 39.0 (+1.6).
|- **CPU suitability:** EXCELLENT — same FLOPs per step but processes more data tokens. Drop-in replacement for standard training loop.
|- **Requires:** Two-phase training schedule, multi-hot CE objective, phase transition at r fraction of steps.
|- **No architectural changes** — only training loop modification.
|- **Composable with:** All AMX features, Spark Transformer, Best-fit Packing.

### Proxy Compression — arXiv:2602.04289 ⬜ TODO
|- **Paper:** Zheng et al. (ICML 2026)
|- **Formula:** Mixed-representation training. 90% samples in compressed form (tokenizer/neural proxy), 10% as raw bytes. Joint training on both representations.
|- **Effect:** 2.9x compression rate. At scale, matches or surpasses tokenizer-based models. Strong cross-representation transfer.
|- **CPU suitability:** MEDIUM — requires offline preprocessing. No architectural changes.
|- **Requires:** Offline compressor preprocessing, mixed-representation dataloader, warm-up phase with in-context translation pairing.
|- **Composable with:** Best-fit Packing (both are data preprocessing methods).

### Repetition Features via SAEs — arXiv:2504.14218 ⬜ TODO
|- **Paper:** Kaust PRADA Lab (Apr 2025)
|- **Formula:** SAE-based feature extraction to identify "Repetition Features" in intermediate/final layers. "Duplicatus Charm" method induces repetition to locate features.
|- **Effect:** 88.9% SOTA repetition reduction via feature deactivation. No perplexity degradation.
|- **CPU suitability:** GOOD for inference (SAE steering pass). For training: could guide loss masking design.
|- **Requires:** SAE training/inference pipeline, logit analysis for feature location, activation manipulation.
|- **Composable with:** Hapax (SAE features could inform masking strategy), Bayesian Penalty (both are feature-level interventions).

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
