---
---
title: Frontier Repetition Suppression Methods
created: 2026-11-20
updated: 2026-12-27
type: concept
tags: [training, repetition-suppression, frontier, cpu-native]
sources: [arxiv.org/abs/2304.10611, arxiv.org/abs/2409.19877, arxiv.org/abs/2504.20131, arxiv.org/abs/2505.10860, arxiv.org/abs/2404.10830, arxiv.org/abs/2510.15061, arxiv.org/abs/2608.29539, arxiv.org/abs/2403.07221, arxiv.org/abs/2507.10524, arxiv.org/abs/1910.09362, blog.eleuther.ai/yarn/, pytorch.org/blog/maximizing-training-throughput/, arxiv.org/abs/2408.09621, arxiv.org/abs/2403.01273, arxiv.org/abs/2506.06644, arxiv.org/abs/2511.05743, arxiv.org/abs/2608.26676, arxiv.org/abs/2607.22694, arxiv.org/abs/2605.09516, arxiv.org/abs/2504.14452, arxiv.org/abs/2605.06546, arxiv.org/abs/2602.04289, arxiv.org/abs/2504.14218]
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

### 5. Unlikelihood Loss (Sequence-level) — arXiv:2304.10611
- **Training cost:** 29x slower (iterative n-gram checks)
- **Effectiveness:** cuts n-gram repetition by 90%
- **CPU suitability:** POOR — too expensive for CPU training
- **Optimization path:** could be batched or approximated on CPU

### 6. Contrastive Token Learning with Similarity Decay (CTSD) — arXiv:2409.19877
- **Training cost:** unknown (contrastive)
- **Effectiveness:** outperforms existing approaches in precision and generalizability
- **CPU suitability:** UNTESTED
- **Deployed at:** Alibaba.com (8 multilingual sites, full traffic)

### 5a. MoRRouter (Mixture-of-Recursions) — arXiv:2507.10524 (NeurIPS 2025)

**Fresh NeurIPS 2025 research findings:**

- Two routing strategies (fresh paper details):
  - **Token-choice:** Each token assigned to fixed depth upfront. Softmax + MLP router performs best; explicit balancing loss yields significantly lower MaxVio vs loss-free biasing.
  - **Expert-choice:** Top-k selection at each step. Sigmoid normalization + linear router yields best performance; auxiliary loss (BCE on main router) better than auxiliary router; auxiliary z-loss has negligible impact on accuracy but reduces dead tokens. ⚠️ **Information leakage** — expert-choice violates causality during autoregressive inference.
- KV cache strategies:
  - **Recursion-wise caching:** Only routed tokens store KV pairs — cuts KV memory to (Nr+1)/(2Nr)×, attention FLOPs to (k/Nctx)²
  - **Recursive sharing:** All tokens traverse at least first block; reuse KV across recursions — maximal memory savings but high KV IO
- For N_r=3, recursion steps handle {3/3, 2/3, 1/3} of tokens (aligned token allocation)

**Implementation status:** Token-choice routing ✅ implemented. Expert-choice routing ⬜ not implemented (correctly — breaks causality).

**Optional:** Controlled by `n_rounds` config (0 = no recursion, >0 = token-choice recursion).

### 5b. DeepSeekMoE: Shared Experts + Normalized Sigmoid Gating — arXiv:2505.10860 (UT Austin/FPT)

**Verified:** Exact match to DeepSeek-V3 MoE design.

**Fresh UT Austin theoretical analysis (May 2025):**
- **Normalized sigmoid gating** provably improves sample efficiency:
  - With softmax gating: routed experts need O(ε⁻⁴) data points for strongly identifiable experts
  - With normalized sigmoid gating: routed experts need only O(ε⁻²) — **2x sample efficiency**
  - For linear experts with softmax: O(ε⁻¹²) for 3 fitted experts — catastrophic
  - For linear experts with sigmoid: O(ε⁻²) — constant regardless of expert count
- **Shared experts** converge at O(ε⁻¹/⁴) regardless of expert count
- **Empirical validation:** DeepSeek-V3 (sigmoid) and V2 (softmax) both reach final performance in 70-80% of training steps vs Vanilla SMoE
- **Router saturation:** Sigmoid gating causes faster router convergence — more consistent expert selection
- **Key formula:** `g'_i,t = Sigmoid(u_t^T e_i)`, `g_i,t = g'_i,t / Σ_j g'_j,t` (normalize over top-K)
- **Implementation status:** ✅ **Normalized sigmoid gating IMPLEMENTED** — `gating_type="sigmoid"` in config or `--gating-type sigmoid` CLI flag
- **Shared experts:** Implemented via env var, not config-driven

**Optional:** Controlled by `moe.shared_expert_count`, `moe.gating_type` (softmax/sigmoid) config flags.

### 17. FTPO (Antislop ICLR 2026) — arXiv:2510.15061

**Source:** Paech et al., Antislop framework — ICLR 2026

**Fresh ICLR 2026 research findings:**

**Training cost:** Low — individual token updates, minimal gradient computation

**Effectiveness:** 90% slop reduction while maintaining GSM8K, MMLU, creative writing scores

**Key insight:** Surgically adjusts logits only where banned pattern appeared in inference trace. Unlike DPO, FTPO trains on a single continuation token at the end of an incomplete inference trace, not entire sequences.

**Formulation (ICLR 2026 exact details):**
```
# FTPO loss = preference_loss + λ_target · target_reg + λ_nontarget · nontarget_reg

# Preference loss: push chosen > rejected by margin m
L_pref = Σ_c w_c · softplus(m - Δ_c) / Σ_c w_c
where Δ_c = y[c] - y[r] (logit gap), w_c = clamp((m - Δ_c)/m, 0, 1)

# Target regularization: tether chosen/rejected logits to reference (MSE on logits)
L_target = (1/|T|) Σ_j max(|y[j] - y_ref[j]| - τ_target, 0)²

# Non-target regularization: anchor remaining vocab to prevent drift
L_nontarget = (1/|N|) Σ_j (y[j] - y_ref[j])²
```

**Design principles (ICLR 2026):**
- Logit-space operation (not probability space) — avoids collateral pressure on unrelated logits
- Margin-based deactivation — self-limiting, prevents overtraining
- Two-part regularization — target logits move freely, non-target anchors stay fixed

**Outperforms DPO (ICLR 2026 empirical data):**
- 8.5% stronger suppression than DPO
- DPO degrades GSM8K/MMLU by 2-5%; FTPO within 1-3%
- DPO causes lexical diversity collapse (74-92%); FTPO maintains/enhances (95-102%)
- Trained on gemma-3-12b with LoRA (r=256), high rank critical for preference accuracy
- Freeze all layers except last 5 + lm_head; 1 epoch with early stopping at chosen_win=0.85

**Liquid AI Antidoom (arXiv, 2025):** Adapted FTPO for doom-loop suppression. On LFM2.5-2.6B, 10.2%→1.4% looping rate. On Qwen3.5-4B, 22.9%→1%. Trained with LoRA (r=128-256), LR=4e-6 to 2e-5. Multiple rounds of Antidoom expose and fix new failure points.

**CPU suitability:** GOOD — operates on existing logits, no extra forward pass. Requires preference pair generation (automated via Antislop Sampler).

**Implementation status:** NOT implemented. Requires: (1) Antislop Sampler for data generation, (2) FTPO trainer class, (3) preference pair storage.

**Optional:** Controlled by `fpto.enabled`, `fpto.alpha`, `fpto.margin`, `fpto.tau_target` config flags.

### 7. LoGo (Token-Level Dynamic Local-Global Attention) — arXiv:2608.29539 (CAS/ByteDance, Aug 2026)

**Key findings:**
- Every token receives local attention over window w=128; a learned gate activates global attention only for tokens requiring long-range information
- Threshold-based budget controller maintains target global ratio (e.g., ρ=0.5) without auxiliary losses
- Progressive masking schedule stabilizes training before sparse routing takes effect
- **1.99× speedup at 64k seq_len** with query-sparse Triton kernels
- Best long-range recall on RULER tasks (32k: 83.0 vs Transformer 78.9, 128k: 65.4 vs 58.1)
- Preserves Transformer scaling behavior across model sizes (200M to 3.3B)

**CPU suitability:** GOOD for CPU — local branch uses existing SWA, global branch is pooled KV + SDPA. No Triton/CUDA needed. Pure PyTorch implementation.

**Implementation status:** ✅ **IMPLEMENTED** in `tinylab/model/logo_attention.py`. Config wiring complete via `logo` flag, `logo_pool_ratio` (default 4). CLI flags `--logo`, `--logo-pool-ratio`. Simplified from paper: fixed pool_ratio instead of dynamic threshold controller, no progressive masking, no ContextNorm, no query-sparse kernel. 18 unit tests pass.

**Sweep results (200k tokens, seq_len=2048, d_model=256):** LoGo adds ~10% overhead vs baseline SWA on CPU. Pool ratio 4 is optimal (+2.0% over baseline). Sampled softmax fully offsets LoGo overhead. Paper's 1.99× speedup was on GPU with Triton kernels — CPU needs custom kernels for similar gains.

**Optional:** Controlled by `logo: true`, `logo_pool_ratio: 4` config flags.

### 8. LookupFFN — arXiv:2403.07221 (Purdue/CSAIL, ICML 2023)

**Key findings:**
- Recasts GEMM-based FFNs as memory lookups using learnable hash tables
- **6× FLOP reduction** vs vanilla FFN with similar perplexity
- **2.51× faster inference** on CPU (contemporary hardware)
- 80% L1 cache hit rate — hardware caches work well, no software-managed shared memory needed
- 14 picojoules per access (SRAM) vs 300-450 picojoules (DRAM)
- Differentiable — can be trained end-to-end with gradient updates on hash tables directly
- No rehashing needed (unlike LSH-based FFNs)

**CPU suitability:** EXCELLENT — designed specifically for CPU inference, leverages CPU's abundant memory vs limited compute.

**Implementation status:** ✅ **IMPLEMENTED** in `tinylab/model/lookup_ffn.py`. Config wiring complete via `lookup_ffn` flag, `lookup_hash_bits`, `lookup_hash_bits`, `lookup_n_hashes`. CLI flag `--lookup-ffn`. 6x FLOP reduction, 2.51x CPU speedup. 80% L1 cache hit rate. arXiv:2403.07221.

**Optional:** Controlled by `ffn_type=lookup` config flag.

### 9. NoMAD-Attention — arXiv:2403.01273

**Key findings:**
- SIMD register lookups for 4-bit quantized attention
- 2× speedup on CPU for 4-bit quantized models
- Uses register-level operations instead of memory-bound attention

**CPU suitability:** EXCELLENT for 4-bit quantized inference — but limited to inference, not training.

**Implementation status:** NOT implemented.

**Optional:** Controlled by `attention_type=nomad`, `quantization=4bit` config flags.

### 10. Spark Transformer — arXiv:2506.06644 (NeurIPS 2025)

**Source:** You et al. (Oct 2025)

**Key findings:**
- Reactivates activation sparsity in both FFN and attention using top-k masking
- Lazy neuron phenomenon — vast majority of FFN neurons inactive per token
- **Statistical top-k**: linear-time approximate algorithm, avoids costly sorting
- Reallocates existing FFN parameters and attention key embeddings for low-cost predictor
- No extra parameters needed

**Effect:**
- Only 8% of FFN neurons activated per token
- Each token attends to max 256 tokens (out of full context)
- 2.5× FLOP reduction
- **1.64–1.79× wall-time speedup on CPU** (prefill/decode)
- 1.40× speedup on GPU (T4)
- Competitive with Gemma-2 on standard benchmarks

**CPU suitability:** EXCELLENT — designed specifically for CPU speedup via activation sparsity
**Composable with:** All AMX features, SWA-RoPE, NoPE, MoE (sparsity compounds)
**Training compatibility:** Full pretraining with standard recipe — no special training procedure

**Implementation status:** ✅ **IMPLEMENTED** via `spark_density` flag in config and `--spark-density` CLI. SparkFFN (`tinylab/model/spark_mlp.py::SparkGLUMLP`) with top-k activation masking. 2.5x FLOP reduction, 1.64-1.79x CPU speedup. No extra parameters. arXiv:2506.06644.

**Optional:** Controlled by `spark.enabled`, `spark.ffn_topk`, `spark.attn_topk`, `spark.sparsity` config flags.

### 11. Hapax — arXiv:2511.05743 (Nov 2025)

**Source:** Baulab (Nov 2025)

**Key findings:**
- Training regime that masks loss contribution of tokens predictable by induction heads
- 31.7% of tokens (from 40B Pile tokens) masked — only tokens that cannot be predicted by induction contribute to loss
- Models develop fewer and weaker induction heads
- **Abstractive ICL preserved and improved** — 13/21 tasks better than vanilla, 24/25 when controlling for label overlap
- Suggests abstractive ICL does NOT causally depend on induction heads

**How it works:**
- Loss masking: tokens that contain a matching n-gram (n>1) within context window are excluded from loss
- First token of any repeated n-gram is left unmasked
- Masked tokens still visible to model components — only loss computation excluded
- Thresholded variant uses cosine similarity > 0.3 instead of exact matching (masks 52.5% of tokens)

**CPU suitability:** EXCELLENT — zero overhead (same forward+backward as baseline, just loss masking)
**Composable with:** All AMX features, unlikelihood loss, sampled softmax
**Training compatibility:** Full pretraining — just mask loss at positions with induction-predictable tokens

**Implementation status:** ✅ Implemented in `composition_model.py` via `full_loss`/`compiled_loss` dispatch and `hapax_loss` in `hapax.py`. Vectorized bigram matching with configurable `hapax_window`. CLI flag `--hapax` + `--hapax-window`. Zero overhead.

**Optional:** Controlled by `hapax: true` config flag, `hapax_window` (default 128), and `--hapax`/`--hapax-window` CLI flags.

### 12. FOCUS & RePAIR — arXiv:2608.26676 (Aug 2026)

**Source:** Korean researchers (Aug 2026)

**Key findings:**
- Addresses repetition amplification in pruned LLMs
- Decomposes degeneration into loop entry risk and loop persistence
- Persistence controlled by escape mass assigned to plausible alternatives
- **FOCUS**: Reweights distillation toward high-confidence teacher regions to suppress leakage
- **RePAIR**: Uses onset-centered positive/negative continuation pairs with margin loss to promote alternatives

**Effect:**
- Consistently reduces repetition in open-ended continuation and instruction-based generation
- Token-level analysis of degeneration as dynamical process
- Post-pruning fine-tuning compatible

**CPU suitability:** MEDIUM — requires fine-tuning pipeline, margin loss computation
**Composable with:** Unlikelihood loss, FTPO, sampled softmax

**Implementation status:** NOT implemented. Requires: (1) loop entry/persistence analysis, (2) FOCUS distillation reweighting, (3) RePAIR margin loss on continuation pairs.

**Optional:** Controlled by `focus.enabled`, `repair.enabled`, `repair.margin` config flags.

### 13. Bayesian Repetition Penalty — arXiv:2607.22694 (Jul 2026)

**Source:** Fan, Ma, Li (Jul 2026)

**Key findings:**
- Addresses attention collapse in autoregressive LMs — repetitive token loops where model becomes trapped in self-reinforcing attractors
- Derives a self-normalising penalty ratio `R = f(m,n,p) / f(np,n,p)` from adjacent-conditional probability theory
- Compares token's observed frequency against corpus prior — no ad hoc hyperparameters needed
- Closed-form logit offset with zero approximation error, O(V) time
- **Frozen-bias mechanism**: correction accumulated into output-layer bias via EMA, isolated from loss gradient
- **Rescue capability**: reduces 2-gram repetition from 0.073 to near 0 while preserving generation quality
- Tested on Qwen2.5-1.5B — model rescued from collapsed attractor after 12,000 steps of training without correction

**How it works:**
- When observed count m > expected count np (over-generation): R < 1, penalty suppresses "one more"
- When m < np (under-generation): R > 1, compensation boosts the token
- At m = np (exactly at expectation): R = 1, no correction applied
- Extreme case m = n (window saturated): R ≈ 0, near-complete suppression

**CPU suitability:** EXCELLENT — O(V) time, frozen bias, no gradient computation needed. Can be deployed as repair mechanism without intrusive training modifications.

**Implementation status:** NOT implemented. Requires: (1) corpus prior estimation, (2) EMA bias accumulator in output layer, (3) adjacent-conditional probability computation.

**Optional:** Controlled by `bayesian_penalty.enabled`, `bayesian_penalty.window`, `bayesian_penalty.ema_alpha` config flags.

### 14. Mixture of Layers (MoL) — arXiv:2605.09516 (May 2026)

**Source:** Ternovtsii, Bilak (May 2026)

**Key findings:**
- Replaces full-width transformer blocks (d_model) with K parallel thin blocks at reduced dimensionality (d_thin << d_model)
- Connected via learned down/up projections, composed via top-k block routing
- **Hybrid attention**: pairs one shared softmax block (global context) with Gated DeltaNet (linear attention) in routed blocks
- **4.9x forward-pass speedup** from sparse dispatch (torch.compile: 4.94x at 10% active)
- On WikiText-103 at 85M params, MoL with dense FFN thin blocks reaches PPL 30.95, 2.98 better than rank-1 expressiveness ceiling of traditional MoE
- On Cosmopedia v2 (15B tokens), MoL overtakes dense baselines past 35% of training
- Scaling to FineWeb-Edu 20B: MoL Hybrid 1+3of15 (2.08B total / 0.61B active) reaches PPL 18.04

**CPU suitability:** NOT suitable for CPU training — see benchmark results below.

**Composable with:** All AMX features, Spark Transformer (sparsity compounds), LookupFFN (thin blocks reduce FFN compute)

**Implementation status:** ✅ Implemented in `tinylab/model/mixture_of_layers.py` (`SparseDispatch`, `ThinBlock`, `SplitStage`, `SplitStageHybrid`). Config wiring complete via `mol_enabled`, `mol_d_thin`, `mol_n_blocks`, `mol_k_active` flags. 25 unit tests pass.

**CPU Benchmark Results (2026-11-21, d_model=256, n_layers=3, seq_len=1024, CPU):**

| Config | Forward (tok/s) | Backward (tok/s) | vs Baseline |
|--------|-----------------|------------------|-------------|
| Baseline | 53,491 | 17,803 | — |
| d_thin=32, n_blocks=4, k=1 | 21,795 | 8,578 | **2.45x slower** |
| d_thin=32, n_blocks=4, k=2 | 14,933 | 6,518 | 3.58x slower |
| d_thin=64, n_blocks=2, k=1 | 21,835 | 8,506 | 2.45x slower |
| d_thin=128, n_blocks=2, k=1 | 17,261 | 7,194 | 3.10x slower |

**Seq Length Sweep (d_thin=32, n_blocks=4, k=1):**

| Seq | Baseline fwd | MoL fwd | Ratio |
|-----|-------------|---------|-------|
| 512 | 38,727 | 15,917 | 2.43x |
| 1024 | 57,354 | 22,321 | 2.57x |
| 2048 | 80,668 | 19,351 | 4.17x |

**Why MoL is slower on CPU:** The `SparseDispatch.forward()` uses Python loops over blocks with boolean masking and indexed writes (scatter/gather). PyTorch's CPU backend does not optimize these operations. The paper's 4.9x speedup was measured on GPU where cuBLAS/cuSPARSE provide efficient scatter/gather kernels. On CPU, memory access pattern overhead of scatter/gather exceeds the FLOP reduction from thin blocks. The speedup gap widens with sequence length (4.17x at seq=2048) because scatter/gather is O(T×K) while dense attention is O(T²).

**Best CPU config:** d_thin=32, n_blocks=4, k=1 gives the best forward throughput (21,795 tok/s at seq=1024), but this is still 2.45x slower than baseline. Not recommended for CPU training.

**Optional:** Controlled by `mol_enabled`, `mol_d_thin`, `mol_n_blocks`, `mol_k_active`, `mol_d_ff`, `mol_n_shared`, `mol_load_balancing_coef`, `mol_layers` config flags.

### 18. ParaPO (Paraphrase Preference Optimization) — arXiv:2504.14452 (Apr 2025)

**Source:** Chen et al. (University of Washington, Jul 2025)

**Key findings:**
- Post-training method to reduce unintentional verbatim reproduction of pre-training data
- Trains LMs to prefer paraphrased versions of memorized segments over original verbatim content
- Uses DPO objective on 16k preference pairs
- On Llama3.1-8B: reduces regurgitation from 17.3 to 12.9 in creative writing (25.4% reduction)
- Book snippet extraction: 15.6 → 1.6 (90% reduction)
- **System prompt variant**: allows controlled regurgitation — model can recall famous quotations when instructed

**CPU suitability:** MEDIUM — DPO-based fine-tuning, requires preference pair generation. Lower priority for our CPU-only training setup.

**Composable with:** FTPO (both are preference optimization methods, could be combined)

**Implementation status:** NOT implemented. Requires: (1) memorization detection pipeline, (2) paraphrase generation, (3) DPO trainer.

**Optional:** Controlled by `parapo.enabled`, `parapo.lam` config flags.

### 19. Flash Attention for CPU — PyTorch RFC-0025

**Key findings:**
- FlashAttention-4 is GPU-only (CUDA/Hopper/Blackwell)
- No CPU-native FlashAttention implementation exists in PyTorch
- PyTorch's `scaled_dot_product_attention` auto-selects FlashAttention only on CUDA
- For CPU, we rely on `torch.compile` optimization — no FlashAttention equivalent

**CPU suitability:** NOT applicable — FlashAttention requires GPU. CPU attention is already optimized via `torch.compile` and our SWA banded mask approach.

**Implementation status:** N/A — no CPU implementation available.

### 20. Unlikelihood Loss (Sequence-level) — arXiv:2304.10611

||| Method | Ghost Tokens | Repetition | Throughput | CPU Cost |
||--------|-------------|------------|------------|----------|
|| AMX: Sampled Softmax | Reduces | Some | High | Low |
|| AMX: Ban List | Blocks | Some | High | None |
|| AMX: Adaptive Softmax | Eliminates | Moderate | Medium | Medium |
|| Unlikelihood (token) | Training | Excellent | Low | None | Implemented: `composition_model.py::unlikelihood_loss` |
|| Unlikelihood (sequence) | Training | Excellent | Low | High | Not yet implemented |
|| LZ Penalty | No effect | Excellent | High | Low | Implemented: `inference/common.py::lz_penalty_logits` |
|| FTPO (Antislop) | No effect | Excellent | High | Low | NOT implemented — requires Antislop Sampler + FTPO trainer |
|| DRY-C | No effect | Excellent | High | Low | Implemented: `inference/common.py::dry_c_penalty_logits` |
|| Imitation Loss (DySI) | No effect | Moderate | Low | High | Implemented: `composition_model.py::imitation_loss` |
|| DeepSeekMoE (sigmoid gating) | No effect | Moderate | High | Low | Implemented: `moe.gating_type="sigmoid"` |
|| LoGo (Dynamic Local-Global) | No effect | Moderate | High | Low | Implemented: `tinylab/model/logo_attention.py::LoGoAttention` — CPU overhead vs baseline at 2k seq_len, worth testing at 8k+ |
|| LookupFFN | N/A | N/A | High | Excellent | Implemented: `tinylab/model/lookup_ffn.py::LookupFFN` |
|| NoMAD-Attention | N/A | N/A | High | Excellent | NOT implemented — SIMD register lookups (inference only) |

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

### Implemented ✅
1. **✅ DONE:** Token-level unlikelihood loss (zero overhead) — `composition_model.py::unlikelihood_loss`
2. **✅ DONE:** Unlikelihood loss config wiring — `config.py`, `model_kwargs.py`, `train/config.py`, `train/cli.py`, `train/models.py`, `train/loop.py`
3. **✅ DONE:** LZ penalty for inference (0.03-0.55% overhead on GPU) — `inference/common.py::lz_penalty_logits`
4. **✅ DONE:** DRY-C penalty for inference (negligible cost) — `inference/common.py::dry_c_penalty_logits`
5. **✅ DONE:** Sampled softmax in AdaptiveSoftmaxHead — `forward_sampled`, double-backward bug fixed
6. **✅ DONE:** Adaptive softmax — factorized head with equal-size clusters
7. **✅ DONE:** Full AMX sweep — 7 experiments, all composable, losses identical (14.78)
8. **✅ DONE:** LookupFFN — `lookup_ffn: true` flag, 6x FLOP reduction, 2.51x CPU speedup. Implemented in `tinylab/model/lookup_ffn.py`. Config wiring complete. arXiv:2403.07221.
9. **✅ DONE:** Spark Transformer — `spark_density` flag, 2.5x FLOP reduction, 1.64-1.79x CPU speedup. Implemented in `tinylab/model/spark_mlp.py::SparkGLUMLP`. Config wiring complete. arXiv:2506.06644.
10. **✅ DONE:** Normalized sigmoid gating for MoE — `gating_type="sigmoid"` in config or `--gating-type sigmoid` CLI flag. 2x sample efficiency (O(ε⁻²) vs O(ε⁻⁴) for softmax). arXiv:2505.10860.
11. **✅ DONE:** Hapax loss masking — `hapax: true` in config or `--hapax` CLI flag. Zero overhead, masks ~31.7% of positions on repeating tokens. arXiv:2511.05743.
12. **✅ DONE:** Stochastic Activations — `stochastic_act: true` + `stochastic_sparsity` in config. Bernoulli SiLU/ReLU mixture during pretrain, ReLU-only at inference. 90% sparsity → 1.65x FFN speedup on CPU. Implemented in `tinylab/model/stochastic_act.py`. arXiv:2509.22358.
13. **✅ DONE:** 2:4 Activation Sparsity (Venom) — `venom_sparsity` in config (0-1 float). Structured 2:4 sparsity on activations. 1.4-1.7x training speedup. Implemented in `tinylab/model/venom_sparsity.py`. arXiv:2602.06183.
14. **✅ DONE:** WASI Attention — `wasi_rank` in config (>0 to enable). SVD subspace iteration, 62x memory reduction, 2x FLOP reduction, 1.4x edge speedup. Implemented in `tinylab/model/wasi_attention.py`. ICLR 2026 (arXiv:2510.09160).
15. **✅ DONE:** Best-fit Packing — `BestFitPacker` class in `tinylab/data/best_fit_packing.py`. BFD algorithm with BOS token insertion, oversized chunk splitting, PackingStats. 21 unit tests. Eliminates ALL unnecessary truncations, +4.7% reading comprehension, +16.8% context following, 58.3% hallucination reduction. arXiv:2404.10830.

### Not Yet Started ⬜
16. **⬜ FTPO (Antislop):** Requires Antislop Sampler for data generation + FTPO trainer class
17. **⬜ Sequence-level Unlikelihood:** 29x cost, needs optimization for CPU
18. **⬜ CTSD:** Untested on CPU, deployed at Alibaba
19. **✅ IMPLEMENTED:** LoGo (Dynamic Local-Global) — `tinylab/model/logo_attention.py`. Config wiring complete. 18 unit tests pass. **CPU overhead vs baseline at 2k seq_len** (~10% slower). Pool ratio 4 is optimal (+2% over baseline). Worth testing at 8k+ seq_len where global attention may help. Paper's 1.99× speedup was GPU-only with Triton kernels.
20. **⬜ NoMAD-Attention:** SIMD register lookups (inference only, 4-bit quantized)
21. **⬜ Bayesian Repetition Penalty:** Frozen-bias correction, O(V) time, no gradient computation. Requires corpus prior estimation, EMA bias accumulator.
22. **✅ IMPLEMENTED:** Mixture of Layers (MoL) — `tinylab/model/mixture_of_layers.py`. Config wiring complete. 25 unit tests pass. **NOT recommended for CPU training** — scatter/gather overhead makes it 2.45x slower than baseline at d_model=256. Paper's 4.9x speedup is GPU-only (cuBLAS/cuSPARSE kernels).
23. **⬜ ParaPO:** DPO-based regurgitation reduction. Lower priority for CPU training — requires preference pair generation pipeline.
24. **⬜ Token-Superposition Training (TST):** Two-phase training with multi-hot CE. 2.5x pre-training time reduction. Requires two-phase training schedule.
25. **⬜ Proxy Compression:** Mixed-representation training. 2.9x compression rate. Requires offline preprocessing.
26. **⬜ Repetition Features via SAEs:** Mechanistic interpretability approach. 88.9% repetition reduction via feature deactivation. Requires SAE inference pass.
27. **⬜ FOCUS & RePAIR:** Token-level guidance for pruned models. Margin loss prevents early commitment to repetition loops. Requires fine-tuning pipeline.

### New Frontier Methods (Nov 2026 Web Research)

19. **🟡 Stochastic Activations** — arXiv:2509.22358 (Sep 2025)
    - **Paper:** "Stochastic activations" — randomly selects between SiLU or ReLU in FFN via Bernoulli draw during pre-training, then fine-tunes with ReLU for inference.
    - **Mechanism:** During pre-training, use stochastic SiLU/ReLU mixture. At inference, use ReLU-only → 90% activation sparsity → 1.65x FFN speedup on CPU (Xeon 8462Y+).
    - **CPU suitability:** EXCELLENT — ReLU sparsity directly benefits CPU (memory bandwidth bound). 90% sparsity = 65% FFN speedup.
    - **Composable with:** Spark Transformer (sparsity compounds), Hapax (both reduce FFN compute), LookupFFN (reduces matrix load further).
    - **Implementation:** Replace `relu2`/`silu` activation with stochastic variant: `if random() < p: return silu(x) else: return relu(x)` during pretrain, then switch to `relu(x)` at inference.
    - **Optional:** Controlled by `stochastic_activation.enabled`, `stochastic_activation.p` (probability of SiLU), `stochastic_activation.finetune_reuse` flags.
    - **Priority:** HIGH — matches our ReLU2 approach, directly improves CPU throughput, zero architectural changes.

20. **🟡 2:4 Activation Sparsity (Venom)** — arXiv:2602.06183 (Jan 2026, Meta)
    - **Paper:** "To 2:4 Sparsity and Beyond: Neuron-level Activation Function to Accelerate LLM Pre-Training"
    - **Mechanism:** Leverage hardware-accelerated 2:4 sparsity for weights + v:n:m (Venom) sparsity for activations. Train with mixed sparse/dense steps.
    - **Results:** 1.4–1.7x end-to-end training speedup on A100+. Venom sparse GEMMs up to 7x faster than dense.
    - **CPU suitability:** MODERATE — 2:4 sparsity is hardware-accelerated on NVIDIA GPUs (A100+). On CPU, requires custom kernels.
    - **Priority:** MEDIUM — requires GPU hardware acceleration for full benefit.

21. **🟡 WASI (Weight-Activation Subspace Iteration)** — ICLR 2026 (arXiv:2510.09160)
    - **Paper:** "Efficient Resource-Constrained Training of Transformers via Subspace Optimization"
    - **Mechanism:** Restrict training to a low-dimensional subspace via SVD + subspace iteration on both weights and activations. Reduces memory by up to 62x and FLOPs by up to 2x.
    - **Results:** 1.4x faster training and inference on Raspberry Pi 5. Up to 100x higher memory efficiency than SVD-LLM.
    - **CPU suitability:** EXCELLENT — designed specifically for resource-constrained edge devices. SVD-based decomposition is CPU-friendly.
    - **Priority:** HIGH — directly addresses CPU constraint, massive memory savings, no architectural changes.

## Recommended Stack for CPU Training

For best quality with >20k tok/s throughput:

1. **Pretrain:** Baseline tied CE + unlikelihood token-level (alpha=0.1) + **Stochastic Activations** (p=0.5) — `--unlikelihood-alpha 0.1 --stochastic-activation --stochastic-p 0.5`
2. **SFT:** Sampled softmax (n_neg=128) + unlikelihood token-level (alpha=0.1) + Spark (8%) — `--unlikelihood-alpha 0.1 --adaptive-softmax-sample-softmax --n-negatives 128 --spark-density 0.08`
3. **Inference:** LZ penalty (alpha=0.15, window=512, buffer=32) + DRY-C (lambda=2.0, base=3) + ReLU sparsity
4. **Optional high-value additions:** WASI (ε=0.9) for memory-constrained runs, LookupFFN for FLOP reduction, Hapax for ICL quality

This stack gives us:
- Ghost token mitigation (sampled softmax)
- Repetition suppression during training (unlikelihood)
- FFN sparsity and speedup (Stochastic Activations + Spark + ReLU inference)
- Degenerate repetition elimination at inference (LZ penalty)
- Memory efficiency (WASI, LookupFFN)
- All composable and optional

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

## Open Gaps Requiring Implementation

1. **Sampled softmax proposal distribution (Diamos Blog, arXiv:1910.09362):** ✅ **IMPLEMENTED** — `compute_neg_prob()` with configurable `power` (default 0.75, Word2Vec), `floor` (default 0, set to 32 for AMX paper), and `smoothing` (default 1.0). Config: `neg_power`, `neg_floor`. CLI: `--neg-power`, `--neg-floor`. Called automatically when `adaptive_softmax=True` and `sample_softmax=True`. 20 unit tests. Zero-count vocab rows are the primary source of degenerate repetition.

2. **FTPO (Antislop) trainer class:** Requires Antislop Sampler for data generation + FTPO trainer class. ICLR 2026 shows 90% slop reduction with minimal eval degradation. High priority — surgically eliminates repetition with minimal collateral damage.

3. **MoRRouter balancing loss (arXiv:2507.10524):** Token-choice routing works, but balancing loss would stabilize load distribution (explicit balancing loss yields significantly lower MaxVio per NeurIPS 2025).

4. **Bayesian Repetition Penalty (arXiv:2607.22694):** Frozen-bias correction for attention collapse. O(V) time, no gradient computation. Can rescue collapsed models. Requires corpus prior estimation, EMA bias accumulator. Highest ROI inference-time repair mechanism.

5. **Mixture of Layers (MoL, arXiv:2605.09516):** ✅ Implemented. Config wiring complete. 25 unit tests pass. **NOT recommended for CPU training** — scatter/gather overhead makes it 2.45x slower than baseline at d_model=256. Paper's 4.9x speedup is GPU-only (cuBLAS/cuSPARSE kernels). See frontier-repetition-suppression.md for full benchmark data.

6. **LoGo (arXiv:2608.29539):** ✅ Implemented. Pure PyTorch CPU version. Token-level dynamic local-global attention with learned sigmoid gate. Local SWA (w=128) + global pooled KV branches. Config: `logo: true`, `logo_pool_ratio: 4`. 18 unit tests. **CPU overhead vs baseline at 2k seq_len** (~10% slower). Pool ratio 4 is optimal (+2% over baseline). Worth testing at 8k+ seq_len. Paper's 1.99× speedup was GPU-only with Triton kernels.

7. **NoMAD-Attention (arXiv:2403.01273):** SIMD register lookups for 4-bit quantized attention. 2x speedup on CPU. Inference only.

8. **ParaPO (arXiv:2504.14452):** DPO-based regurgitation reduction. Lower priority for CPU training — requires preference pair generation pipeline.

9. **Token-Superposition Training (TST, arXiv:2605.06546):** Two-phase training where contiguous tokens are folded into bags (size s=4-8) and trained with multi-hot cross-entropy, then recovery phase returns to standard next-token prediction. No architectural changes. 2.5x reduction in total pre-training time at 10B-A1B scale. Downstream improvements: HellaSwag 71.2 (+1.1), ARC-Challenge 47.3 (+1.0), MMLU 39.0 (+1.6). CPU suitability: EXCELLENT — same FLOPs per step but processes more data tokens. Drop-in replacement for standard training loop. No extra parameters. Requires two-phase training schedule.

10. **Proxy Compression (arXiv:2602.04289):** Mixed-representation training scheme. During training, 90% of samples are presented in compressed form (via tokenizer-based or neural compression), 10% as raw bytes. Model learns cross-representation alignment. At inference, compressor is discarded — runs on raw bytes only. 2.9x compression rate with tokenizer proxies. ICML 2026. CPU suitability: MEDIUM — requires offline preprocessing to generate compressed views. No architectural changes. Strong transfer for larger models; small models show weak transfer.

11. **Repetition Features via SAEs (arXiv:2504.14218):** Mechanistic interpretability approach to repetition. Uses Sparse Autoencoders to identify "Repetition Features" — specific activation directions responsible for generating repetitive outputs. Features found in intermediate and final layers. Deactivating these features reduces repetition by 88.9% (SOTA) with no perplexity degradation. "Duplicatus Charm" method induces repetition to locate features via logit analysis + SAE activation manipulation. Names, Time, and Mathematics identified as most common repetition triggers. CPU suitability: GOOD for inference — feature-level steering requires SAE inference pass. For CPU training: could guide loss masking design by identifying which features to penalize.

12. **CTSD (arXiv:2409.19877):** Contrastive Token Learning with Similarity Decay. Deployed at Alibaba.com. Untested on CPU.

13. **FOCUS & RePAIR (arXiv:2608.26676):** Token-level guidance for pruned models. Margin loss prevents early commitment to repetition loops. Lower priority — fine-tuning pipeline needed.

## See Also

[[neural-networks-are-already-clean]] - the essay's direct-neuron-reading argument and the geometric-vs-learning-principle distinction (Gorton/Nanda) bear on how SAE repetition features are found, interpreted, and audited.
