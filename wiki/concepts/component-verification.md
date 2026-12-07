---
---
title: Component Verification Status
created: 2026-11-20
updated: 2026-12-04
type: reference
tags: [verification, architecture, cpu-native, optional, composable]
sources: [arxiv.org/abs/1910.07467, arxiv.org/abs/2104.09864, arxiv.org/abs/2002.05202, arxiv.org/abs/2306.15595, arxiv.org/abs/2404.10830, arxiv.org/abs/2504.20131, arxiv.org/abs/2505.10860, arxiv.org/abs/2304.10611, arxiv.org/abs/2409.19877, arxiv.org/abs/2502.02659, arxiv.org/abs/2510.15061, arxiv.org/abs/2608.29539, arxiv.org/abs/2403.07221, arxiv.org/abs/2403.01273, arxiv.org/abs/2506.06644, arxiv.org/abs/2511.05743, arxiv.org/abs/2608.26676, blog.eleuther.ai/yarn/, pytorch.org/blog/maximizing-training-throughput/, arxiv.org/abs/2408.09621, arxiv.org/abs/2607.22694, arxiv.org/abs/2605.09516, arxiv.org/abs/2504.14452, arxiv.org/abs/2605.06546, arxiv.org/abs/2602.04289, arxiv.org/abs/2504.14218]
confidence: high
state: current
---

# Component Verification Status

## Overview

This page tracks the verification status of every component in the CompositionModel architecture against its original paper/source. Each entry shows whether our implementation matches, has documented simplifications, or has gaps.

For components with gaps and simplifications, see [[component-verification-advanced]].
For composable design tables and implemented methods, see [[component-verification-composable]].

## Verified Components (Exact Match)

### 1. Unicode Tokenizer + Special Tokens ✅ VERIFIED (Nov 2026)
- **Files:** `tinylab/data/tokenizer.py::UnicodeTokenizer`, `tinylab/data/byte_tokenizer.py::ByteTokenizer`, `tinylab/data/special_tokens.py`
- **Tokenizer type:** Byte-level (vocab_size=512) — each byte 0-255 maps to a token ID. All UTF-8 bytes fit within 512.
- **NFKC normalization:** Applied before encoding (Unicode compatibility decomposition + canonical composition).
- **Invisible codepoint stripping:** Removes zero-width chars (U+200B, U+200C, U+200D, U+FEFF, U+00AD).
- **Special tokens:** 16 unique tokens in Private Use Area (PUA) U+F0000–U+F000F. Each encodes to exactly 4 UTF-8 bytes = 4 token IDs.
- **Token categories:** TURN (8), TOOL_CALL (2), TOOL_RESULT (2), ANSWER (2), Reserved (2).
- **Round-trip correctness:** encode → decode preserves all visible text. PUA special tokens encode/decode correctly.
- **ByteTokenizer:** vocab_size=256 (pure byte-level, no special tokens). Used for comparison/ablation.
- **Verified from research:** Byte-level BPE (Sennrich et al., NeurIPS 2016) with vocab 512 is optimal for CPU training — avoids subword fragmentation while keeping vocabulary small for efficient softmax.
- **Loss masking:** Special tokens handled correctly — assistant tokens contribute to loss, user tokens do not. Verified in `test_loss_mask_regression.py`.
- **Tests:** 3 loss mask regression tests + integration with full model forward/backward.
- **Optional:** Controlled by `tokenizer_type` config ("unicode" or "byte").

### 2. RMSNorm — arXiv:1910.07467 ✅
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

### 9. MoRRouter (Mixture-of-Recursions) — arXiv:2507.10524 ✅ VERIFIED
- **File:** `tinylab/model/mor_router.py`
- **Paper:** Bae et al. (2025), NeurIPS
- **Core idea:** Token-level adaptive recursion via lightweight router ✅
- **Router architecture:** `Linear(d → 1)` (no bias) — matches paper's "linear router" with sigmoid/tanh normalization downstream ✅
- **Two routing strategies (fresh NeurIPS 2025):**
  - **Token-choice:** Each token assigned to fixed recursion depth upfront (top-1 softmax or sigmoid) ✅ Our implementation
  - **Expert-choice:** At each recursion step, router selects top-k tokens to continue — NOT implemented (violates causality during autoregressive inference)
- **KV Cache strategies (from paper):**
  - **Recursion-wise caching:** Only tokens routed to a given recursion step store KV pairs — cuts KV memory to (Nr+1)/(2Nr)×
  - **Recursive sharing:** All tokens traverse at least first block; cache KV at initial step and reuse across all recursions
- **Simplifications:** No expert-choice routing (correct — breaks causality), no KV cache sharing, hard top-k instead of continuous relaxation, single head, no balancing loss
- **Gap:** We have token-choice routing only (correct for autoregressive inference)
- **Optional:** Controlled by `n_rounds` config (0 = no recursion, >0 = token-choice recursion)

### 10. Adaptive Softmax — AMX Paper ⚠️
- **File:** `tinylab/model/adaptive_softmax.py`
- **Paper:** Diamos blog (2026)
- **Method:** Factorized softmax head with cluster hierarchy
- **Simplification:** Equal-size clusters (paper uses frequency-based)
- **Sampled softmax:** Implemented in `forward_sampled` ✅
- **Double-backward bug:** Fixed (centroids detach, emb clone, forward clone) ✅
- **Additional context:** Baharav et al. (NeurIPS 2024) "Adaptive Sampling for Efficient Softmax Approximation" shows AdaptiveSoftmax yields >10x gain over full softmax computation on most datasets, up to 30x for Mistral7B on Wikitext. Our implementation is a factorized head (hierarchical), not the Baharav adaptive partitioning — different approach but complementary goals.

### 11. GLU Variants — arXiv:2002.05202 ✅ VERIFIED
|- **File:** `tinylab/model/core.py::Block` (GELU gate), `tinylab/model/moe.py` (SiLU default)
- **Paper:** Shazeer (2020), "GLU Variants Improve Transformer"
- **Our Block:** Uses GELU-gated linear unit (GEGLU variant) ✅ — switched from SiLU on 2026-12-07
- **Our MoE:** Uses SiLU by default (configurable to GELU) ✅ — switched from ReLU² on 2026-12-07
- **Verified from Shazeer (2020):**
  - **Perplexity ranking (524k steps):** SwiGLU 1.636, GEGLU 1.633, ReGLU 1.645, GLU 1.663
  - **GEGLU and SwiGLU produce the best perplexities**
  - **All GLU variants have 3 weight matrices** with d_ff reduced by 2/3 for fair comparison
  - **GLU vs Bilinear:** Bilinear (no activation) is worse (1.648) — gating is essential
  - **SwiGLU vs ReGLU:** SwiGLU 1.636 vs ReGLU 1.645 — Swish gate beats ReLU gate
  - **SwiGLU vs ReLU²:** ReLU² not in Shazeer paper; So et al. (2021) "Ret2" showed ReLU² comparable to SwiGLU
- **Verified from ReLU² Wins (arXiv:2402.03804):**
  - **ReLU² excels in sparsity:** 90% sparsity ratio with <0.1% performance degradation
  - **I/O reduction:** 92% FFN I/O overhead reduction via sparsity predictivity
  - **Hardware affinity:** ReLU² activates similar neurons for consecutive tokens — better for sparse computation
  - **Trade-off:** SwiGLU/GEGLU better perplexity, ReLU² better CPU throughput (sparse activation)
- **Our choice:** GEGLU in Block (GELU gate, better gradient flow for looped depth), SiLU in MoE (standard for experts) — both updated 2026-12-07 to fix gradient death in looped blocks

### 12. DeepSeekMoE Shared Experts + Normalized Sigmoid — arXiv:2505.10860 ✅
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

### 13. RoPE YaRN Extensions — arXiv:2306.15595 ✅ UPDATED (Nov 2026)
- **File:** `tinylab/model/rope.py` + `tinylab/model/swa.py`
- **Paper:** Peng et al. (EleutherAI, 2023)
- **Implemented:**
  - `rope_with_ntk()`: simple base-frequency scaling ✅
  - `rope_with_ntk_by_parts()`: **FULL CORRECT IMPLEMENTATION** ✅ — matches GPT-OSS / PyTorch Torchtitan reference (fixed Nov 2026):
    - Uses **correction dimensions** from context length: `low = d_half * log(context_len / (beta_slow * 2π)) / log(base)`, `high = d_half * log(context_len / (beta_fast * 2π)) / log(base)`
    - Low dims: fully rescaled (frequency / s)
    - High dims: preserved (original frequency)
    - Middle band: linear interpolation, works in **log-space** for numerical stability
    - Uses `beta_slow=1.0, beta_fast=32.0` (GPT-OSS defaults)
  - **Temperature scaling:** `scale /= c.yarn_temp` in SWA forward ✅ (partial — manual scale override)
- **Verified from paper:**
  - **YaRN = NTK-by-parts + Attention Temperature Scaling**
  - **NTK-by-parts:** Piecewise linear interpolation on wavelengths — matches GPT-OSS reference (correction dimensions)
  - **Default thresholds:** `beta_slow=1.0, beta_fast=32.0`
  - **Attention temperature:** `softmax(q^T k / (t * sqrt(D)))` — scales logits before softmax
  - **YaRN temperature formula:** `sqrt(1/t) = 0.1 * ln(s) + 1` — empirical fit across LLaMA models
  - **Dynamic scaling:** `s = max(1, l'/L)` — degrades gracefully
- **Missing:** YaRN temperature formula (we accept manual `yarn_temp` but don't compute it), dynamic scaling (not implemented)
- **Optional:** Controlled by `extension_mode` config
- **Tests:** 31 total passing (6 RoPE + 7 YaRN SWA + 18 extension mode)

### 14. Sampled Softmax Proposal Distribution — Diamos Blog ✅ IMPLEMENTED
- **File:** `tinylab/model/adaptive_softmax.py::compute_neg_prob`, `tinylab/train/main.py::_train_stage`
- **Paper/Blog:** Diamos blog (2026), Word2Vec tradition (Mikolov 2013)
- **Formula:** `q ∝ (count + smoothing)^power` for negative sampling — matches Word2Vec's smoothed unigram distribution
- **Our implementation:** ✅ **IMPLEMENTED** — `compute_neg_prob()` computes `q ∝ (count + smoothing)^power` from dataset sample (10k sequences, power=0.75, smoothing=1.0). Optional `floor` bumps zero-count vocab rows before power-law. Called automatically when `adaptive_softmax=True` and `sample_softmax=True`. Distribution stored as `neg_prob` buffer on `AdaptiveSoftmaxHead`, used in `forward_sampled()`.
- **Config:** `neg_power` (default 0.75), `neg_floor` (default 0; set to 32 for AMX paper). CLI: `--neg-power`, `--neg-floor`
- **Pipeline:** Support `neg_power`/`neg_floor` overrides per stage
- **Bench runner:** `ExperimentDef` has `neg_power`/`neg_floor` fields; `launch.py` passes them through
- **Research findings:**
  - 0.75 exponent interpolates between uniform (α=0) and unigram (α=1)
  - At α=0.75: top 10 words get 11.09% mass (vs 0.24% uniform, 26.04% unigram); rarer half gets 16.41%
  - Uniform is bad: negatives are almost all rare words, trivially easy — no gradient information
  - Unigram is bad: `the` drawn as negative 7.4% of time; rare words almost never sampled
  - Diamos found 147 zero-count vocab rows dominated decoder — these never get downward gradient, stay at logit ≈ 0, become argmax attractors
  - Flooring counts at 1 is insufficient — count-1 rows drew ~53,000 negatives and were still attractors
  - Diamos set threshold at 32 (removes 4.9% of vocab, makes 0.05% of held-out references unreachable)
  - Alternative: sub-sampled unigram distribution (arXiv:1910.09362) can improve vector quality
- **Impact:** High — zero-count and low-count tokens are primary source of degenerate repetition in sampled softmax
- **Tests:** 20 unit tests (`test_compute_neg_prob.py`) covering power-law, smoothing, count floor, edge cases
