# Benchmark Suite Restructuring & Pareto Score Naming

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Consolidate benchmark suite, rename scoring system, add missing suites, add parallel support.

**Architecture:** Two layers — CLI benchmarks (standalone scripts in `bench/suites/`) and Unified Runner (23 suites in `catalog.SUITES`). The runner has 5 functional tiers:
- **Tier 1 (Smoke):** Quick forward/backward validation
- **Tier 2 (Regression):** Component correctness and latency
- **Tier 3a (Context Scaling):** `seq_len_scaling` suite — inference throughput vs input sequence length (256–4096 tokens)
- **Tier 3b (Context Extension):** `context_window_extension` suite — YaRN RoPE, NoPEAttention, rope_window overhead
- **Tier 4 (Comprehensive):** Full suite run
- **Tier 5 (Training Grid):** train_all.py — 227 experiment configurations

Issues to fix:
1. **Heavy CLI/runner overlap:** 7 CLI suites exist; all 7 are unique (verified)
2. **Correctness contamination:** 4 suites in runner are actually correctness tests
3. **Suite 20 & Suite 4 overlap:** Both test model families/variants
4. **Suite 18 vs train_all:** Suite 18 is a mini version of train_all.py
5. **Missing context suites:** No seq_len scaling, no context window extension suite
6. **Component gap:** 6 of 18 catalog components missing from four_axis_component bench
7. **No parallel support:** train_all and bench-all are serial-only
8. **Naming chaos:** "4-axis", "5-axis", "6-axis", "n-axis", "composite score" — all need to be `pareto_score`
9. **2-axis needs rename:** "composite_score" → `toksec_harmonic_mean` for early stopping use

**Redundancy audit (2.2) — verified before removing:**

| CLI Suite | What it measures | Truly redundant? | Decision |
|-----------|-----------------|-----------------|----------|
| `bench_layers` | ~20 components + full model fwd/bwd, seq_lens [64–512] | PARTIAL overlap with Suite 24 + Suite 14 | KEEP — adds full model fwd/bwd + seq_len sweep that Suite 24 does not cover |
| `bench_speed` | V0 vs V1 full model fwd+back with training data + loss | PARTIAL overlap with Suite 13 | KEEP — Suite 13 is pure timing, bench_speed includes training loop + loss |
| `bench_v1` | v1 component latency at seq_lens [64–512] + v1-vs-v0 float equivalence | PARTIAL overlap with Suite 24 | KEEP — adds v1-vs-v0 float equivalence check that Suite 24 does not cover |
| `bench_v1_model` | V1Model vs v0 full fwd/back at seq_lens + smoke tests | PARTIAL overlap with Suite 4 | KEEP — adds seq_len sweep + detailed smoke tests that Suite 4 does not cover |
| `bench_v1_tokenizers` | Loads existing checkpoints, compares BPE vs Unicode metadata | NOT redundant — unique functionality | KEEP — no runner suite does this |
| `model_bench` | 16 model types (v0, v1, coconut, codi, fprm, lotus, rlt, sandwich, etc.) | FULL overlap with Suite 17? | VERIFY — Suite 17 tests only 4 composed models (BestBlock, ChainPool, SpecRouter, Ultra), model_bench tests 16 types including v0/v1/coconut/codi/fprm/lotus/rlt/sandwich — NOT redundant |
| `model_variants` | V0 vs V1 serial training, W&B logging, single-core pinned | PARTIAL overlap with Suite 20 | KEEP — Suite 20 does component-level 4-axis metrics, model_variants does full training with W&B |

**Summary for 2.2:** NO CLI suite is fully redundant. All 7 should be kept. Only the `bench_v1_tokenizers` SuiteSpec should potentially be moved from `kind="cli"` to `kind="runner"` if it should be included in the runner.

**Component gap (2.7) — verified against catalog:**

four_axis_component tests 11 of 18 catalog components:
- COVERED (11): swa_block (via SlidingWindowAttention), bottleneck_ffn, qk_norm, casted_linear, vectorized_linear_attention, banded_swa, spectral_normed_linear, scalar_rmsnorm, pool_attention, mor_router, loop_block, adaptive_softmax_head
- MISSING (6): glu_mlp, linear_attention_block, moe_mlp, nope_attention, rmsnorm, yarn_rope

**Tech Stack:** Python 3, no new dependencies.

**Status:** Phase 1 COMPLETE (commit `1567346475824844861`). Phase 2 COMPLETE (commit `b2a2ce3`). Phase 3 COMPLETE. All phases done.

**Plan slug:** `2026-11-03_160000-benchmark-restructure`

**Repo root:** `/Users/couchetard/openagent-workspace/private/littlemachines`

**Code root:** `/Users/couchetard/openagent-workspace/private/littlemachines/m2r`

**Parent plan:** None.

---

## Execution tracking

| Phase | Status | Commit |
|-------|--------|--------|
| 0 Plan review | pending | |
| 1.1 Rename score.py functions | pending | |
| 1.2 Rename loop.py variables and logs | pending | |
| 1.3 Rename select_fastest.py imports | pending | |
| 1.4 Rename Makefile description | pending | |
| 1.5 Rename four_axis_component.py | pending | |
| 1.6 Rename suite_results.py | pending | |
| 1.7 Rename model_variants_bench.py | pending | |
| 1.8 Rename grid.py report | pending | |
| 1.9 Fix wiki naming | pending | |
| 1.10 Fix whitepaper naming | pending | |
| 2.1 Move correctness suites out of runner | pending | |
| 2.2 Keep all CLI suites (none truly redundant) | pending | |
| 2.3 Merge Suite 20 into Suite 4 | pending | |
| 2.4 Merge Suite 18 into train_all.py | pending | |
| 2.5 Add Tier 3a seq_len scaling suite | pending | |
| 2.6 Add Tier 3b context window extension suite | pending | |
| 2.7 Close component gap | pending | |
| 2.8 Add parallel workers to train_all.py | pending | |
| 2.9 Add parallel workers to bench-all | pending | |
| 2.10 Update wiki evaluation methodology | pending | |
| 3.1 Verify no remaining old names | pending | |
| 3.2 Verify Python imports | pending | |
| Handoff | pending | |

Update this table after every parent verify+commit. Do not skip rows.

---

## Phase 1: Pareto Score & Axis Naming (Tasks 1.1–1.10)

> **Scope:** All 402 "axis/axes" references reviewed. ~310 in scope for renaming, ~53 out of scope (KEEP).
> **Out of scope (KEEP):** Tensor axis ("chunk axis", "last axis", "contraction axis"), architectural recurrence axes ("time-looping axis", "depth-looping"), grid parameter axes (`FAMILY_AXES`, `AXES`, `_yaml_key(axis)`), domain axis ("OOD axis", "length axis").

### Task 1.1: Rename functions in score.py

**Objective:** Rename scoring functions. No backwards compatibility.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/bench/utils/score.py`

**Changes:**

1. Rename `five_axis_score` → `pareto_score` (line 165)
2. Update docstring to describe 6-axis Pareto geometric mean
3. Rename `composite_score` → `toksec_harmonic_mean` (the 2-axis harmonic mean)
4. Update docstring: "Legacy 2-axis composite score" → "2-axis throughput harmonic mean (tok/s × infer_tok/s). Used for early stopping."
5. Rename internal variable `_composite` → `_toksec` in `toksec_harmonic_mean`
6. Rename `_AXIS_RANGES` → `_PARETO_AXES`
7. Rename `_log_normalize(value, axis_name)` → `_log_normalize_pareto(value, axis_name)`
8. Rename `_six_axis_score` → `_pareto_score` (internal function, line 73)
9. Module docstring: "6-axis Pareto scoring system" → "Pareto scoring system"
10. Internal comments: "axes" → "scoring dimensions"

**Code (line 147-164, toksec_harmonic_mean):**
```python
def toksec_harmonic_mean(e: Union[GridMetricRow, dict]) -> float:
    """2-axis throughput harmonic mean (tok/s × infer_tok/s).
    
    Used for early stopping — measures training + inference speed balance.
    Not the Pareto score. The Pareto score is 6-axis and used for model selection.
    
    Returns:
        Harmonic mean of training and inference throughput (tok/s).
    """
    train_tok_s = float(e.get("throughput_tok_s", 0))
    infer_tok_s = float(e.get("inference_tok_s", 0))
    if train_tok_s > 0 and infer_tok_s > 0:
        return 2.0 * train_tok_s * infer_tok_s / (train_tok_s + infer_tok_s)
    return 0.0
```

**Code (line 165, pareto_score):**
```python
def pareto_score(e: Union[GridMetricRow, dict]) -> float:
    """6-axis Pareto composite score (geometric mean).
    
    Score = geometric mean of 6 log-normalized axes:
        1. Training throughput (tok/s)
        2. Inference throughput (tok/s)
        3. 1 / train_loss
        4. 1 / l3_mb
        5. 1 / params
        6. 1 / tps_lps
    
    Uses training loss (not validation loss) for collapse detection.
    A 90% penalty is applied if training loss > 15 (collapsed models).
    
    Args:
        e: GridMetricRow or dict with metric fields.
    
    Returns:
        Score in [0.0, 1.0]. Higher is better.
    """
    return _six_axis_score(e)
```

**Module docstring:**
```
Implements the Pareto scoring system:
    pareto = (train_tok_s x infer_tok_s x (1/train_loss) x (1/l3_mb) x (1/params) x (1/tps_lps)) ^ (1/6)

And the 2-axis throughput harmonic mean:
    toksec = 2 * train_tok_s * infer_tok_s / (train_tok_s + infer_tok_s)
```

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines/m2r && python -c "
import ast
with open('bench/utils/score.py') as f:
    tree = ast.parse(f.read())
print('score.py parses OK')
"
```
Expected: `score.py parses OK`

---

### Task 1.2: Rename in loop.py

**Objective:** Rename `_five_axis` / `_six_axis` variables to `_pareto_score`. Update log messages. Rename "4-axis metrics" → "component metrics".

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/train/loop.py` (~lines 1053-1090)

**Changes:**
1. `_five_axis` → `_pareto_score`
2. `_six_axis` → `_pareto_score`
3. Import `_six_axis_score` → `_pareto_score`
4. W&B log key `"six_axis_score"` → `"pareto_score"`
5. W&B log key `"composite_score"` → `"toksec_harmonic_mean"` (if present)
6. Print message: `"6-axis score"` → `"Pareto score"`
7. Comment: "6-axis Pareto score" → "Pareto composite score"
8. Comment: "4-axis metrics" → "component metrics"
9. Comment: "5-axis scoring" → "Pareto scoring"
10. Update fallback: "legacy 2-axis harmonic mean" → "2-axis tok/sec harmonic mean"

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines/m2r && python -c "
import ast
with open('train/loop.py') as f:
    tree = ast.parse(f.read())
print('loop.py parses OK')
"
```
Expected: `loop.py parses OK`

---

### Task 1.3: Rename in select_fastest.py

**Objective:** Update all references from `five_axis_score` / `composite_score` to new names.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/bench/select_fastest.py`

**Changes (all occurrences):**
- Import: `from .utils.score import five_axis_score` → `from .utils.score import pareto_score`
- Import: `from .utils.score import composite_score` → `from .utils.score import toksec_harmonic_mean`
- Parameter: `use_5_axis: bool = True` → `use_pareto: bool = True`
- Docstring: remove "5-axis" references
- Label: `"5-axis Pareto"` → `"Pareto (6-axis)"`
- All function calls: `five_axis_score(e)` → `pareto_score(e)`
- All function calls: `composite_score(e)` → `toksec_harmonic_mean(e)`
- Print message: `"by 5-axis Pareto score"` → `"by Pareto score (6-axis)"`

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines/m2r && python -c "
import ast
with open('bench/select_fastest.py') as f:
    tree = ast.parse(f.read())
print('select_fastest.py parses OK')
"
```
Expected: `select_fastest.py parses OK`

---

### Task 1.4: Rename in Makefile

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/Makefile` (line 450)

**Before:**
```
@echo "Composite score = throughput_tok_s x inference_tok_s / (throughput_tok_s + inference_tok_s)"
```

**After:**
```
@echo "Pareto score = 6-axis geometric mean: train_tok_s, infer_tok_s, 1/loss, 1/L3, 1/params, 1/tps_lps (log-normalized)"
```

---

### Task 1.5: Rename in four_axis_component.py

**Objective:** Clarify that "4-axis" refers to Suite 16 component metrics (tok/s, loss, L3, tps/lps), NOT the Pareto score. Rename suite name.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/bench/suites/four_axis_component.py`

**Changes:**
1. Docstring: add note "This is NOT the Pareto composite score. The Pareto score is a 6-axis geometric mean computed per-model in train/loop.py."
2. Description: "4-Axis component benchmarks" → "Component benchmarks: 11 components measured on 4 metrics"
3. Comment: "4-Axis Metrics" → "Component Metrics (4 axes)"

---

### Task 1.6: Rename in suite_results.py

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/bench/suites/suite_results.py`

**Changes:**
1. Class: `FourAxisComponentResult` → `ComponentBenchResult`
2. Fields: `axis_tok_s` → `component_tok_s`, `axis_loss_step` → `component_loss_step`, `axis_l3_cache_mb` → `component_l3_cache_mb`, `axis_tps_lps` → `component_tps_lps`
3. Update import in `four_axis_component.py` to match
4. Update return statement in `four_axis_component.py` to match

---

### Task 1.7: Rename in model_variants_bench.py

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/bench/suites/model_variants_bench.py`

**Changes:**
1. Docstring: "Tests 15 model families at small dims for 4-axis component metrics" → "Tests 15 model families at small dims for component metrics"
2. Function docstring: "Run 4-axis model variant benchmarks" → "Run model variant benchmarks"
3. Update import of `FourAxisComponentResult` → `ComponentBenchResult`
4. Inline comments: "Axis 1:", "Axis 2:", etc. → "Metric 1:", "Metric 2:", etc.

---

### Task 1.8: Rename in grid.py

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/bench/runners/grid.py`

**Changes:**
1. Report header: "Suite 16: 4-Axis Component Benchmarks" → "Suite 16: Component Benchmarks"
2. Suite list: "16. 4-Axis Component Benchmarks" → "16. Component Benchmarks (Suite 16)"
3. Report files: `m2r/bench/grid_bench_report.md` and `m2r/bench/runners/grid_bench_report.md` — "4-Axis Component" → "Component Bench"

---

### Task 1.9: Fix wiki naming

**Files to modify (12 files):**

1. `wiki/concepts/attention-architecture-comparison.md` — rename `_five_axis` → `_pareto_score`, add 6-axis Pareto section
2. `wiki/concepts/m2r-launch-system.md` — "composite score" → "6-axis Pareto composite score"
3. `wiki/concepts/m2r-grid-search-analysis.md` — clarify 2-axis toksec vs 6-axis Pareto
4. `wiki/concepts/4-axis-bench-compose-maxxing.md` — rename to "Component Benchmarks & Compose Maxxing", update all "4-axis" → "component"
5. `wiki/concepts/architecture-search-methodology.md` — "4-axis metrics" → "component metrics"
6. `wiki/concepts/grid-bench-suites.md` — "4-Axis Components" → "Component Benchmarks"
7. `wiki/concepts/grid-bench-overview.md` — "4-Axis Component Benchmarks" → "Component Benchmarks"
8. `wiki/index.md` — update wiki index entries
9. `wiki/log.md` — "4-axis metrics" → "component metrics", "5-axis scoring" → "Pareto scoring"
10. `wiki/analysis/5-axis-analysis-2026-10-21.md` — rename to `pareto-analysis-2026-10-21.md`
11. `wiki/concepts/m2r-5-axis-scoring.md` — rename to `m2r-pareto-scoring.md`
12. `wiki/concepts/fastsimcot-collapse-experiment-suite.md` — "5-Axis Score" → "Pareto Score"
13. `wiki/references/component-suite-mapping.md` — "4-Axis Metrics" → "Component Metrics"
14. `wiki/concepts/four-axis-benchmarking.md` — rename to "component-benchmarking.md"

---

### Task 1.10: Fix whitepaper and other docs naming

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/docs/whitepaper_fastsimcot.md`
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/INFERENCE_BENCHMARK.md`
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/component_suite_mapping.md`

**Changes in whitepaper_fastsimcot.md:**
- Line 10: "5-axis score" → "Pareto score"
- Lines 71, 80: "5-Axis Score" → "Pareto Score" (table headers)
- Line 317: "5-axis" → "6-axis Pareto", fix axis list to include all 6, "val_loss > 0.1" → "train_loss > 15"
- Line 427: "5-axis composite score" → "Pareto composite score"
- Line 819: "throughput check" → "tok/sec check" (early stopping context)
- Line 832: "5-axis score stagnation" → "Pareto score stagnation"
- Line 865: "5-axis composite score patience" → "Pareto score patience"
- Line 935: "5-axis score stagnation" → "Pareto score stagnation"
- All other "5-axis" → "Pareto" references

**Changes in INFERENCE_BENCHMARK.md:**
- "5th Axis for Benchmaxxing" → "Pareto Score for Benchmaxxing"

**Changes in component_suite_mapping.md:**
- "4-Axis Metrics" → "Component Metrics"

**Verification:**
```bash
grep -c "5-axis\|five_axis" /Users/couchetard/openagent-workspace/private/littlemachines/m2r/docs/whitepaper_fastsimcot.md
```
Expected: `0`

---

## Phase 2: Benchmark Suite Restructuring (Tasks 2.1–2.10)

### Task 2.1: Move correctness suites out of runner

**Objective:** Remove suites from `runner_suites()` that are actually correctness tests.

**Background:** Four suites in `catalog.SUITES` are correctness tests, not performance benchmarks:
- `model_architecture` (Suite 4): Tests forward/backward for each model class — belongs in tests/
- `certification` (Suite 2): Tokenizer training — belongs in tests/
- `bpe` (Suite 3): BPE boundary tests — belongs in tests/
- `precision_scan` (Suite 12): Tests fp32/bf16/fp16 loss — belongs in tests/

**Action:**
1. Physically move these 4 suite files from `bench/suites/` to `tests/`:
   - `bench/suites/model_architecture.py` → `tests/test_model_architecture.py`
   - `bench/suites/certification.py` → `tests/test_certification.py`
   - `bench/suites/bpe_vulnerability.py` → `tests/test_bpe_vulnerability.py`
   - `bench/suites/precision_scan.py` → `tests/test_precision_scan.py`
2. Rename `name` string in each file from `"model_architecture"` → `"test_model_architecture"` etc.
3. Update each file's imports from `.suite_results` to `...bench.suites.suite_results` (or copy the result dataclasses into `tests/suite_results.py` — check what `test_fastsimcot_bpe.py` already does for its own result types)
4. In `catalog.py`, move these suite specs from `SUITES` to a new `CORRECTNESS_SUITES` tuple and add `correctness_suites()` function
5. Update `bench/suites/__init__.py` to not load correctness suites from the runner
6. Update `grid.py` to skip correctness suites in the unified runner pass

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines/m2r && python -c "
from m2r.catalog import runner_suites
runner = [s.key for s in runner_suites()]
correctness_keys = ['model_architecture', 'certification', 'bpe', 'precision_scan']
for k in correctness_keys:
    assert k not in runner, f'{k} still in runner'
print(f'Correctness suites removed. Runner now has {len(runner)} suites')
"
```

---

### Task 2.2: Keep all CLI suites — none are truly redundant

**Objective:** Do NOT remove any CLI suites. All 7 have unique value not covered by runner suites.

**Verified audit (each suite checked against runner suites):**

| CLI Suite | Unique value vs runner | Decision |
|-----------|----------------------|----------|
| `bench_layers` | Adds full model fwd/bwd + seq_lens [64–512] sweep. Suite 24 (component_bench_all) covers same components but no full-model timing. | KEEP |
| `bench_speed` | V0 vs V1 with training loop + loss. Suite 13 (speed_benchmark) is pure timing only, no training data. | KEEP |
| `bench_v1` | v1-vs-v0 float equivalence check. Suite 24 does not compare v1 vs v0 numerically. | KEEP |
| `bench_v1_model` | V1Model vs v0 with seq_len sweep + smoke tests. Suite 4 tests fwd/back but no seq_len sweep. | KEEP |
| `bench_v1_tokenizers` | Loads existing checkpoints, compares BPE vs Unicode metadata. No runner suite does this. | KEEP, move to runner kind |
| `model_bench` | Tests 16 model types (v0, v1, coconut, codi, fprm, lotus, rlt, sandwich, etc.). Suite 17 (composed_models) tests only 4 composed models. | KEEP |
| `model_variants` | V0 vs V1 serial training with W&B logging. Suite 20 does component-level 4-axis metrics, not full training. | KEEP |

**Action:**
1. Do NOT remove any CLI suites from `SUITES`
2. Move `bench_v1_tokenizers` from `kind="cli"` to `kind="runner"` in catalog.py (it is unique and should be in the runner)
3. Keep all standalone scripts callable via CLI
4. Update Makefile targets — no changes needed since suites are not removed

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines/m2r && python -c "
from m2r.catalog import runner_suites, cli_suites
runner = [s.key for s in runner_suites()]
cli = [s.key for s in cli_suites()]
print(f'Runner suites: {len(runner)}')
print(f'CLI suites: {len(cli)}')
assert 'bench_v1_tokenizers' in runner, 'bench_v1_tokenizers not in runner'
print('bench_v1_tokenizers moved to runner')
"
```

---

### Task 2.3: Merge Suite 20 into Suite 4

**Objective:** Consolidate Suite 20 (model_variants_bench) into Suite 4 (model_architecture).

**Background:**
- **Suite 4 (model_architecture):** Tests 16 model variants with minimal training to verify forward/backward
- **Suite 20 (model_variants_bench):** Tests 15 model families at small dims for 4-axis component metrics (tok/s, loss, L3, tps/lps)

Both test model families. Suite 20 adds throughput/L3 metrics but Suite 4 already validates forward/backward for all 16 families.

**Action:**
1. Modify `model_architecture.py` to include Suite 20's throughput/L3 metrics
2. Remove `model_variants_bench.py` from `SUITES`
3. Keep `model_variants_bench.py` as a standalone callable module (can be called via CLI)
4. Update Suite 4 label: "Suite 4 (Model Arch):" → "Suite 4 (Model Arch + Variants):"
5. Update Suite 4 measures: "forward and backward for each model class" → "forward/backward + throughput/L3 for 16 model families"

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines/m2r && python -c "
from m2r.catalog import runner_suites
runner = [s.key for s in runner_suites()]
assert 'model_variants_bench' not in runner, 'model_variants_bench still in runner'
assert 'model_architecture' in runner, 'model_architecture missing from runner'
print('Suite 20 merged into Suite 4')
"
```

---

### Task 2.4: Merge Suite 18 into train_all.py

**Objective:** Remove Suite 18 (training_grid) from the runner. It is a mini version of `train_all.py`.

**Background:**
- **Suite 18 (training_grid):** Trains 6 model configurations at 20m tokens each
- **train_all.py:** Trains 227 experiment configurations at configurable token budgets (default 50M)

Suite 18 is a subset of train_all.py's functionality. It should not be in the runner.

**Action:**
1. In `catalog.py`, remove Suite 18 from `SUITES`
2. Add a comment in `catalog.py` noting that training grids are handled by `scripts/train_all.py`
3. Keep `training_grid.py` as a standalone callable module (can be called via CLI for quick 6-model sweeps)
4. Update Suite 18 label → Suite 19 label shift (context_scaling gets Suite 19, see Task 2.5)

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines/m2r && python -c "
from m2r.catalog import runner_suites
runner = [s.key for s in runner_suites()]
assert 'training_grid' not in runner, 'training_grid still in runner'
print('Suite 18 removed from runner (use scripts/train_all.py)')
"
```

---

### Task 2.5: Add Tier 3a seq_len scaling suite

**Objective:** Add a new suite that measures inference throughput at increasing sequence lengths.

**Naming clarification:** "seq_len" refers to the sequence length of the input tensor (the forward pass dimension). "Context window" refers to the maximum supported sequence length of the model architecture (e.g., 2048 tokens for standard RoPE, 8192 for YaRN RoPE). These are different: seq_len is the test input size, context window is the model's capacity.

**New suite file:** `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/bench/suites/seq_len_scaling.py`

**Catalog entry:**
```python
SuiteSpec(
    "seq_len_scaling",
    "Suite 19 (Seq Len Scaling):",
    "seq_len_scaling",
    "runner",
    "Inference throughput vs input sequence length (256-4096 tokens)",
),
```

**Behavior:**
- For each trainable family in `FAMILIES`
- Run inference at input_seq_len = [256, 512, 1024, 2048, 4096]
- Measure: tokens/s, memory (MB), latency (ms)
- Report: throughput vs input sequence length curve, memory vs input sequence length curve

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines/m2r && python -c "
from m2r.catalog import runner_suites
runner = [s.key for s in runner_suites()]
assert 'seq_len_scaling' in runner, 'seq_len_scaling not in runner_suites'
print('seq_len_scaling added to runner suites')
"
```

---

### Task 2.6: Add Tier 3b context window extension suite

**Objective:** Add a suite that benchmarks context window extension methods (YaRN RoPE, NoPEAttention).

**Naming clarification:** This suite tests **context window extension methods** — techniques that allow models to handle sequence lengths beyond their native context window. It measures the overhead of these methods, not the throughput vs input sequence length (that is Task 2.5).

**New suite file:** `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/bench/suites/context_window_extension.py`

**Catalog entry:**
```python
SuiteSpec(
    "context_window_extension",
    "Suite 25 (Context Window Extension):",
    "context_window_extension",
    "runner",
    "YaRN RoPE, NoPEAttention, rope_window overhead",
),
```

**Behavior:**
- Benchmark YaRN RoPE frequency rescaling vs standard RoPE
- Benchmark NoPEAttention (full attention, no RoPE) vs SWA
- Benchmark rope_window (cyclic RoPE) overhead
- Measure: forward time (ms), numerical difference from baseline

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines/m2r && python -c "
from m2r.catalog import runner_suites
runner = [s.key for s in runner_suites()]
assert 'context_window_extension' in runner, 'context_window_extension not in runner_suites'
print('context_window_extension added to runner suites')
"
```

---

### Task 2.7: Close the component gap

**Objective:** Add the 7 missing catalog components to the four_axis_component bench suite.

**Verified component gap (catalog has 18, four_axis_component tests 11):**

| Catalog Component | In four_axis_component? | Notes |
|-------------------|------------------------|-------|
| swa_block | YES | SlidingWindowAttention is tested (maps to swa_block) |
| linear_attention_block | NO — MISSING | Not tested at all |
| rmsnorm | NO — MISSING | Plain RMSNorm, not scalar_rmsnorm |
| scalar_rmsnorm | YES | Tested |
| bottleneck_ffn | YES | Tested |
| qk_norm | YES | Tested |
| casted_linear | YES | Tested |
| vectorized_linear_attention | YES | Tested |
| banded_swa | YES | Tested |
| spectral_normed_linear | YES | Tested |
| pool_attention | YES | Tested |
| mor_router | YES | Tested |
| loop_block | YES | Tested |
| adaptive_softmax_head | YES | Tested |
| yarn_rope | NO — MISSING | Only in bench_layers (Suite 24), not four_axis_component |
| nope_attention | NO — MISSING | Only in bench_layers (Suite 24), not four_axis_component |
| glu_mlp | NO — MISSING | Not tested at all |
| moe_mlp | NO — MISSING | Not tested at all |

**Missing (6 unique): linear_attention_block, rmsnorm, yarn_rope, nope_attention, glu_mlp, moe_mlp**

Note: swa_block IS tested via SlidingWindowAttention import, so the true unique missing count is 6. But swa_block was listed in the original gap analysis because the four_axis_component uses SlidingWindowAttention (v0) not the v1 SWA. To be thorough, we should add the v1 banded_swa variant to four_axis_component as well.

**Action:**
1. Modify `four_axis_component.py` to add benchmark code for the 6 missing components (linear_attention_block, rmsnorm, yarn_rope, nope_attention, glu_mlp, moe_mlp)
2. Optionally add v1 banded_swa variant (swa_block v1)
3. Update suite_results.py to include result fields for the new components
4. Update the docstring to reflect the expanded component count (11 → 17)

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines/m2r && python -c "
from m2r.catalog import COMPONENTS
print(f'Catalog components: {len(COMPONENTS)}')
for c in COMPONENTS:
    print(f'  {c}')
"
```

---

### Task 2.8: Add parallel workers to train_all.py

**Objective:** Add `--workers N` support to `train_all.py` for parallel experiment execution.

**Background:** `train_all.py` already has a `--workers` argument (default 1) but it runs experiments serially.

**Action:**
1. Use `concurrent.futures.ProcessPoolExecutor` to run experiments in parallel
2. Each worker runs one experiment at a time
3. Workers write results to individual temp files to avoid race conditions
4. Main process aggregates results and writes final output
5. Add `--max-workers` to control concurrency (default: `--workers` value)
6. Ensure W&B runs don't collide (W&B handles this internally, but add a small delay between starts)

**Code (in main()):**
```python
from concurrent.futures import ProcessPoolExecutor, as_completed

def run_single_experiment(args):
    """Run a single experiment (called in worker process)."""
    # ... existing experiment logic ...
    return result

# In main(), after parsing args:
if args.workers > 1:
    with ProcessPoolExecutor(max_workers=args.workers) as executor:
        futures = {executor.submit(run_single_experiment, exp): exp for exp in experiments}
        for future in as_completed(futures):
            result = future.result()
            # aggregate results
else:
    for exp in experiments:
        result = run_single_experiment(exp)
        # aggregate results
```

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines/m2r && python -c "
import ast
with open('scripts/train_all.py') as f:
    tree = ast.parse(f.read())
print('train_all.py parses OK')
"
```

---

### Task 2.9: Add parallel workers to bench-all

**Objective:** Add `--workers N` support to `make bench-all` for parallel suite execution.

**Background:** `make bench-all` runs suites sequentially via `_bench-single`.

**Action:**
1. Create `bench/runners/parallel_bench.py` — a parallel runner that dispatches suites to workers
2. Update Makefile `bench-all` target to accept `WORKERS` parameter
3. Update `bench-smoke` and other bench targets similarly

**Makefile changes:**
```makefile
bench-all:
	@echo "FULL BENCHMARK SUITE ($(if $(WORKERS),parallel $(WORKERS) workers,serial))"
	@$(MAKE) _bench-single COMPILE_ARG="" OUTPUT_DIR=$(OUTPUT_DIR) WORKERS=$(WORKERS)

_bench-single:
ifeq ($(WORKERS),)
	@python -m m2r.bench.runners.run_all --compile $(COMPILE_ARG) --output $(OUTPUT_DIR)
else
	@python -m m2r.bench.runners.parallel_bench --workers $(WORKERS) --compile $(COMPILE_ARG) --output $(OUTPUT_DIR)
endif
```

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines/m2r && python -c "
import ast
with open('bench/runners/parallel_bench.py') as f:
    tree = ast.parse(f.read())
print('parallel_bench.py parses OK')
"
```

---

### Task 2.10: Update wiki evaluation methodology

**Objective:** Rewrite `wiki/concepts/m2r-evaluation-methodology.md` to reflect the new tier structure and naming.

**New tier definitions:**
```markdown
## Benchmark Tiers

### Tier 1 (Smoke)
Quick forward/backward pass validation. Runs one step per model family. Takes < 1 minute.

### Tier 2 (Regression)
Component-level correctness and latency. Tests 18 catalog components on 4 metrics (tok/s, loss, L3, tps/lps). Takes ~5 minutes.

### Tier 3a (Context Scaling — seq_len_scaling)
Measures inference throughput at input_seq_len = [256, 512, 1024, 2048, 4096]. Input sequence length is the tensor dimension, not the model's context window capacity. Takes ~10 minutes.

### Tier 3b (Context Window Extension — context_window_extension)
Benchmarks context window extension methods: YaRN RoPE, NoPEAttention, rope_window overhead. Measures forward time and numerical difference from baseline.

### Tier 4 (Comprehensive)
Full runner suite run. 20 suites after restructuring (23 current → remove 4 correctness + Suite 20 + Suite 18 → 20 → add seq_len_scaling + context_window_extension + bench_v1_tokenizers). Takes ~40 minutes.

### Tier 5 (Training Grid)
`scripts/train_all.py` — 227 experiment configurations, 50M tokens each. Uses Weights & Biases. Takes hours to days. Supports `--workers N` for parallel execution.
```

**Suite count:** 20 suites in runner after restructuring (23 current → remove 4 correctness suites → 19 → add bench_v1_tokenizers → 20 → remove Suite 20 → 19 → remove Suite 18 → 18 → add seq_len_scaling → 19 → add context_window_extension → 20). All 7 CLI suites remain as standalone scripts.

**Scoring:**
- **Pareto score (6-axis):** Geometric mean of train_tok_s, infer_tok_s, 1/train_loss, 1/L3, 1/params, 1/tps_lps. Used for model selection.
- **Tok/sec harmonic mean (2-axis):** Harmonic mean of train_tok_s and infer_tok_s. Used for early stopping.

---

## Phase 3: Verification

### Task 3.1: Grep for remaining old names

**Command:**
```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines && grep -rn "five_axis\|five-axis\|5-axis" --include="*.py" --include="*.md" m2r/ wiki/ 2>/dev/null | grep -v ".venv" | grep -v ".hermes/plans/" | grep -v "plans-archive"
```

**Expected:** No matches (or only matches in archived plans which are historical).

### Task 3.2: Verify Python imports

**Command:**
```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines/m2r && python -c "
from m2r.bench.utils.score import pareto_score, toksec_harmonic_mean, _six_axis_score
print('All score imports OK')
"
```

**Expected:** `All score imports OK`

---

## Phase N: Refactor Review

Dispatch a refactor review subagent. Re-read ALL modified files, check for:
- Any remaining "5-axis" or "five_axis" references missed by grep
- Inconsistent naming across files
- Broken imports or references
- Wiki files that reference renamed files (e.g., `[[m2r-5-axis-scoring]]` links)

Writes findings to `.hermes/plans/2026-11-03_160000-benchmark-restructure_refactor_plan.md`.

---

## Phase N+1: Refactor Implementation

Apply any residual nits found in the refactor review. Re-verify. Write `_refactor_handoff.md`.

---

## Handoff

Write `_handoff.md`. Mark **Status: COMPLETE**. Parent verifies grep + imports then commits.
