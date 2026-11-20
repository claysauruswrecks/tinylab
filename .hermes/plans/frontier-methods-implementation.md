# Frontier Methods Implementation Plan

## Goal

Implement frontier repetition suppression and training optimization methods that are better or complementary to the original AMX paper. All methods are optional and composable.

## Target: Better, Faster, Smarter than AMX on CPU

Current state: AMX recipe (sampled softmax + SFT) achieves 8-12k tok/s but has ghost tokens and degenerate repetition. We can do better.

## Phase 0: Source Review (COMPLETED)

All components verified against original papers:
- ✅ MoRRouter (arXiv:2507.10524) — core idea matched
- ✅ DeepLoop scaling (arXiv:2607.13491) — alpha/beta match
- ✅ Boundary operator (arXiv:2609.19107) — exact match
- ✅ Sampled softmax — implementation correct, proposal gap identified
- ✅ Adaptive softmax — factorized head correct, equal-size clusters (simplification)
- ✅ SWA — banded mask correct, document isolation via doc_ids
- ✅ RMSNorm (arXiv:1910.07467) — exact match via F.rms_norm
- ✅ RoPE (arXiv:2104.09864) — exact match
- ✅ NoPE (SWAN EMNLP 2025) — exact match, interleaved with SWA-RoPE for synergistic effect
- ✅ GLU/ReLU² (arXiv:2002.05202) — SwiGLU in Block, ReLU² in MoE for CPU throughput
- ✅ DeepSeekMoE (arXiv:2505.10860) — shared experts verified, normalized sigmoid gating NOT implemented

## Phase 1: Zero-Cost Improvements (High ROI)

### 1.1 Token-level Unlikelihood Loss
**Cost:** Zero (same backward pass as baseline)
**Effect:** 51% repetition reduction
**Source:** arXiv:2304.10611

**Implementation:**
- File: `tinylab/model/composition_model.py` — add `unlikelihood_loss` method
- File: `tinylab/train/loop.py` — integrate into loss computation
- Config flag: `unlikelihood.enabled`, `unlikelihood.alpha`, `unlikelihood.level`
- Apply during: SFT stages only (matches AMX recipe)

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
- Negative candidates = previous tokens in sequence (excluding current token)
- Add to existing loss: `total_loss = ce_loss + unlikelihood_loss`
- No extra forward pass needed — computed from the same logits

### 1.2 LZ Penalty for Inference
**Cost:** 0.03-0.55% throughput overhead (on GPU), TBD on CPU
**Effect:** Zero degenerate repetition
**Source:** arXiv:2504.20131

**Implementation:**
- File: `tinylab/model/inference.py` — add `lz_penalty` function
- Config flag: `lz_penalty.enabled`, `lz_penalty.alpha`, `lz_penalty.window`, `lz_penalty.buffer`
- Applied during generation (sampling), not training

**API:**
```yaml
lz_penalty:
  enabled: false
  alpha: 0.15
  window: 512
  buffer: 32
```

**Mechanics:**
1. Simulate LZ77 sliding window compression over generated tokens
2. Compute codelength change for each vocabulary token
3. Add codelength change to logits: `logits += alpha * delta_codelength`
4. Sample from modified distribution

## Phase 2: Convergence Improvements

### 2.1 Best-fit Packing for Data
**Cost:** Zero training overhead (offline preprocessing)
**Effect:** +4.7% reading comprehension, +16.8% context following, +9.2% program synthesis
**Source:** arXiv:2404.10830

**Implementation:**
- File: `scripts/best_fit_packing.py` — new preprocessing script
- Algorithm: Best-Fit-Decreasing (BFD) bin packing
- Input: raw documents
- Output: packed sequences with BOS tokens between documents
- Integration: data loading pipeline (not model training)

**Steps:**
1. Segment documents at context length
2. Sort chunks by size (decreasing)
3. Pack into bins of capacity = sequence_length
4. Add BOS tokens between documents within each bin
5. Verify with `doc_ids()` that SWA document isolation works

### 2.2 Normalized Sigmoid Gating for MoE
**Cost:** Same compute as softmax (just sigmoid instead)
**Effect:** Faster convergence, better routing stability
**Source:** arXiv:2505.10860

**Implementation:**
- File: `tinylab/model/moe.py` — update router
- Replace: `weights = softmax(gate_logits, dim=-1)`
- With: `weights = alpha * sigmoid(gate_logits)` (normalized)

**API:**
```yaml
moe:
  gate: "softmax"  # or "sigmoid" for normalized sigmoid
```

### 2.3 Shared Expert for MoE
**Cost:** Additional MLP branch (always active, no routing)
**Effect:** 70-80% fewer training steps to reach same performance
**Source:** arXiv:2505.10860

**Implementation:**
- File: `tinylab/model/moe.py` — add shared expert branch
- Structure: `output = shared_expert(x) + routed_experts(x)`
- Shared expert is always active (no routing decision)
- Captures common knowledge across all tokens

**API:**
```yaml
moe:
  shared_experts: 1  # number of shared experts (0 = disabled)
  routed_experts: 8  # number of routed experts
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
**Source:** arXiv:2510.15061 (Oct 2025)

**Implementation:**
- File: `tinylab/model/composition_model.py` — add `fpto_loss` method
- Config flag: `fpto.enabled`, `fpto.alpha`, `fpto.margin`
- Applied during SFT stages only
- Key insight: surgically adjusts logits only where banned pattern appeared
- Multi-part regularization prevents degradation (unlike DPO)

**API:**
```yaml
fpto:
  enabled: false
  alpha: 0.1       # MSE tether strength to reference
  margin: 0.5      # gradient nullification threshold
  patterns: []     # list of banned pattern strings
```

**Mechanics:**
1. Track inference traces for pattern occurrences
2. Compute MSE loss between current and reference logits only at pattern positions
3. Use gradient nullification when chosen tokens exceed margin
4. Multi-part regularization prevents distribution shift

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

## Implementation Order (by ROI)

1. **Token-level Unlikelihood** — zero cost, high quality gain
2. **FTPO (Antislop)** — low cost, 90% slop reduction, maintains eval scores
3. **LZ Penalty** — inference improvement, minimal cost
4. **Best-fit Packing** — offline preprocessing, quality gain
5. **Refined Packing/Shuffling** — data pipeline, zero training cost
6. **Normalized Sigmoid Gating** — convergence improvement
7. **Shared Expert** — convergence improvement, more code
8. **Sequence-level Unlikelihood** — too expensive for CPU (yet)
9. **CTSD** — untested on CPU

## Testing Strategy

Each method must:
1. Pass existing 35 tests
2. Have a new test in `test_model_components.py`
3. Run through smoketest config
4. Report throughput impact in `amx-throughput-analysis.md`

## Benchmark Sweep Strategy

After implementing all Phase 1-2 methods, run the full composition model benchmark sweep:

### Configs to Sweep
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

- Token-level UL may interact poorly with sampled softmax (both modify logits)
- Shared expert adds parameters — may affect memory layout on CPU
- LZ penalty needs LZ77 implementation — may be slow in pure Python

## Related Wiki Pages

- [[unlikelihood-loss]] — detailed UL implementation
- [[frontier-repetition-suppression]] — all frontier methods ranked
- [[best-fit-packing]] — BFD algorithm details
- [[block-routed-moe]] — MoE architecture with DeepSeekMoE improvements
- [[amx-throughput-analysis]] — throughput benchmarks
