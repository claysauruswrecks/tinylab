# Complete Component Benchmark Plan — Review

**Verdict: APPROVE WITH CHANGES**

The plan is well-structured and mostly correct. The inventory covers the vast majority of components, the methodology is sound, and the timeline is reasonable for a first pass. However, several corrections are needed before implementation to avoid wasted effort on non-existent components and to leverage existing bench scripts.

---

## 1. Component Inventory Verification

### 1.1 Verified Components (correct location, exist in codebase)

| # | Component | Plan File | Verified | Status |
|---|-----------|-----------|----------|--------|
| 1 | RMSNorm | mlp.py | ✅ | OK |
| 2 | ScalarRMSNorm | mlp.py | ✅ | OK |
| 3 | RoPE | rope.py | ✅ | OK (function `rope()`) |
| 4 | TiedReadoutMixin | mixin.py | ✅ | OK |
| 5 | SlidingWindowAttention (v0) | swa.py | ✅ | OK |
| 6 | BandedSlidingWindowAttention (v1) | v1/banded_swa.py | ✅ | OK |
| 7 | SpectralSWA | spectral_swa.py | ✅ | OK (class `_SpectralSWA`) |
| 8 | LinearAttention (v0) | lin_attn.py | ✅ | OK |
| 9 | VectorizedLinearAttention (v1) | v1/vectorized_lin.py | ✅ | OK |
| 10 | PoolAttention | lotus_model.py | ✅ | OK |
| 11 | _swa_attention helper | swa.py | ✅ | OK (standalone `def _swa_attention(...)`) |
| 12 | GLU-MLP | core.py Block | ✅ | OK (`self.g`, `self.u`, `self.d` in Block class) |
| 13 | BottleneckFFN | v1/bottleneck_ffn.py | ✅ | OK |
| 14 | CastedLinear | v1/bottleneck_ffn.py | ✅ | OK |
| 15 | MoEMLP | moe.py | ✅ | OK |
| 16 | _Gather | moe.py | ✅ | OK (`class _Gather(torch.autograd.Function)`) |
| 17 | QKNorm | v1/qk_norm.py | ✅ | OK |
| 19 | LoopBlock | loop_block.py | ✅ | OK |
| 20 | DepthSampler | depth_sampler.py | ✅ | OK |
| 21 | MoRRouter | mor_router.py | ✅ | OK |
| 22 | GRUCell | fast_simcot_model.py, hybrid_model.py | ✅ | OK (defined in both) |
| 23 | SlidingWindowCache | sliding_window_cache.py | ✅ | OK |
| 24 | FixedPointState | fprm_model.py | ✅ | OK |
| 26 | SpecRouterBlock | spec_router_model.py | ✅ | OK |
| 27 | ChainPoolBlock | chain_pool_model.py | ✅ | OK |
| 28 | BestBlock | best_block_model.py | ✅ | OK |
| 29 | UltraBlock | ultra_model.py | ✅ | OK |
| 30 | CompositionModel | composition_model.py | ✅ | OK |
| 31 | AdaptiveSoftmaxHead | adaptive_softmax.py | ✅ | OK |
| 34 | V2Model | core.py | ✅ | OK |
| 35 | HybridModel | core.py | ✅ | OK |
| 36 | SandwichModel | sandwich_model.py | ✅ | OK |
| 37 | CoconutModel | coconut_model.py | ✅ | OK |
| 38 | CodiModel | codi_model.py | ✅ | OK |
| 39 | SimCoTModel | simcot_model.py | ✅ | OK |
| 40 | LotusModel | lotus_model.py | ✅ | OK |
| 41 | RLTModel | rlt_model.py | ✅ | OK |
| 42 | FastSimCoTModel | fast_simcot_model.py | ✅ | OK |
| 43 | FastSimCoTV2Model | fast_simcot_v2_model.py | ✅ | OK |
| 44 | FPRMModel | fprm_model.py | ✅ | OK |
| 45 | BestBlockModel | best_block_model.py | ✅ | OK |
| 46 | ChainPoolModel | chain_pool_model.py | ✅ | OK |
| 47 | SpecRouterModel | spec_router_model.py | ✅ | OK |
| 48 | UltraModel | ultra_model.py | ✅ | OK |
| 50 | V1Model | v1/core.py | ✅ | OK |

### 1.2 Issues Found

#### FALSE POSITIVES / MISSING FROM CODEBASE

**#18 SpectralNorm — v1/spectral_norm.py: NOT FOUND as a class**
- The file `v1/spectral_norm.py` exists but contains **no class named `SpectralNorm`**.
- It exports two **functions**: `spectral_normed_linear()` and `apply_spectral_norm()`.
- **Fix:** Change component name to `spectral_normed_linear()` (function) or note that SpectralNorm is not a class but a utility function. The benchmark should measure the function output, not a class.

**#25 HybridReadout — hybrid_v3_model.py: DOES NOT EXIST**
- The file `hybrid_v3_model.py` contains classes `GRUReadout` and `HybridV3Model`.
- **There is no `HybridReadout` class.**
- **Fix:** The plan likely means `GRUReadout` (line: `class GRUReadout(nn.Module)`). Replace "HybridReadout" with "GRUReadout" in the inventory.

**#32 Sampled Softmax — core.py: NOT a class**
- There is no `SampledSoftmax` class.
- There IS a method `sampled_loss()` on the `Model` class in `core.py`.
- **Fix:** Rename to `sampled_loss()` and note it's a Model method, not a standalone component. Benchmark by instantiating a Model and calling the method.

**#33 Full Softmax — core.py: NOT a class**
- There is no `FullSoftmax` class.
- There IS a method `full_loss()` on the `Model` class in `core.py`.
- **Fix:** Rename to `full_loss()` and note it's a Model method. Benchmark by instantiating a Model and calling the method.

#### DUPLICATES

**CompositionModel listed twice:**
- #30 under Routing/Composition: "CompositionModel — composed attention (composition_model.py)"
- #49 under Model-Level Wrappers: "CompositionModel — composition model (composition_model.py)"
- **Fix:** Keep only one entry. Since CompositionModel is both a block class AND a model wrapper, merge into Model-Level Wrappers (#49) and remove from Routing/Composition, or rename the Routing entry to "CompositionBlock" if the distinction matters.

#### FALSE NEGATIVES (In codebase but NOT in the plan)

| Component | File | Notes |
|-----------|------|-------|
| `LinearAttentionBlock` | core.py | Standalone block class, different from `LinearAttention` (lin_attn.py) |
| `ModelMixin` | core.py | Mixin class for readout logic |
| `CodiAllSWAModel` | codi_allswa_model.py | Variant of Codi with all-SWA |
| `SimCoTAllSWAModel` | simcot_allswa_model.py | Variant of SimCoT with all-SWA |
| `SimV1Model` | simv1_model.py | SimCoT with v1 components |
| `AdaptiveSoftmaxModel` | adaptive_softmax.py | Model wrapper for AdaptiveSoftmaxHead |
| `HybridV2Model` | hybrid_v2_model.py | Hybrid variant v2 |
| `HybridV3Model` | hybrid_v3_model.py | Hybrid variant v3 (contains GRUReadout) |
| `V1Block` | v1/block.py | Single v1 block (not just V1Model) |
| `LinearAttention` (function) | linear_attention.py | Separate from `LinearAttention` class in lin_attn.py |

These are not critical omissions — the plan focuses on the primary implementations. However, if comprehensive coverage is desired, `HybridV2Model`, `HybridV3Model`, and `SimV1Model` are notable variants worth benchmarking.

---

## 2. Benchmark Methodology Verification

### 2.1 Proposed New Bench Scripts

| Script | Exists? | Recommendation |
|--------|---------|----------------|
| `bench_components.py` | ❌ | **CREATE** — but note that `component_benchmarks.py` and `four_axis_component.py` already exist and cover similar ground |
| `bench_compile.py` | ❌ | **CREATE** — no existing compile benchmark exists |
| `bench_seq_scaling.py` | ❌ | **CREATE** — no existing seq scaling benchmark exists |
| `bench_window_sweep.py` | ❌ | **CREATE** — no existing window sweep benchmark exists |

**Important:** Two existing scripts already partially cover Phase 2:
- `component_benchmarks.py` — benchmarks SWA, LinearAttention, GLU-MLP, RMSNorm, ScalarRMSNorm
- `four_axis_component.py` — benchmarks 11 components (BottleneckFFN, QKNorm, CastedLinear, VectorizedLinearAttention, BandedSlidingWindowAttention, SpectralNormedLinear, ScalarRMSNorm, PoolAttention, MoRRouter, LoopBlock, AdaptiveSoftmaxHead) with 4 axes

**Recommendation:** Instead of creating `bench_components.py` from scratch, extend or wrap these existing scripts. This saves significant time and ensures consistency with the established output format.

### 2.2 Directory Structure

- `bench/output/` directory: **EXISTS** ✅ (contains dated subdirectories and latest symlink)
- CSV output target: **OK** — will write to `bench/output/`

### 2.3 Latency Metrics

- Plan says: "forward latency mean/min/max/p95 over 100 iterations"
- **Verified consistent** with existing scripts:
  - `bench_layers.py`: uses 100 iterations, computes mean/min/max/p95 ✅
  - `bench_v1.py`: uses 100 iterations, computes mean/min/max/p95 ✅
  - `bench_all_families.py`: uses configurable steps (default 5 for full bench, 20 for measurement)

### 2.4 Throughput Formula

- Plan says: `tok/s = (batch_size × seq_len) / forward_ms × 1000`
- **Correction needed:** The formula has operator precedence issues. It should be:
  ```
  tok/s = (batch_size × seq_len) / (forward_ms / 1000)
  ```
  Or equivalently:
  ```
  tok/s = (batch_size × seq_len × 1000) / forward_ms
  ```
- The plan's written form `(batch_size × seq_len) / forward_ms × 1000` would compute as `((batch_size × seq_len) / forward_ms) × 1000`, which is correct IF forward_ms is in milliseconds. But it's ambiguous and easy to get wrong. Use the explicit parenthesized form.
- **Verified consistent** with `bench_all_families.py` line 194: `tok_s = round((batch_size * seq_len) / (fwd_ms / 1000), 1)`

### 2.5 MoEMLP n_experts Parameter

- Plan proposes: `n_experts=[8, 64, 256, 1024]`
- **MoEMLP does NOT accept n_experts as a constructor parameter.**
- MoEMLP's `__init__` signature: `def __init__(self, c: ModelConfig)` — it reads `n_experts` from the config: `self.E, self.k = c.n_experts, c.k_experts`
- **Fix:** To vary n_experts, create different `ModelConfig` instances with different `n_experts` values, then pass each to MoEMLP. The benchmark script should sweep config values, not constructor arguments.

### 2.6 PoolAttention

- Plan proposes: measuring PoolAttention at seq=[64, 128, 256, 512]
- **Verified:** `PoolAttention` class exists in `lotus_model.py` ✅
- It's a method/class within LotusModel — check if it can be instantiated standalone. In the codebase, it's used as `self.pool_attn` within LotusModel. It may need to be benchmarked through the full LotusModel wrapper.

### 2.7 FixedPointState

- Plan proposes: measuring FixedPointState convergence
- **Verified:** `FixedPointState` class exists in `fprm_model.py` ✅

---

## 3. Phase Feasibility Assessment

### Phase 0: Source Review — 1 hour
**Assessment: TOO CONSERVATIVE**
- The plan already completed this phase in the previous context window (20+ files read).
- For a junior SWE: 2 hours to thoroughly read and document all components.

### Phase 1: Build Harness — 4 hours
**Assessment: TOO AGGRESSIVE**
- 4 new scripts needed, but `component_benchmarks.py` and `four_axis_component.py` already exist.
- Realistic scope: adapt existing scripts + create 3 new ones (bench_compile, bench_seq_scaling, bench_window_sweep).
- **Recommended timeline: 6 hours** — existing scripts need to be studied and integrated, not built from scratch.

### Phase 2: Component Benchmarks — 8 hours
**Assessment: TOO AGGRESSIVE**
- 33 component types × multiple seq/window configs = easily 100+ individual bench runs.
- Each run requires: creating test inputs, running forward+backward, measuring latency.
- On CPU (which existing scripts use), some components may take seconds per run.
- **Recommended timeline: 12-16 hours** — especially with the MoEMLP n_experts sweep (4 expert sizes × 2 k_experts × 4 seq lengths = 32 runs for MoE alone).

### Phase 3: Model-Level Benchmarks — 4 hours
**Assessment: VERY AGGRESSIVE**
- 16 families × 6 seq lengths × 2 compile flags × 2 fwd/bwd = 384 bench runs.
- `bench_all_families.py` already covers this pattern, but the sweep is larger than its default (3 seq lengths vs 6).
- **Recommended timeline: 8-12 hours** — especially if GPU is available (faster) vs CPU.

### Phase 4: Analysis — 2 hours
**Assessment: REASONABLE**
- Reading CSVs and generating hypotheses. 2 hours is adequate for initial analysis.
- If the dataset is large (100+ rows), add 1 hour for data processing.

### Revised Total Timeline
| Phase | Original | Revised |
|-------|----------|---------|
| Phase 0 | 1h | 1-2h |
| Phase 1 | 4h | 6h |
| Phase 2 | 8h | 12-16h |
| Phase 3 | 4h | 8-12h |
| Phase 4 | 2h | 2-3h |
| **Total** | **19h** | **29-39h** |

---

## 4. Specific Component Corrections

### RMSNorm
- **Plan says:** in mlp.py ✅
- **Verified:** `class RMSNorm` exists in mlp.py ✅
- Note: The existing `bench_layers.py` already benchmarks RMSNorm — reuse it.

### ScalarRMSNorm
- **Plan says:** in mlp.py ✅
- **Verified:** `class ScalarRMSNorm` exists in mlp.py ✅

### TiedReadoutMixin
- **Plan says:** in mixin.py ✅
- **Verified:** `class TiedReadoutMixin` exists in mixin.py ✅

### _swa_attention helper
- **Plan says:** in swa.py ✅
- **Verified:** `def _swa_attention(q, k, v, mask, window)` exists as a standalone function in swa.py ✅

### CastedLinear
- **Plan says:** in v1/bottleneck_ffn.py ✅
- **Verified:** `class CastedLinear` exists in v1/bottleneck_ffn.py ✅
- Note: The existing `bench_v1.py` already benchmarks CastedLinear — reuse it.

### HybridReadout
- **Plan says:** in hybrid_v3_model.py ❌
- **Actual:** `class GRUReadout` exists in hybrid_v3_model.py. No `HybridReadout` class.
- **Fix:** Replace "HybridReadout" with "GRUReadout" everywhere in the plan.

### _Gather
- **Plan says:** in moe.py ✅
- **Verified:** `class _Gather(torch.autograd.Function)` exists in moe.py ✅

---

## 5. Methodology Corrections Needed

1. **tok/s formula:** Rewrite as `tok/s = (batch_size × seq_len × 1000) / forward_ms` to avoid ambiguity.

2. **MoEMLP n_experts:** Don't pass n_experts to the constructor. Create different ModelConfig instances:
   ```python
   for n_experts in [8, 64, 256, 1024]:
       cfg = ModelConfig(n_experts=n_experts, ...)
       model = MoEMLP(cfg)
   ```

3. **SpectralNorm:** Rename component to `spectral_normed_linear()` (function). Benchmark by calling the function with different input sizes.

4. **Sampled/Full Softmax:** Rename to `sampled_loss()` and `full_loss()`. Benchmark by creating a Model instance and calling these methods.

5. **HybridReadout:** Replace with `GRUReadout`.

6. **Reuse existing scripts:** Don't create `bench_components.py` from scratch. The existing `component_benchmarks.py` and `four_axis_component.py` already cover ~15 of the 33 component types. Extend them instead.

---

## 6. Bench Scripts to Reuse Instead of Recreate

| Existing Script | Covers | Recommendation |
|----------------|--------|----------------|
| `component_benchmarks.py` | SWA, LinearAttention, GLU-MLP, RMSNorm, ScalarRMSNorm | **REUSE** — extend to cover more components |
| `four_axis_component.py` | BottleneckFFN, QKNorm, CastedLinear, VectorizedLinearAttention, BandedSlidingWindowAttention, SpectralNormedLinear, ScalarRMSNorm, PoolAttention, MoRRouter, LoopBlock, AdaptiveSoftmaxHead | **REUSE** — this is the closest to what Phase 2 needs |
| `bench_layers.py` | SWA, LinearAttention, GLU-MLP, RMSNorm (detailed latency) | **REUSE** for primitive benchmarks |
| `bench_v1.py` | BandedSWA, VectorizedLIN, BottleneckFFN, CastedLinear (with equivalence tests) | **REUSE** for v1 components |
| `bench_all_families.py` | All 16 model families (4 axes) | **REUSE** for Phase 3 |

**Scripts to CREATE:**
- `bench_compile.py` — no existing equivalent
- `bench_seq_scaling.py` — no existing equivalent  
- `bench_window_sweep.py` — no existing equivalent
- `bench_components.py` — **SKIP** if four_axis_component.py is extended

---

## 7. Summary of Required Changes

### Critical (must fix before implementation)
1. Replace "HybridReadout" → "GRUReadout" (component #25)
2. Replace "SpectralNorm" → "spectral_normed_linear()" (component #18) — it's a function, not a class
3. Replace "Sampled Softmax" → "sampled_loss()" (component #32) — it's a Model method
4. Replace "Full Softmax" → "full_loss()" (component #33) — it's a Model method
5. Remove duplicate "CompositionModel" entry (#49 under Model-Level Wrappers, or rename)
6. MoEMLP n_experts sweep: use ModelConfig, not constructor parameter
7. Fix tok/s formula for clarity

### Recommended (save time)
8. Reuse `component_benchmarks.py` and `four_axis_component.py` instead of creating `bench_components.py` from scratch
9. Extend `bench_v1.py` for v1 component benchmarks instead of writing new scripts
10. Extend `bench_all_families.py` for Phase 3 instead of writing new scripts

### Timeline
11. Revise total from 19h to 29-39h (more realistic for thorough coverage)
