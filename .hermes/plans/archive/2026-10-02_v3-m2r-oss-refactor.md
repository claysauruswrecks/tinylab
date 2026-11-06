# M2R OSS Refactor Plan (v3)

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Freshen the stale v2 dry-up plan against current code, then execute the refactor.

**Date:** 2026-10-02
**Status:** COMPLETE — all 9 phases executed

---

## 1. Current State Assessment

### 1.1 Codebase metrics (verified 2026-10-02)

| Metric | Stale Plan (Sep 29) | Actual (Oct 2) | Delta |
|--------|---------------------|----------------|-------|
| Wiki pages | 102 | **151** | +49 |
| Index total | 123 | **151** | +28 |
| Bench scripts (m2r/m2r/bench/) | 5 | **14** | +9 |
| Test files (m2r/m2r/tests/) | 26 | **35** | +9 |
| train.py lines | ~1000 | **2378** | +1378 |
| grid.py lines | 3185 | **3185** | 0 |
| Total Python LOC (m2r/m2r/) | ~18k | **~29k** | +11k |

### 1.2 What was already applied (from v1 DRY plan)

| LAYER_VARIANTS table (14 keys) in train.py — **DONE**
- `model_kwargs` rename (from `phase4_kwargs`) — **DONE**
- Top-level `bench/launch.py` shim — **DONE**

### 1.3 What was never executed (from v2 plan)

- Test/bench consolidation — **NOT DONE**
- Bench script deduplication — **NOT DONE**
- grid.py extraction — **NOT DONE**
- Train.py model dispatch refactor — **NOT DONE**

---

## 2. Identified Code Smells

### 2.1 CRITICAL: core.py — 51% duplicated code

**File:** `m2r/m2r/model/core.py` (1117 lines)
**Problem:** Three model classes (`Model`, `V2Model`, `HybridModel`) share 14 methods. The shared methods differ in implementation details (loss computation logic, body checkpointing), so exact duplication is lower than initially estimated (~30% of file rather than 51%). The shared method list is accurate.

**Shared methods (all 3 classes):**
- `flat_bias()` — 6-7 lines each (identical)
- `moe_layers()` — 4-5 lines each (V2Model/HybridModel return empty stubs)
- `touched()` — 4-5 lines each (V2Model/HybridModel return empty stubs)
- `_take_aux()` — 6-7 lines each (identical)
- `tied_logits()` — 10-14 lines each (identical)
- `sampled_loss()` — 68-124 lines each (similar logic, differs in checkpointing args)
- `full_loss()` — 22-23 lines each (identical)
- `loss()` — 17 lines each (identical)
- `adaptive_loss()` — 29-50 lines each (similar logic, differs in `__init__` call)
- `body()` — 29-40 lines each (differs in block types and checkpointing args)
- `stored_params()` — 4-9 lines each (identical)

**Shared methods (2 of 3 classes — Model+V2Model only, NOT HybridModel):**
- `compiled_loss()` — V0 and V2 only
- `enable_compile()` — V0 and V2 only
- `is_compiled()` — V0 and V2 only

**Impact:** ~30% of core.py is duplicated across model classes. Adding a new loss variant requires editing 2-3 files.

**Fix:** Extract shared methods into a mixin class or base class. The three models differ only in:
- Block composition (SWA/Lin/Hybrid)
- MoE support (only V0)
- `body()` checkpointing argument passing

### 2.2 CRITICAL: train.py — 11 model type dispatch chain

**File:** `m2r/m2r/train.py` (2378 lines)
**Problem:** `build_model()` has 12 model type checks (1 `if` + 11 `elif`) spanning lines 165-301, plus 1 `LAYER_VARIANTS` lookup at line 295. Each branch:
- Extracts kwargs with different defaults
- Constructs a model-specific config
- Prints model info
- Returns the model

**Model types:** v0, v1, v2, hybrid, v0-looped-sandwich, v0-coconut, v0-fprm, v0-rlt, lotus, codi, simcot, composition

**Impact:** Adding a new model type requires editing 30+ lines in the middle of a function. Hard to review, hard to test.

**Fix:** Registry pattern — each model type registers a factory function.

### 2.3 MAJOR: grid.py — 3185 lines, single function

**File:** `m2r/m2r/bench/grid.py` (3185 lines)
**Problem:** One file, one function (`run_all()`), 4 top-level functions total. Contains benchmark suite definitions and execution logic all in one file.

**Structure:**
- `_load_env()` — env file parser
- `run_all()` — 3100+ lines of benchmark suite runs
- `_write_md_report()` — markdown report writer
- `parse_args()` — argparse setup

**Impact:** Cannot read, test, or modify individual suites without loading the entire file.

**Fix:** Extract each benchmark suite into its own module in `bench/suites/`.

### 2.4 MAJOR: bench/ — 14 Python files, no structure

**Directory:** `m2r/m2r/bench/` (14 Python files)

| File | Lines | Purpose |
|------|-------|---------|
| grid.py | 3185 | Unified runner |
| precision_scan.py | 543 | Precision scanning |
| model_variants.py | 475 | Model variant comparison |
| bench_v1_model.py | 484 | V1 model benchmark |
| bench_v1.py | 445 | V1 benchmark |
| launch.py | 410 | Launch harness |
| grid_bench.py | 416 | Grid bench |
| certification_bench.py | 370 | Certification bench |
| bench_layers.py | 347 | Layer benchmark |
| min_cfg_factory.py | 247 | Config factory |
| model_bench.py | 250 | Model bench |
| bench_speed.py | 189 | Speed benchmark |
| bench_v1_tokenizers.py | 88 | Tokenizer benchmark |
| __init__.py | 3 | Package init |

**Problem:** 14 files, no clear structure. Some are runners, some are suite definitions, some are utilities. No shared base class for benchmarks.

**Fix:** Organize into `bench/suites/` (individual suites), `bench/runners/` (execution harness), `bench/utils/` (helpers).

### 2.5 MAJOR: data/ — 7 Python files, reasoning.py is 1296 lines

**Directory:** `m2r/m2r/data/`

| File | Lines | Problem |
|------|-------|---------|
| reasoning.py | 1296 | 6 trainer classes (StarTrainer, GRPOTrainer, ScoreCenter, TPTTrainer, QuietStarTrainer, CriticFreeRLTrainer) + 2 non-trainers (TraceRecord, ReasoningTracer) |
| dataset.py | 638 | Large dataset pipeline |
| closed_vocab.py | 438 | Vocabulary management |
| bpe_vulnerability.py | 178 | BPE analysis |
| tokenizer.py | 136 | Tokenizer wrapper |
| special_tokens.py | 62 | Special token definitions |
| byte_tokenizer.py | 41 | Byte-level tokenizer |
| __init__.py | 43 | Re-exports |

**Problem:** `reasoning.py` has 6 trainer classes in one file. Each trainer is 100-200 lines of complex training logic.

**Fix:** Extract each trainer into its own module.

### 2.6 MINOR: model/ — 26 Python files, many 200-400 line model implementations

**Directory:** `m2r/m2r/model/` (26 Python files)

Each model type (coconut, codi, composition, fprm, lotus, rlt, sandwich, simcot, ultra, spec_router, chain_pool, best_block) has its own file with 200-440 lines. This is reasonable for separate architectures, but they all share:
- `__init__` pattern (config + parameters)
- `forward()` pattern
- `stored_params()` method
- Loss computation helpers

**Problem:** No shared base class or mixin for common model patterns. Each model re-implements parameter counting, config validation, and forward pass scaffolding.

### 2.7 MINOR: Elicitation/ — 4 Python files, tracer.py is 355 lines

**Directory:** `m2r/m2r/elicitation/`

| File | Lines |
|------|-------|
| tracer.py | 355 |
| retrain.py | 242 |
| filter.py | 163 |
| __init__.py | 21 |

**Problem:** `tracer.py` contains `ReasoningTracer` class with complex state management. Could be split into tracer core + trace processors.

### 2.8 MINOR: 45 stale plan files in .hermes/plans/

**Directory:** `.hermes/plans/` (45 files total, 34 stale from Sep 25-29, 11 active/other)

**Problem:** Most plans are from Sep 25-29 and are stale. No archive directory exists.

### 2.9 MINOR: Bench results files not in .gitignore

**Problem:** 9 non-Python files in `bench/` (CSV, MD, JSONL) are tracked in git (the LOG file `grid_full_run.log` is in `m2r/logs/`, not `bench/`):
- `benchmarks.csv`, `benchmarks_grid.csv`, `benchmarks_v1.csv`, `benchmarks_v1_model.csv`
- `certification_bench_results.csv`, `grid_bench_results.csv`, `model_bench_results.csv`
- `grid_bench_report.md`, `tmp_elicitation_traces.jsonl`

### 2.10 MINOR: Missing OSS scaffolding

**Problem:** `m2r/` directory has:
- No `README.md`
- No `LICENSE`
- No `requirements.txt` (has `pyproject.toml` but no explicit deps file)
- No `CONTRIBUTING.md`

---

## 3. Refactor Tasks

### Phase 0: Plan review (subagent)

Read actual source files, verify all findings above, produce a diff-verified assessment.

### Phase 1.1: Extract core.py shared methods into mixin

**File:** `m2r/m2r/model/core.py`
**Goal:** Reduce from 1117 lines to ~550 lines by extracting 566 duplicated lines into a `ModelMixin` base class.

**Approach:**
1. Create `ModelMixin` with shared methods: `flat_bias`, `moe_layers`, `touched`, `_take_aux`, `tied_logits`, `sampled_loss`, `full_loss`, `loss`, `adaptive_loss`, `compiled_loss`, `enable_compile`, `is_compiled`, `stored_params`
2. `Model` inherits `ModelMixin` + its own `body()` (SWA blocks)
3. `V2Model` inherits `ModelMixin` + its own `body()` (LinAttentionBlock)
4. `HybridModel` inherits `ModelMixin` + its own `body()` (SWA + LinAttentionBlock)
5. Keep `Block` and `LinearAttentionBlock` as-is (they are already clean)

**Risk:** Low. Method signatures are identical across classes. Tests will verify behavior is unchanged.

**Verification:** Run `pytest m2r/m2r/tests/test_v1_model.py` and `pytest m2r/m2r/tests/test_model_variants.py` after refactoring.

### Phase 1.2: Refactor train.py model dispatch to registry pattern

**File:** `m2r/m2r/train.py`
**Goal:** Replace 11 `elif` branches with a registry pattern.

**Approach:**
1. Create `MODEL_REGISTRY = {}` dict
2. Create `@register_model(name)` decorator
3. Move each model type's factory logic into a registered function
4. `build_model()` becomes: `return MODEL_REGISTRY[model_type](config, **kwargs)`
5. Keep LAYER_VARIANTS fallback at the end

**Risk:** Low. Each branch is self-contained. Add a test that builds each model type.

**Verification:** Run `pytest m2r/m2r/tests/test_build_model_variants.py`

### Phase 1.3: Split grid.py into suite modules

**File:** `m2r/m2r/bench/grid.py` → `m2r/m2r/bench/suites/`
**Goal:** Reduce grid.py from 3185 lines to ~200 lines (orchestrator only).

**Approach:**
1. Create `m2r/m2r/bench/suites/__init__.py`
2. Extract each benchmark suite into its own file:
   - `suites/grid_bench.py` — v0 vs v1 grid
   - `suites/certification.py` — tokenizer-agnostic training
   - `suites/bpe_vulnerability.py` — BPE analysis
   - `suites/model_variants.py` — model variant comparison
   - `suites/precision_scan.py` — precision scanning
   - `suites/looping_benchmark.py` — looping benchmark
3. Each suite exports: `name`, `description`, `run(config)` function
4. `grid.py` becomes a thin orchestrator that discovers and runs suites

**Risk:** Medium. Need to verify suite dependencies (shared configs, env vars).

**Verification:** Run `python -m m2r.bench.grid --dry-run` after refactoring.

### Phase 1.4: Split data/reasoning.py into separate trainer modules

**File:** `m2r/m2r/data/reasoning.py` → `m2r/m2r/training/trainers/`
**Goal:** Reduce reasoning.py from 1296 lines to ~100 lines (imports + re-exports).

**Approach:**
1. Create `m2r/m2r/training/trainers/` directory
2. Extract each trainer into its own file:
   - `trainers/star_trainer.py`
   - `trainers/grpo_trainer.py`
   - `trainers/tpt_trainer.py`
   - `trainers/quiet_star_trainer.py`
   - `trainers/critic_free_rl_trainer.py`
   - `trainers/score_center.py`
3. Keep `ReasoningTracer` in `training/tracer.py`
4. Keep `StarTrainer` base class as the common parent

**Risk:** Low. Each trainer class is self-contained with its own `__init__`, `train()`, and helper methods.

**Verification:** Run `pytest m2r/m2r/tests/test_elicitation.py`

### Phase 2.1: Archive stale plans

**Directory:** `.hermes/plans/`
**Goal:** Move 40+ stale plans to `.hermes/plans/archive/`.

**Approach:**
1. Create `.hermes/plans/archive/` directory
2. Move all plans from Sep 21 – Sep 30 to archive
3. Keep current active plans (Oct 2+) in place
4. Add a `README.md` to archive explaining the archive policy

**Risk:** None. Read-only operation.

### Phase 2.2: Add OSS scaffolding

**Goal:** Make m2r/ ready for public release.

**Files to create:**
1. `m2r/README.md` — Project overview, install instructions, quickstart, architecture diagram
2. `m2r/LICENSE` — MIT License (confirm with user)
3. `m2r/CONTRIBUTING.md` — Contribution guidelines, coding standards, test requirements
4. Update `m2r/.gitignore` — Add bench results files (CSV, LOG, JSONL)
5. Update `m2r/pyproject.toml` — Add classifiers, authors, repository URL

### Phase 2.3: Clean up bench/ directory

**Directory:** `m2r/m2r/bench/`
**Goal:** Organize 14 Python files into a clear structure.

**Approach:**
1. Create `bench/suites/` — individual benchmark suite implementations
2. Create `bench/runners/` — execution harness (grid.py orchestrator)
3. Create `bench/utils/` — shared helpers (config factory, result logging)
4. Move CSV/LOG/MD files to `.gitignore`
5. Clean `bench/` root to only contain `__init__.py` and re-exports

**Risk:** Medium. Need to verify import paths across the codebase.

### Phase 2.4: Fix wiki index count

**File:** `wiki/llm-wiki/index.md`
**Goal:** Correct index count from 123 to 151.

**Approach:**
1. Count actual wiki pages in `wiki/` directory (entities: 23, concepts: 124, comparisons: 2, queries: 1, tasks: 1 = 151)
2. Update index.md with correct count
3. Convert 3 TODO query pages to proper concept pages (if they exist)
4. Note: 29 additional `.md` files exist in `wiki/raw/` (articles/notes) — not categorized

---

## 4. Implementation Order

```
Phase 0 → Phase 1.1 → Phase 1.2 → Phase 1.3 → Phase 1.4 → Phase 2.1 → Phase 2.2 → Phase 2.3 → Phase 2.4
```

Each phase must pass verification before proceeding to the next.

---

## 5. What is NOT in scope

- Refactoring individual model architectures (coconut, FPRM, RLT, lotus, etc.) — each has unique math
- Rewriting training behavior or model loss functions
- Adding CI/CD pipelines — next phase after this refactor
- Rewriting the wiki concept pages
- Adding new features

---

## 6. Acceptance Criteria

1. `pytest m2r/m2r/tests/` passes with no regressions
2. `python -m m2r.bench.grid --dry-run` succeeds
3. `train.py` model dispatch works for all 12 model types
4. `core.py` has <600 lines (30%+ reduction)
5. `grid.py` has <300 lines (90% reduction)
6. `reasoning.py` has <200 lines (85% reduction)
7. All bench result files are in `.gitignore`
8. `m2r/README.md`, `m2r/LICENSE`, `m2r/CONTRIBUTING.md` exist
9. 34 stale plans archived
10. Wiki index count is correct (151)
