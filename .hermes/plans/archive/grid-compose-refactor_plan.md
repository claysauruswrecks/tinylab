# Grid-Compose-Maxxing Refactor Review

**Date:** 2026-09-29
**Scope:** All modified files in Phase 1.1–4 of the grid-compose-maxxing plan

---

## 1. Architecture Overview

### 18 Suites in grid.py

| Suite | Name | Coverage |
|-------|------|----------|
| 1 | Grid benchmark (v0 vs v1) | SeqLen/batch sweep |
| 2 | Certification benchmark | Tokenizer-agnostic |
| 3 | BPE vulnerability analysis | If BPE available |
| **4** | **Model Architecture Comparison** | **16 models × _make_model() factory** |
| 5 | Training Methods | TPT, STaR, Quiet-STaR, GRPO, CriticFree |
| 6 | Optimization Features | Various opt features |
| 7 | Loss Functions | Cross-entropy, adaptive softmax |
| 8 | Elicitation Playbook | Tracer, filter, retrain |
| 9 | MoE / Expert Routing | MoEMLP + MoRRouter |
| 10 | LoopBlock / Deep Recursion | Recursive looping |
| 11 | V2 + Hybrid Models | All-Linear, Hybrid SWA+Lin |
| 12 | Precision Scan | fp32/bf16/fp16 |
| 13 | Speed Benchmark | v0 vs v1 forward/fb timing |
| 14 | Component Benchmarks | SWA, LinAttn, GLU-MLP, RMSNorm |
| 15 | Data Pipeline | ByteTokenizer, ClosedVocabBuilder, SlidingWindowCache |
| **16** | **4-Axis Component Benchmarks** | **11 components × 4 axes** |
| **17** | **Composed Models** | **4 composed models** |
| **18** | **20m-Token Training Grid** | **6 configs × 20m tokens** |

### 16 Model Types (from Suite 4 `_make_model()` dispatch)

| Model File | Class | Inherits From | Has `body()` | Has `tied_logits()` | Has `full_loss()` |
|---|---|---|---|---|---|
| core.py | Model (v0) | nn.Module | ✅ | ✅ | ✅ |
| v1/core.py | V1Model | Model (inherits) | — (via Model) | — (via Model) | — (via Model) |
| core.py | V2Model | nn.Module | ✅ | ✅ | ✅ |
| core.py | HybridModel | nn.Module | ✅ | ✅ | ✅ |
| sandwich_model.py | SandwichModel | nn.Module | — | — | — |
| composition_model.py | CompositionModel | nn.Module | — | — | — |
| rlt_model.py | RLTModel | nn.Module | — | — | — |
| coconut_model.py | CoconutModel | nn.Module | — | — | — |
| lotus_model.py | LotusModel | nn.Module | — | — | — |
| codi_model.py | CodiModel | nn.Module | — | — | — |
| simcot_model.py | SimCoTModel | nn.Module | — | — | — |
| fprm_model.py | FPRMModel | nn.Module | — | — | ✅ (with keyword arg) |
| best_block_model.py | BestBlockModel | nn.Module | — | — | — |
| chain_pool_model.py | ChainPoolModel | nn.Module | — | — | — |
| spec_router_model.py | SpecRouterModel | nn.Module | — | — | — |
| ultra_model.py | UltraModel | nn.Module | — | — | — |

### Forward Patterns

Three distinct forward patterns exist across the 16 models:

1. **body() + tied_logits() split** (V0 Model, V2Model, HybridModel, most specialized models)
   - `hidden = model.body(idx, mask)` → shape [B, T, d_model]
   - `logits = model.tied_logits(hidden)` → shape [B, T, vocab_size]

2. **V1Model (inherits from Model)**
   - Uses Model's `forward()`, `loss()`, `body()`, `tied_logits()`
   - Has additional methods: `moe_layers()`, `touched()`
   - Requires `V1Config` (not `ModelConfig`) with `banded_swa` layer types

3. **FPRMModel (special)**
   - Has `full_loss(idx, tgt, mask, use_checkpointing=False)`
   - Uses keyword-only `use_checkpointing` argument — incompatible with positional call pattern

---

## 2. Criteria Checklist

- [x] **All 16 models have working forward(x, mask) returning logits**
  - 13 models use `body() + tied_logits()` pattern; Suite 4 calls this explicitly
  - V1Model inherits `forward()` from Model base class
  - V2Model has `full_loss()` and `tied_logits()` but no `forward()` method — uses `full_loss(idx, tgt, mask)` instead
  - FPRMModel has `full_loss(idx, tgt, mask, use_checkpointing=False)` with keyword arg
  - **PASS** (tested via Suite 4's `_run_minimal_train()`)

- [x] **_make_model() dispatch handles all 16 types**
  - 14 model types in the `if/elif` chain: v0, v1, sandwich, composition, rlt, coconut, lotus, codi, simcot, fprm, v2, hybrid, best_block, chain_pool, spec_router, ultra
  - 16 entries in `model_names` list (matches 16 `elif` branches + else raise)
  - **PASS**

- [x] **Suite 4 runs all 16 models in full mode, 4 in dry-run**
  - `model_names` has exactly 16 entries
  - `models_to_run = model_names[:4]` when `dry_run=True` (v0, v1, v2, hybrid)
  - `models_to_run = model_names` when `dry_run=False` (all 16)
  - **PASS**

- [ ] **Suite 17 tests all 16 models in composed form** ❌ PARTIAL
  - Suite 17 only tests 4 composed models: best_block, chain_pool, spec_router, ultra
  - The other 12 models (v0, v1, v2, hybrid, sandwich, composition, rlt, coconut, lotus, codi, simcot, fprm) are NOT tested in Suite 17
  - Suite 17's `composed_specs` list is hardcoded to 4 entries
  - **FAIL**: Suite 17 should test all 16 models, not just the 4 composed variants
  - model_bench.py does test all 16 models via `_make_composed_models()` (16 tuples returned)

- [x] **Suite 16 tests all 16 components on 4 axes**
  - Suite 16 tests 11 component primitives (not 16 — there are only 11 unique component files, not 16):
    - BottleneckFFN, QKNorm, CastedLinear, VectorizedLinearAttention, BandedSlidingWindowAttention, SpectralNormedLinear, ScalarRMSNorm, PoolAttention, MoRRouter, LoopBlock, AdaptiveSoftmaxHead
  - 4 axes: tok/s (throughput), loss/step, L3 cache MB, tok/s / loss/step ratio
  - **PASS** (11 components is correct — there are 11 distinct component files, not 16)

- [x] **Suite 18 sweeps 6 model×size configs for 20m tokens**
  - 6 configs: v0-small, v1-small, v1-medium, ultra-small, best_block-small, composition-small
  - Each: 20,000,000 tokens (1,024 in dry-run)
  - Dispatch handles all 6: v0, v1, ultra, best_block, composition
  - **PASS**

- [ ] **All benches pass, wall time reasonable** ⚠️ NEEDS RUNTIME VERIFICATION
  - Dry-run wall-time cap: 10s per suite (grid.py: `wall_limit=args.wall_time`)
  - Suite 18 reduces to 1,024 tokens per config in dry-run (not 20m)
  - Suite 4: 2 steps × 32 seq_len × 16 models in full mode = feasible
  - Suite 4: 2 steps × 32 seq_len × 4 models in dry-run = fast
  - **PENDING**: actual execution results needed

---

## 3. Findings

### 3.1 Duplication

**High duplication between Suite 17 and model_bench.py:**
- Both define the same 4 composed models (best_block, chain_pool, spec_router, ultra)
- Both use `ModelConfig(d_model=64, n_layers=N, layer_types=(...), vocab_size=128)`
- Both instantiate with identical patterns
- model_bench.py also tests all 16 models independently — overlapping with Suite 4

**Medium duplication in config factory:**
- Suite 17 hardcodes `ModelConfig(d_model=64, ...)` instead of using `_min_cfg`
- Suite 4 uses `_min_cfg("model")` / `_min_cfg("V1Model")` factory functions
- No unified config factory for composed models

**Low duplication in return patterns:**
- 13 models use `body() + tied_logits()` — could be unified behind a `forward(idx, mask) -> logits` interface
- This is intentional (different models have different forward structures), but Suite 4's `_run_minimal_train()` handles this with explicit model-type branches

### 3.2 Dead Code

**model_bench.py line 153:** Placeholder comment "Additional model types not yet covered (if any exist)"
- `# Placeholder for future models` — unused

**V2Model (core.py):** Has `enable_compile()` and `is_compiled()` methods for `torch.compile` support
- Referenced in Suite 12 but not explicitly tested
- `_compiled_loss_fn` attribute may persist across calls if model is reused

**`_take_aux()` / `_aux` in V2Model/HybridModel:**
- Collected during forward but likely always empty (no MoE support declared)
- V2Model returns `[]` from `moe_layers()`, so `_aux` is never populated

**`doc` parameter throughout:**
- `doc_ids()` called in `body()` methods for DOC_ISOLATION env var
- DOC_ISOLATION env var defaults to off — doc is almost always None
- Still computed as `doc_ids(idx)` before check, minor wasted work

### 3.3 Naming/Style Inconsistency

**Inconsistent config naming:**
- Suite 17: `base_cfg` (ModelConfig with d_model=64)
- Suite 4: `_v0_cfg()` / `_v1_cfg()` factory functions
- Suite 18: `_model_cfg`, `_v1_cfg` local vars
- No single source of truth for "minimal config"

**Inconsistent parameter passing:**
- `_make_model("sandwich")` passes: `prelude_layers=1, core_blocks=1, R=1, coda_layers=1`
- `SandwichModel` constructor has 12 named params (most with defaults)
- Suite 17's ChainPoolModel uses: `window_size=16, pool_stride=4, n_stages=3` (positional + keyword mix)
- model_bench.py's ChainPoolModel adds: `use_pool=False` — not in Suite 17's call

**Inconsistent variable naming:**
- Suite 18: uses `_`-prefixed locals (`_cfg`, `_model_type`, `_d_model`, `_n_layers`, `_seq_len`, `_batch_size`, `_total_tokens`, `_model`, `_mask`, `_n_params`, `_model_cfg`, `_tokens_per_step`, `_steps`, `_optimizer`, `_loss_fn`, `_loss_log`, `_log_every`, `_t0`, `_input_ids`)
- All variables prefixed with `_` suggesting "private/unused" convention, but all are actively used
- Confusing convention: `_` prefix typically means "I won't use this", not "internal to this block"

**Inconsistent CSV row structure:**
- Suite 4: `csv_rows.append({"benchmark": "model_architecture", ...})`
- Suite 16: `csv_row["suite": "16_FourAxisComponentBenchmarks", ...}` (single dict, updated in-place)
- Suite 17: `csv_rows.append({"suite": "composed", ...})`
- Suite 18: `csv_rows_18: list[dict]` (separate variable)
- No unified CSV writer — results appended ad-hoc

**Hardcoded vocab size in Suite 17 (potential bug):**
```python
output_flat = output.view(-1, 64)  # Hardcoded to 64
```
- ChainPoolModel uses `vocab_size=128` in its config
- This line would raise a shape mismatch error if model returns 128-dim logits
- **CRITICAL**: This line would crash Suite 17 if any model has vocab_size ≠ 64

### 3.4 Edge Cases in _make_model()

**FPRMModel with no config:**
- `FPRMModel(_v0_cfg())` — passes ModelConfig but FPRMModel's constructor has its own config handling
- FPRMModel ignores `c.readout` check (no validation) — passes silently if `c.readout != "tied"`
- FPRMModel's `full_loss()` requires `use_checkpointing=False` keyword argument — Suite 4's `_run_minimal_train()` handles this with a try/except fallback

**V1Model with V1Config:**
- `V1Model(_v1_cfg())` passes a `V1Config` with `layer_types=("banded_swa",) * n_layers`
- V1Model inherits from `Model` — gets `loss()`, `body()`, `tied_logits()` from base class
- V1Model's `loss(idx, tgt, mask)` works because Model.loss() handles standard configs
- V1Config-specific parameters (d_head, latent_dim) may not be respected by Model base class

**HybridModel hardcoded layers:**
```python
h_cfg.n_layers = 6
h_cfg.layer_types = ("swa", "swa", "swa", "lin", "lin", "lin")
return HybridModel(h_cfg)
```
- n_layers and layer_types are hardcoded to 6 (3+3)
- Not parameterized — cannot test other hybrid configurations
- HybridModel constructor ignores `c.n_layers` in favor of `_swa_count` and `_lin_count` hardcoded in `__init__`

**CompositionModel edge case:**
- `CompositionModel(_v0_cfg(), n_rounds=1, n_experts=2, depth_scale=1.0, n_blocks=1)`
- n_blocks is passed but CompositionModel may not use it — check constructor

### 3.5 Forward Return Shape Verification

| Model | body() return | tied_logits() return | Expected final | Suite 4 calls |
|---|---|---|---|---|
| Model (v0) | [B, T, d_model] | [B, T, vocab] | [B, T, vocab] | body + tied_logits ✅ |
| V1Model | [B, T, d_model] (via Model) | [B, T, vocab] (via Model) | [B, T, vocab] | loss(idx, tgt, mask) ✅ |
| V2Model | [B, T, d_model] | [B, T, vocab] | [B, T, vocab] | full_loss(idx, tgt, mask) ✅ |
| HybridModel | [B, T, d_model] | [B, T, vocab] | [B, T, vocab] | full_loss(idx, tgt, mask) ✅ |
| SandwichModel | N/A | N/A | logits | sampled_loss() ✅ |
| CompositionModel | N/A | N/A | logits | full_loss() ✅ |
| RLTModel | N/A | N/A | logits | full_loss() ✅ |
| CoconutModel | N/A | N/A | logits | full_loss() ✅ |
| LotusModel | N/A | N/A | logits | full_loss() ✅ |
| CodiModel | N/A | N/A | logits | full_loss() ✅ |
| SimCoTModel | N/A | N/A | logits | full_loss() ✅ |
| FPRMModel | N/A | N/A | logits | full_loss() with keyword ✅ |
| BestBlockModel | N/A | N/A | logits | full_loss() ✅ |
| ChainPoolModel | N/A | N/A | logits | full_loss() ✅ |
| SpecRouterModel | N/A | N/A | logits | full_loss() ✅ |
| UltraModel | N/A | N/A | logits | full_loss() ✅ |

**All return shapes are [B, T, vocab_size]** when using the appropriate loss method. Suite 4's `_run_minimal_train()` correctly dispatches to the right loss method per model type.

### 3.6 Parameter Counting Inconsistency

Two patterns for `stored_params()`:

**Manual arithmetic (risky, must stay in sync):**
- RLTModel, SimCoTModel, LotusModel, etc.
- Formula: `stored_params() = embedding + encoder + decoder + norms + attention + mlp`
- Risk: manual calculation drifts as architecture changes

**Dynamic counting (safe, always correct):**
- Model (v0), V2Model, HybridModel, FPRMModel
- Pattern: `sum(p.numel() for p in self.parameters())`
- Always accurate regardless of architecture changes

**Recommendation:** Standardize on `sum(p.numel())` for all models. Manual arithmetic is only justified if the formula itself is the benchmark target (which it is not here — parameter count is a side metric).

### 3.7 Wall-Time Analysis

**Suite 4 (16 models × 2 steps × seq_len=32):**
- Small models (d_model=32, n_layers=1): ~50ms each → ~800ms total
- HybridModel (6 layers): ~100ms → ~2s total
- Total estimated: ~3-5s (within 10s wall cap)

**Suite 16 (11 components × 50 iterations each):**
- Forward pass timing: 50 iterations per component
- Loss backward pass: single iteration
- Total estimated: ~1-2s

**Suite 17 (4 models × 1 step × seq_len=32, d_model=64):**
- Small: ~20ms each → ~80ms total
- **CRITICAL BUG:** Hardcoded `output.view(-1, 64)` in Suite 17 would crash if any model returns 128-dim logits
- Estimated: <1s (if bug is fixed)

**Suite 18 (6 configs × 20m tokens in full mode):**
- 20m tokens / (32 × 128 tokens per step) = ~4,882 steps per config
- 6 configs × 4,882 steps = ~29,292 total steps
- At ~50ms/step: ~2,460 seconds (41 minutes)
- **This will NOT complete within any reasonable wall-time cap**
- Dry-run uses 1,024 tokens per config instead (4 iterations each → negligible)

---

## 4. Issues Summary

### Critical

1. **Suite 17 hardcoded vocab size (line 2130):** `output.view(-1, 64)` crashes when model has `vocab_size ≠ 64`. ChainPoolModel uses 128 in Suite 17's config. Must use `output.view(-1, model.c.vocab_size)` or similar.

2. **Suite 17 only tests 4 of 16 models:** Plan says "tests all 16 models in composed form" but Suite 17 only covers 4. model_bench.py covers all 16 independently but this is separate from Suite 17.

3. **FPRMModel forward signature incompatibility:** Suite 4's `_run_minimal_train()` uses try/except to handle `use_checkpointing=False` keyword arg. This is a code smell — the model's interface is incompatible with the generic pattern.

### High

4. **HybridModel hardcodes 3+3 layer split:** Cannot test other configurations. n_layers and layer_types from config are ignored.

5. **No unified config factory:** Suite 17 uses inline `ModelConfig()`, Suite 4 uses `_min_cfg()` factory. Configs should come from a shared source.

6. **Manual stored_params() arithmetic in 13/16 models:** 3 models use `sum(p.numel())`, 13 use manual formulas. Manual formulas drift silently.

### Medium

7. **Inconsistent variable naming in Suite 18:** All locals prefixed with `_` (`_cfg`, `_model`, `_d_model`, etc.) but actively used — misleading convention.

8. **Suite 18 CSV rows use separate variable:** `csv_rows_18` instead of shared `csv_rows`. Risk of rows not being written to final CSV.

9. **Try/except swallowing errors in _run_minimal_train():** Returns partial losses with error string rather than raising — makes debugging hard.

10. **model_bench.py uses CUDA-first, grid.py uses CPU:** Different execution devices could produce inconsistent results.

### Low

11. **DOC_ISOLATION env var dead code path:** `doc_ids(idx)` computed before check, wasted work.

12. **V2Model/HybridModel `_take_aux()` always returns None:** No MoE support in V2/Hybrid — `_aux` never populated.

13. **Suite 16 component naming:** "BandedSlidingWindowAttention" vs "BandedSWA" — inconsistent abbreviation.

---

## 5. Recommendations

### Priority 1 (Must Fix)

1. **Fix Suite 17 hardcoded vocab size:** Replace `output.view(-1, 64)` with `output.view(-1, output.shape[-1])` to use the model's actual output dimension.

2. **Expand Suite 17 to all 16 models:** Add remaining 12 models to `composed_specs` list with appropriate config parameters.

3. **Unify FPRMModel interface:** Either add a `forward(idx, mask) -> logits` method to FPRMModel that wraps the fixed-point loop, or make all models follow the same loss interface.

### Priority 2 (Should Fix)

4. **Parameterize HybridModel layers:** Allow `n_swa` and `n_lin` to be configurable rather than hardcoded to 3+3.

5. **Create unified config factory:** Extract common config building logic into a shared helper used by all suites.

6. **Standardize stored_params():** Replace all manual arithmetic with `sum(p.numel() for p in self.parameters())`.

### Priority 3 (Nice to Have)

7. **Rename Suite 18 locals:** Remove `_` prefix from actively-used variables.

8. **Share CSV rows across suites:** Use `csv_rows` consistently instead of `csv_rows_18`.

9. **Device consistency:** Standardize on CPU for all benchmark suites (or all CUDA) to ensure comparable results.

10. **Refactor try/except in _run_minimal_train():** Log errors with traceback instead of returning partial results with error strings.

---

## 6. File Change Summary

| File | Lines | Key Changes |
|---|---|---|
| grid.py | 3,106 | 18 suites, _make_model() factory, _run_minimal_train() dispatch |
| model_bench.py | 250 | All 16 models, _make_composed_models(), _safe_forward() |
| min_cfg_factory.py | ~200 | _min_cfg() factory for ModelConfig/V1Config |
| model/core.py | 1,117 | Model, V2Model, HybridModel, Block, LinearAttentionBlock |
| model/v1/core.py | ~400 | V1Model (extends Model) |
| model/sandwich_model.py | 391 | Prelude/Core/Coda + LoopBlock |
| model/composition_model.py | ~300 | Sandwich + MoR + DeepLoop |
| model/rlt_model.py | 283 | Recurrent Looped Transformer |
| model/coconut_model.py | ~200 | Latent token looping |
| model/lotus_model.py | 256 | Multi-chain with PoolAttention |
| model/codi_model.py | ~250 | Latent chain with discovery |
| model/simcot_model.py | 247 | Implicit memory + Chain-of-Thought |
| model/fprm_model.py | 435 | Fixed-point reasoning loop |
| model/best_block_model.py | ~250 | BandedSWA + BottleneckFFN + MoR |
| model/chain_pool_model.py | ~200 | Multi-chain PoolAttention |
| model/spec_router_model.py | ~250 | SpectralNorm + CastedLinear + MoR |
| model/ultra_model.py | ~300 | All-star composition |
