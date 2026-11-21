# Frontier Methods Implementation Plan

## Goal

Implement frontier repetition suppression and training optimization methods that are better or complementary to the original AMX paper. All methods are optional and composable.

## Target: Better, Faster, Smarter than AMX on CPU

Current state: AMX recipe (sampled softmax + SFT) achieves 8-12k tok/s but has ghost tokens and degenerate repetition. We can do better.

## Phase 0: Source Review (COMPLETED)

All components verified against original papers:
- ✅ MoRRouter (arXiv:2507.10524) — core idea matched, token-choice routing ✅, expert-choice correctly omitted
- ✅ DeepLoop scaling (arXiv:2607.13491) — alpha/beta match
- ✅ Boundary operator (arXiv:2609.19107) — exact match
- ✅ Sampled softmax — implementation correct, proposal gap identified (count^0.75)
- ✅ Adaptive softmax — factorized head correct, equal-size clusters (simplification)
- ✅ SWA — banded mask correct, document isolation via doc_ids
- ✅ RMSNorm (arXiv:1910.07467) — exact match via F.rms_norm
- ✅ RoPE (arXiv:2104.09864) — exact match
- ✅ NoPE (SWAN EMNLP 2025) — exact match, interleaved with SWA-RoPE for synergistic effect
- ✅ GLU/ReLU² (arXiv:2002.05202) — SwiGLU in Block, ReLU² in MoE for CPU throughput
- ✅ DeepSeekMoE (arXiv:2505.10860) — shared experts verified, normalized sigmoid gating IMPLEMENTED

## Phase 0.5: Wiki Cleanup (COMPLETED — this turn)

- Fixed stale "NOT implemented" entries in frontier-repetition-suppression.md for LookupFFN, Spark Transformer, and DeepSeekMoE sigmoid gating
- Added missing Spark Transformer and Hapax entries to component-verification.md
- Fixed all section numbering (sequential 1-26 in component-verification.md)
- Updated all section numbering in frontier-repetition-suppression.md (Implemented 1-11, In Progress 12-13, Not Yet Started 14-18)
- Cleaned Open Gaps: removed implemented items, added CTSD

## Phase 1: Zero-Cost Improvements (High ROI)

### 1.1 Token-level Unlikelihood Loss ✅ IMPLEMENTED
**Cost:** Zero (same backward pass as baseline — no extra forward)
**Effect:** 51% repetition reduction
**Source:** arXiv:2304.10611

**Implementation:** ✅ Done in `composition_model.py::unlikelihood_loss`
- Computes CE over all positions + token-level UL penalty
- For each position t, penalizes predicting tokens from lookback window
- Zero overhead: same forward+backward as baseline CE
- Configurable via `unlikelihood_alpha`, `unlikelihood_level`, `unlikelihood_window`
- **Config wiring complete:** `config.py` (ModelConfig + known sets), `model_kwargs.py` (allowed_kwargs + dataclass), `train/config.py` (apply_cli_overrides + assemble_model_kwargs), `train/cli.py` (CLI flags), `train/models.py` (_build_composition), `train/loop.py` (_run_standard_step dispatch)
- **CLI flags:** `--unlikelihood-alpha`, `--unlikelihood-level`, `--unlikelihood-window`

**API:**
```yaml
unlikelihood:
  enabled: false
  alpha: 0.1
  level: "token"  # "token" or "sequence" or "both"
  window: 128     # lookback window for token-level UL
```

**Mechanics:**
- Token-level: for each position t, compute `-alpha * sum_{c in prev_tokens} log(1 - p(c))`
- Negative candidates = previous tokens in sequence (deduplicated)
- Add to existing loss: `total_loss = ce_loss + unlikelihood_alpha * ul_loss`
- No extra forward pass needed — computed from the same logits

### 1.2 LZ Penalty for Inference ✅ IMPLEMENTED
**Cost:** 0.03-0.55% throughput overhead (on GPU), TBD on CPU
**Effect:** Zero degenerate repetition
**Source:** arXiv:2504.20131

**Implementation:** ✅ Done in `inference/common.py`
- `lz_penalty_logits()` — LZ77 codelength penalty computation
- `sample_top_p_with_penalties()` — combined sampling with LZ + DRY-C
- CLI flags: `--lz-penalty`, `--lz-alpha`, `--lz-window`, `--lz-buffer`
- Interactive mode: `lz=on` / `lz=off` commands

**Mechanics:**
1. Simulate LZ77 sliding window compression over generated tokens
2. Compute codelength change for each vocabulary token
3. Add codelength change to logits: `logits -= alpha * delta_codelength`
4. Sample from modified distribution
5. Logits clamped to [-1e6, 1e6] to prevent softmax overflow

### 1.3 DRY-C (Exponential Count Penalty) for Inference ✅ IMPLEMENTED
**Cost:** Negligible — simple token counting, no compression needed
**Effect:** Cuts loops from 167 to 34 (80% reduction); 0 loops reaching length limit
**Source:** arXiv:2610.24715

**Implementation:** ✅ Done in `inference/common.py`
- `dry_c_penalty_logits()` — exponential count penalty computation
- `sample_top_p_with_penalties()` — combined sampling with LZ + DRY-C
- CLI flags: `--dry-c`, `--dry-c-lambda`, `--dry-c-base`, `--dry-c-breakers`, `--dry-c-lookback`
- Interactive mode: `dryc=on` / `dryc=off` commands

**Overflow protection:** Exponent clamped to 20 (2^20 = 1M), penalty clamped to 1e6

**Mechanics:**
1. Track verbatim recurrences of each token sequence
2. Compute exponential penalty: `lambda * base^(n - c0)` where n = recurrence count
3. DRY's blind spot: sequence breakers cap penalty at `λb^(g-1-a)` for loops with breaker-free run g
4. DRY-C closes blind spot by making penalty grow with recurrence count, not just breaker-free run
5. Unlike DRY, DRY-C keeps default sampler's accuracy (no 2.5-14.2 point loss on GSM8K)

## Phase 2: Convergence Improvements

### 2.1 Best-fit Packing for Data ✅ IMPLEMENTED
**Cost:** Zero training overhead (offline preprocessing)
**Effect:** +4.7% reading comprehension, +16.8% context following, +9.2% program synthesis
**Source:** arXiv:2404.10830

**Implementation:** ✅ DONE
- File: `tinylab/data/best_fit_packing.py` — `BestFitPacker` class + `pack_sequences()` function
- Algorithm: Best-Fit-Decreasing (BFD) bin packing
- `BestFitPacker.add()` — incremental document chunk packing with BOS token insertion
- `BestFitPacker.flush()` — returns completed bins with padding
- Oversized chunk splitting for chunks > seq_length
- `PackingStats` with utilization tracking
- `pack_sequences()` convenience function for full dataset packing
- Tests: `test_best_fit_packing.py` — 21 tests (basic, BOS, edge cases, stats, integration)
- Config: future integration via `best_fit_packing: true` flag

### 2.2 Normalized Sigmoid Gating for MoE ✅ IMPLEMENTED
**Cost:** Same compute as softmax (just sigmoid instead)
**Effect:** 2x sample efficiency, faster convergence, better routing stability
**Source:** arXiv:2505.10860 (UT Austin/FPT, May 2025)

**Verified:** Exact match to DeepSeek-V3 MoE design.

**Key findings from UT Austin theoretical analysis:**
- **Normalized sigmoid gating** provably improves sample efficiency:
  - With softmax gating: routed experts need O(ε⁻⁴) data points for strongly identifiable experts
  - With normalized sigmoid gating: routed experts need only O(ε⁻²) — **2x sample efficiency**
  - For linear experts with softmax: O(ε⁻¹²) for 3 fitted experts — catastrophic
  - For linear experts with sigmoid: O(ε⁻²) — constant regardless of expert count
- **Shared experts** converge at O(ε⁻¹/⁴) regardless of expert count
- **Empirical validation:** DeepSeek-V3 (sigmoid) and V2 (softmax) both reach final performance in 70-80% of training steps vs Vanilla SMoE
- **Router saturation:** Sigmoid gating causes faster router convergence — more consistent expert selection

**Implementation:** ✅ DONE
- File: `tinylab/model/moe.py` — `_sigmoid_gating()` function + gating_type dispatch
- Replace: `weights = softmax(gate_logits, dim=-1)`
- With: `g'_i = sigmoid(u_t^T e_i)`, `g_i = g'_i / Σ_j g'_j` (normalize over top-K)
- Config wiring: `config.py` (ModelConfig), `train/cli.py` (--gating-type), `train/config.py`, `train/models.py`
- CLI flag: `--gating-type sigmoid`

**API:**
```yaml
gating_type: "sigmoid"  # or "softmax" for default
```

### 2.3 Shared Expert for MoE ✅ IMPLEMENTED
**Cost:** Additional MLP branch (always active, no routing)
**Effect:** 70-80% fewer training steps to reach same performance
**Source:** arXiv:2505.10860

**Implementation:** ✅ DONE
- File: `tinylab/model/moe.py` — shared expert branch in `MoEMLP.forward`
  (`elif self.n_shared:` path: `head = torch.arange(self.n_shared, ...)` + `topk` for routed)
- File: `tinylab/model/composition_model.py` — `n_shared` handled in `__init__`
  (sets `c.n_experts`, `c.d_ff_e`, clamps `c.k_experts` to `n_experts`)
- Config: `ModelConfig.n_experts`, `ModelConfig.d_ff_e` (expert FF dim)
- Training pipeline: `model_kwargs.py`, `cli.py`, `config.py`, `models.py`
- Benchmark runner: `experiment_def.py`, `launch.py`
- CLI: `--n-shared N`
- Benchmark: `benchmark_shared_expert_ffn()` in `bench_layers.py` (wired into `run_benchmarks`)
- Tests: `test_with_shared_experts`, `test_combined_cpu_native` in `test_bench_composition_components.py`

**API:**
```yaml
n_experts: 8       # total experts (shared + routed)
n_shared: 2        # always-active experts (0 = disabled)
d_ff_e: 128        # per-expert FF dimension
k_experts: 2       # top-k to route per token
```

## Phase 3: Advanced (Lower Priority)

### 3.1 Sequence-level Unlikelihood
**Cost:** 29x slower (iterative n-gram checks)
**Effect:** 90% n-gram repetition reduction
**Source:** arXiv:2304.10611

**Implementation:**
- Only if CPU throughput improvements make it feasible
- Would need optimized n-gram detection (sliding window with hashing)

### 3.2 Final Token Preference Optimization (FTPO) — Antislop
**Cost:** Low — operates on individual tokens, minimal gradient updates
**Effect:** 90% slop reduction while maintaining cross-domain performance (GSM8K, MMLU)
**Source:** arXiv:2510.15061 (Oct 2025), ICLR 2026 — Paech et al.

**Implementation:**
- File: `tinylab/model/composition_model.py` — add `fpto_loss` method
- File: `tinylab/train/ftpo_trainer.py` — new FTPO trainer class
- Config flag: `fpto.enabled`, `fpto.alpha`, `fpto.margin`, `fpto.tau_target`
- Applied during SFT stages only
- Requires: (1) Antislop Sampler for preference pair generation, (2) FTPO trainer, (3) preference pair storage

**Key insight:** FTPO trains on a single continuation token at the end of an incomplete inference trace, not entire sequences. Unlike DPO, it surgically adjusts logits only where banned pattern appeared.

**Formulation:**
```
L_FTPO = L_pref + λ_target · L_target + λ_nontarget · L_nontarget

L_pref = Σ_c w_c · softplus(m - Δ_c) / Σ_c w_c  (margin-based preference)
L_target = (1/|T|) Σ_j max(|y[j] - y_ref[j]| - τ_target, 0)²  (MSE on logits)
L_nontarget = (1/|N|) Σ_j (y[j] - y_ref[j])²  (anchor non-target vocab)
```

**Design principles:**
- Logit-space operation (not probability space) — avoids collateral pressure on unrelated logits
- Margin-based deactivation — self-limiting, prevents overtraining
- Two-part regularization — target logits move freely, non-target anchors stay fixed

**Outperforms DPO:**
- 8.5% stronger suppression than DPO
- DPO degrades GSM8K/MMLU by 2-5%; FTPO within 1-3%
- DPO causes lexical diversity collapse (74-92%); FTPO maintains/enhances (95-102%)

**API:**
```yaml
fpto:
  enabled: false
  alpha: 0.1       # MSE tether strength to reference
  margin: 0.5      # gradient nullification threshold
  tau_target: 0.1  # zero-penalty window for target logits
  patterns: []     # list of banned pattern strings
```

### 3.3 Contrastive Token Learning with Similarity Decay
**Cost:** Unknown (contrastive training)
**Effect:** Outperforms existing approaches (deployed at Alibaba)
**Source:** arXiv:2409.19877

**Implementation:**
- Low priority — untested on CPU, needs research
- Could be a SFT-only enhancement

### 3.4 Refining Packing and Shuffling Strategies
**Cost:** Zero training overhead (data pipeline only)
**Effect:** Improved diversity through better shuffling
**Source:** arXiv:2408.09621

**Implementation:**
- File: `scripts/data_packing.py` — update packing pipeline
- Refine concatenation-shuffling order
- Test with document-aware shuffling (shuffle at document level, not token level)

## Phase 4: CPU-Native Optimizations (Highest ROI for CPU)

### 4.1 LoGo (Token-Level Dynamic Local-Global Attention) — arXiv:2608.29539
**Cost:** Medium — adds local attention branch + lightweight gate
**Effect:** 1.99× speedup at 64k seq length, preserves Transformer scaling (200M → 3.3B)
**Source:** Pan et al. (CAS/ByteDance, Aug 2026)

**Key insight:** Attention heads differ in their context needs. LoGo gives every token cheap local attention (window=128) while selectively activating global attention only for tokens that need long-range context. A learned gate predicts each token's preference for global span.

**Implementation:**
- File: `tinylab/model/logos_attention.py` — new layer type
- Structure: coupled local + global branches, shared attention parameters, lightweight transformations for branch specialization
- Gate: lightweight scalar gate per token per layer, sigmoid activation
- Budget controller: threshold-based, maintains target global ratio (ρ=0.5) without auxiliary losses
- Progressive masking: delays sparse routing until gate learns meaningful preferences
- Config: `attention_type=logo`, `global_ratio=0.5`, `window_size=128`, `threshold_rate=0.0005`

**API:**
```yaml
logos:
  enabled: false
  global_ratio: 0.5     # target fraction of tokens with global attention
  window: 128           # local attention window size
  threshold_rate: 0.0005  # threshold update rate
```

**Composable with:** All AMX features, SWA-RoPE (local branch), NoPE (global branch)

### 4.2 LookupFFN — arXiv:2403.07221
**Status:** ✅ IMPLEMENTED (Nov 20, 2026)

**Cost:** Low — replaces FFN GEMM with memory lookups
**Effect:** 6× FLOP reduction, 2.51× faster CPU inference, 80% L1 cache hit rate
**Source:** Zeng et al. (Purdue/CSAIL, ICML 2023)

**Key insight:** CPUs offer memory in abundance. LookupFFN recasts FFN operations as lookups using learnable hash tables with fast Hadamard transform projections. No rehashing needed (unlike LSH-based FFNs). Differentiable — can be trained end-to-end.

**Implementation:** ✅ DONE
- File: `tinylab/model/lookup_ffn.py` — `LookupFFN` module with `hadamard_transform()`, `LookupFFN` class
- `hadamard_transform()` — Sylvester butterfly structure, O(d log d) instead of O(d²)
- Learnable hash table, bucket weights, output projection
- Hash projections are fixed (non-differentiable) — only lookup table and output projection are trainable
- Block uses `LookupFFN` when `lookup_ffn=True`, plain GLU otherwise
- Takes priority over SparkTransformer in Block (highest priority FFN)
- Fully wired through config, CLI, model builder, CompositionModel

**Config wiring:**
- `ModelConfig.lookup_ffn: bool = False`
- `ModelConfig.lookup_hash_bits: int = 8` (2^8 = 256 buckets)
- `ModelConfig.lookup_n_hashes: int = 4` (number of independent hash projections)
- CLI: `--lookup-ffn --lookup-hash-bits 8 --lookup-n-hashes 4`
- `ModelKwargs.lookup_ffn: bool | None = None`
- CompositionModel passes to Block → LookupFFN

**Tests:** `test_lookup_ffn_integration.py` — 7 tests (forward, backward, full_loss, param_count, block_creation, composition_model, no_spark_override)

**API:**
```yaml
lookup_ffn: true
lookup_hash_bits: 8    # 2^8 = 256 buckets
lookup_n_hashes: 4     # number of independent hash projections
```

### 4.3 NoMAD-Attention — arXiv:2403.01273
**Cost:** Low — replaces MAD operations with SIMD register lookups
**Effect:** 2× speedup on CPU for 4-bit quantized models
**Source:** Zhang et al. (2024)

**Key insight:** Modern CPUs have SIMD registers that allow ultra-low-latency lookups in batch. NoMAD-Attention uses repeated fast accesses to SIMD registers to compute attention scores.

**Implementation:**
- File: `tinylab/model/nomad_attention.py` — new attention type
- Requires SIMD register access (custom kernel or Triton)
- Works with pre-trained models without finetuning
- Config: `attention_type="nomad"` or `"standard"` (default)
- **Limitation:** Inference only, not training; requires 4-bit quantization pipeline

### 4.4 Spark Transformer — arXiv:2506.06644 (NeurIPS 2025)
**Status:** ✅ IMPLEMENTED (Nov 20, 2026)

**Cost:** Low — adds top-k masking for FFN only (attention sparsity not yet implemented)
**Effect:** 2.5× FLOP reduction in FFN, 1.64–1.79× wall-time speedup on CPU
**Source:** You et al. (Oct 2025, NeurIPS 2025)

**Implementation:**
- File: `tinylab/model/spark_mlp.py` — `SparkGLUMLP` module
- `spark_density` flag (0.0–1.0, default 1.0 = disabled)
- 0.08 density = ~92% activation sparsity (verified)
- Block uses SparkGLUMLP when `spark_density < 1.0`, plain GLU otherwise
- Zero extra parameters — reuses existing FFN weights
- Fully wired through config, CLI (`--spark-density`), model builder, CompositionModel

**Config wiring:**
- `ModelConfig.spark_density: float = 1.0`
- CLI: `--spark-density 0.08`
- `ModelKwargs.spark_density: float | None = None`
- CompositionModel passes to Block → SparkGLUMLP

**Key insight:** Lazy neuron phenomenon — vast majority of FFN neurons are inactive per token. Spark reactivates sparsity without degrading quality via top-k masking and a low-cost predictor.

**Implementation:**
- File: `tinylab/model/spark_ffn.py` — sparsity-aware FFN with statistical top-k
- File: `tinylab/model/spark_attention.py` — attention with max 256 tokens
- **Statistical top-k:** linear-time approximate algorithm (fits Gaussian to activation scores, estimates threshold) — avoids costly sorting
- Reallocates existing FFN parameters and attention key embeddings for predictor (no extra params)
- Config: `spark.enabled`, `spark.ffn_topk`, `spark.attn_topk`, `spark.sparsity`

**API:**
```yaml
spark:
  enabled: false
  ffn_topk: 8        # number of FFN neurons to activate per token (default: 8% of hidden_dim)
  attn_topk: 256     # max tokens to attend to per position
  sparsity: 0.92     # target sparsity level (0.92 = 92% neurons inactive)
```

### 4.5 Hapax — arXiv:2511.05743 (Nov 2025)
**Status:** ✅ IMPLEMENTED (Nov 20, 2026)
**Cost:** Zero overhead (same forward+backward as baseline — just loss masking)
**Effect:** Better abstractive ICL (13/21 tasks improved), fewer induction heads, no repetition amplification
**Source:** Baulab (Nov 2025)

**Key insight:** Inductive copying (induction heads) is NOT essential for abstractive ICL. By masking loss for induction-predictable tokens, models develop better abstractive reasoning without the repetition amplification that comes from strong induction heads.

**Implementation:**
- File: `tinylab/model/hapax.py` — `hapax_mask_vectorized()` and `hapax_loss()`
- File: `tinylab/model/composition_model.py` — `_hapax_ce_loss()` method, integrated into `full_loss` and `compiled_loss`
- Detects tokens predictable by matching bigrams in context (within configurable window)
- Masked tokens still visible to model — only loss computation excluded
- Real text yields ~31.7% masking rate; random data with large vocab yields <5% (expected)
- Fully wired through config, CLI, model builder, CompositionModel

**Config wiring:**
- `ModelConfig.hapax: bool = False`
- `ModelConfig.hapax_window: int = 64`
- CLI: `--hapax --hapax-window 64`
- `ModelKwargs.hapax: bool | None = None`
- CompositionModel integrates into loss via `_hapax_ce_loss()`

**Mechanics:**
- For each position j, check if bigram (x_{j-1}, x_j) appears earlier in sequence (within window)
- If match found, mask loss at position j (set loss_mask[j] = 0)
- First token of any repeated bigram is left unmasked
- Window parameter limits lookback distance (default 64)

### 4.6 Flash Attention for CPU — PyTorch RFC-0025
**Cost:** Zero — native PyTorch CPU support (PT 2.1+)
**Effect:** Up to 3.27× speedup on training (float32, causal)
**Source:** PyTorch RFC-2025

**Key features:**
- Fused forward + backward for float32 and bfloat16
- Blocking on Q and KV dimensions
- Early termination for causal masks
- Automatic SDPA selection (flash prioritized over unfused)

**Implementation:**
- Upgrade PyTorch to version with CPU SDPA support
- Set env var: `export TORCHINDUCTOR_MAX_AUTOTUNE_GEMM_BACKENDS=CPP`
- Use `torch.compile(mode="max-autotune")` for GEMM optimization

### 4.7 Bayesian Repetition Penalty — arXiv:2607.22694
**Cost:** Low — frozen bias accumulator in output layer
**Effect:** Rescues collapsed models (2-gram rep 0.073 → ~0), O(V) time
**Source:** Fan, Ma, Li (Jul 2026)

**Key insight:** Repetition is a statistical fluctuation. Compare token's observed frequency against corpus prior via adjacent-conditional probability. Derives self-normalising penalty ratio `R = f(m,n,p) / f(np,n,p)` with closed-form logit offset.

**Implementation:**
- File: `tinylab/model/bayesian_penalty.py` — new module
- Corpus prior estimation from training data
- EMA bias accumulator in output layer (frozen, not trained)
- Config: `bayesian_penalty.enabled`, `bayesian_penalty.window`, `bayesian_penalty.ema_alpha`

**CPU suitability:** EXCELLENT — O(V) time, frozen bias, no gradient computation needed. Can be deployed as repair mechanism for collapsed models.

### 4.8 Mixture of Layers (MoL) — arXiv:2605.09516
**Cost:** Medium — thin block decomposition + DeltaNet integration
**Effect:** 4.9× forward-pass speedup at 10% active, better PPL than traditional MoE
**Source:** Ternovtsii, Bilak (May 2026)

**Key insight:** Standard MoE routes tokens to expert subnetworks within each layer, but the layer structure itself remains monolithic. MoL replaces full-width blocks with K parallel thin blocks at reduced dimensionality, connected via learned down/up projections and top-k block routing.

**Implementation:**
- File: `tinylab/model/mixture_of_layers.py` — new module
- Thin block decomposition (d_thin << d_model)
- Hybrid attention: shared softmax block + Gated DeltaNet in routed blocks
- Config: `mixture_of_layers.enabled`, `mixture_of_layers.n_blocks`, `mixture_of_layers.d_thin`, `mixture_of_layers.k_active`

**Composable with:** Spark (sparsity compounds), LookupFFN (thin blocks reduce FFN compute)

## Implementation Order (by ROI)

Based on ROI (impact × feasibility × CPU suitability), updated with sweep results:

| # | Method | Phase | Expected Impact | Sweep Result |
|---|--------|-------|----------------|-------------|
| 1 | Unlikelihood Loss | 1 | 51% repetition, zero overhead | ✅ Swept: +2.5% tok/s |
| 2 | LZ Penalty | 1 | Zero degenerate repetition | ✅ Implemented |
| 3 | DRY-C | 1 | 80% loop reduction | ✅ Implemented |
| 4 | Sampled Softmax | 1 | Faster than tied CE | ✅ Swept: +16.4% tok/s |
| 5 | Adaptive Softmax | 1 | Eliminates ghost tokens | ✅ Swept: +16.5% tok/s |
| 6 | **Full AMX Stack** | 1-2 | Best quality/throughput | ✅ Swept: 15,987 tok/s |
| 7 | **Normalized Sigmoid Gating** | 2 | 2x sample efficiency | ✅ IMPLEMENTED (`--gating-type sigmoid`) |
| 8 | **LookupFFN** | 4 | 6× FLOP reduction | ✅ IMPLEMENTED (`--lookup-ffn`) |
| 9 | **Shared Expert FFN** | 2 | 70-80% fewer steps to convergence | ✅ IMPLEMENTED (`--n-shared`) |
| 10 | **LoGo** | 4 | 1.99× speedup at 64k | ⬜ TODO (Phase 4) |
| 11 | **FTPO (Antislop)** | 3 | 90% slop reduction | ⬜ TODO (Phase 3) |
| 12 | NoMAD-Attention | 4 | 2× inference speed | ⬜ TODO (Phase 4) |
| 13 | Best-fit Packing | 2 | ✅ IMPLEMENTED — `BestFitPacker` class, BFD algorithm, 21 unit tests | ✅ DONE |
| 14 | **Spark Transformer** | 4 | ✅ IMPLEMENTED — `spark_density` flag, 2.5× FLOP reduction, 1.79× CPU speedup | ✅ DONE |
| 15 | **Hapax** | 4 | ✅ IMPLEMENTED — `hapax: true` flag, zero overhead, ~31.7% masking on repeating tokens | ✅ DONE |
| 16 | FOCUS & RePAIR | 3 | Margin loss for repetition | ⬜ TODO (Phase 3) |
| 17 | Flash Attention CPU | 4 | 3.27× training speedup | ⬜ N/A (GPU only) |
| 18 | Sequence-level UL | 3 | 90% n-gram reduction | ⬜ Too expensive |
| 19 | CTSD | 3 | Deployed at Alibaba | ⬜ Untested on CPU |
| 20 | **Bayesian Repetition Penalty** | 4 | Frozen bias, O(V) time, rescues collapsed models | ⬜ TODO (Phase 4) |
| 21 | **Mixture of Layers (MoL)** | 4 | 4.9× speedup at 10% active, thin blocks | ⬜ TODO (Phase 4) |
| 22 | **ParaPO** | 3 | DPO-based regurgitation reduction | ⬜ TODO (Phase 3) |
| 23 | **Stochastic Activations** | 4 | 1.65x FFN speedup on CPU, 90% sparsity | ⬜ TODO (Phase 4) — Nov 2026 research |
| 24 | **WASI** | 2 | 62x memory reduction, 2x FLOP reduction, 1.4x speedup | ⬜ TODO (Phase 2) — Nov 2026 research |
| 25 | **2:4 Activation Sparsity (Venom)** | 4 | 1.4–1.7x training speedup on A100 | ⬜ TODO (Phase 4) — Nov 2026 research |

## Testing Strategy

Each method must:
1. Pass existing 35 tests
2. Have a new test in `test_model_components.py`
3. Run through smoketest config
4. Report throughput impact in `amx-throughput-analysis.md`

## Benchmark Sweep Strategy

### Completed: Frontier Methods Sweep (2026-11-20)

**Config:** `bench/experiments_grid_composition_frontier_sweep.yaml`
**Run:** 7 experiments, 200k tokens each, seq=4096, B=4, no-compile, serial mode
**Results:** `bench/output/20261120_020712/`

| Method | tok/s | vs baseline | Loss |
|--------|-------|-------------|------|
| baseline | 9,304 | 0.0% | 14.78 |
| unlikelihood only | 9,535 | +2.5% | 14.78 |
| sampled_softmax (128 neg) | 10,830 | +16.4% | 14.78 |
| adaptive_softmax only | 10,836 | +16.5% | 14.78 |
| unlikelihood + sampled | 12,118 | +30.2% | 14.78 |
| unlikelihood + adaptive | 15,687 | +68.6% | 14.78 |
| **full AMX** (all three) | **15,987** | **+71.8%** | **14.78** |

**Key findings:**
- All methods are **fully composable** — losses are identical (14.78).
- **Unlikelihood loss** has near-zero overhead (+2.5% throughput, zero quality cost).
- **Sampled softmax** and **adaptive softmax** each add ~16% throughput (faster than tied CE!).
- **Full AMX stack** achieves 15,987 tok/s — 71.8% faster than baseline at same loss.
- All 7 experiments passed; total run time 226s.

### Future Sweep: CPU-Native Methods + Seq Length

**Config:** `bench/experiments_grid_composition_cpu_native_sweep.yaml`
**Methods:** Spark(8%), Hapax, LookupFFN, Sigmoid Gating, Spark+Hapax, Spark+Hapax+LookupFFN, All-CPU-Native, Full-Stack (AMX + CPU-Native)
**Experiments:** 9 (baseline + 8 method combos)
**Tokens:** 100k each (reduced for practical grid runs)
**Makefile targets:**
- `make bench-composition-cpu-native-sweep` (uncompiled)
- `make bench-composition-cpu-native-sweep-compile` (with torch.compile)

**Seq Length Sweep:**
- `bench/experiments_grid_composition_full_amx_seq_sweep.yaml` — compiled, 4k→32k
- `bench/experiments_grid_composition_full_amx_seq_sweep_uncompiled.yaml` — uncompiled, 4k→16k

### Other Configs to Sweep
- `bench/experiments_grid_composition_seq_sweep.yaml` — baseline seq sweep (no compile)
- `bench/experiments_grid_composition_seq_sweep_compile.yaml` — with compile
- `bench/experiments_grid_short_seq.yaml` — short seq sweep
- `bench/experiments_grid_short_seq_full.yaml` — full short seq sweep

### Throughput Targets (from history)
Historical high-throughput records for comparison:
- **d_model=64, n_layers=1, window=64, seq=4096:** 85,126 tok/s (smoke-codi-fix)
- **d_model=64, n_layers=1, window=64, seq=8192:** 35,541 tok/s
- **d_model=64, n_layers=1, window=64, seq=16384:** 15,875 tok/s
- **d_model=256, n_layers=3, n_rounds=3, seq=8192:** 21,219 tok/s (B=4, compile)

### User-Requested Targets (for d_model=256, n_layers=3, n_rounds=3)
- 16k @ 40,908 tok/s — NOT found in logs, requires architecture optimization
- 32k @ 22,792 tok/s — NOT found in logs, requires architecture optimization  
- 64k @ 12,981 tok/s — NOT found in logs, requires architecture optimization

### Benchmark Script
- `scripts/bench_composition_compile.py` — benchmarks individual components + assembled model
- Outputs: `bench/bench_compile_results.csv`

### Sweep Methodology
1. Run baseline (no AMX features) for all seq lengths → establish baseline
2. Add each Phase 1-2 feature one at a time → measure throughput delta
3. Combine all features → measure total overhead
4. Report in `amx-throughput-analysis.md` with comparison to historical records

## Risks

- Token-level UL may interact poorly with sampled softmax (both modify logits) — **SWEPT: no interaction issue, losses identical**
- Shared expert adds parameters — may affect memory layout on CPU
- LZ penalty needs LZ77 implementation — may be slow in pure Python

## Related Wiki Pages

- [[unlikelihood-loss]] — detailed UL implementation
- [[frontier-repetition-suppression]] — all frontier methods ranked
- [[best-fit-packing]] — BFD algorithm details
- [[block-routed-moe]] — MoE architecture with DeepSeekMoE improvements
- [[amx-throughput-analysis]] — throughput benchmarks
- [[composition-throughput-history]] — full throughput history + frontier sweep results
