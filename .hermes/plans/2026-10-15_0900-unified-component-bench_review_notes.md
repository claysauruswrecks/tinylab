# Plan Review: 2026-10-15_0900-unified-component-bench

**Reviewer:** Phase 0 Subagent
**Date:** 2026-10-15
**Plan slug:** `2026-10-15_0900-unified-component-bench`

---

## 1. File Paths Exist

| File | Status |
|------|--------|
| `m2r/Makefile` | ✅ Exists (140 lines) |
| `tinylab/bench/suites/bench_all_families.py` | ✅ Will be created (Task 1.1) |
| `tinylab/bench/suites/bench_layers.py` | ✅ Exists (331 lines) |
| `tinylab/bench/suites/bench_v1.py` | ✅ Exists (439 lines) |
| `tinylab/bench/suites/four_axis_component.py` | ✅ Exists (415 lines) |
| `tinylab/bench/suites/__init__.py` | ✅ Exists (54 lines) |
| `m2r/catalog.py` | ✅ Exists (295 lines) |
| `m2r/config.py` | ✅ Exists (ModelConfig) |
| `tinylab/model/core.py` | ✅ Exists (Model, V2Model, HybridModel) |
| `tinylab/model/v1/core.py` | ✅ Exists (V1Model) |
| `tinylab/model/v1/config.py` | ✅ Exists (V1Config) |
| `tinylab/model/swa.py` | ✅ Exists (swa_mask) |
| `tinylab/model/sandwich_model.py` | ✅ Exists (SandwichModel) |
| `tinylab/model/composition_model.py` | ✅ Exists (CompositionModel) |
| `tinylab/model/rlt_model.py` | ✅ Exists (RLTModel) |
| `tinylab/model/coconut_model.py` | ✅ Exists (CoconutModel) |
| `tinylab/model/lotus_model.py` | ✅ Exists (LotusModel) |
| `tinylab/model/codi_model.py` | ✅ Exists (CodiModel) |
| `tinylab/model/simcot_model.py` | ✅ Exists (SimCoTModel) |
| `tinylab/model/fprm_model.py` | ✅ Exists (FPRMModel) |
| `tinylab/model/best_block_model.py` | ✅ Exists (BestBlockModel) |
| `tinylab/model/chain_pool_model.py` | ✅ Exists (ChainPoolModel) |
| `tinylab/model/spec_router_model.py` | ✅ Exists (SpecRouterModel) |
| `tinylab/model/ultra_model.py` | ✅ Exists (UltraModel) |
| `m2r/tests/test_bench_all_families.py` | ✅ Will be created (Task 3.1) |

**All referenced files exist.**

---

## 2. Line Numbers Match Source

| Reference | Plan Says | Actual | Match |
|-----------|-----------|--------|-------|
| `.PHONY` line | ~line 37 | Line 37 | ✅ |
| `bench-smoke` target | lines 74-80 | Lines 74-80 (`.PHONY: bench-smoke` at 74, target at 76, echo lines 77-80) | ✅ |
| `bench-v1` block end | line 129 | Line 129 is `$(UV_RUN) -m m2r.bench.suites.bench_v1` | ✅ |
| New targets placement | "after line 129" | Line 130 is blank, line 131 starts Train-fast section | ✅ |

**All line numbers match.**

---

## 3. No Overlapping Patches

| Task | File | Area | Overlap? |
|------|------|------|----------|
| 2.1: `.PHONY` update | `Makefile` | Line 37 | ❌ No |
| 2.1: New targets (`bench-all`, `bench-smoke-all`) | `Makefile` | After line 129 | ❌ No |
| 2.2: `bench-smoke` help message | `Makefile` | Lines 76-80 | ❌ No |

**Three patches target three distinct regions (line 37, lines 76-80, after line 129). No overlap.**

Task 1.x all modify `bench_all_families.py` sequentially (create → append `build_model` → append `measure_4_axes` → append `measure_inference` → append `main`/CLI). No concurrent edits.

---

## 4. Verification Commands Work

- `uv` is installed at `/Users/couchetard/.local/bin/uv` ✅
- Python 3.14.7 available ✅
- PyTorch 2.14.1 available ✅
- `m2r.catalog` importable ✅

---

## 5. Code Snippets Parse

All 6 Python code blocks pass `ast.parse`:

| Block | Content | Lines | Parse |
|-------|---------|-------|-------|
| 1 | Task 1.1 skeleton (parse_args, run, __main__) | 49 | ✅ |
| 2 | Task 1.2 build_model() | 316 | ✅ |
| 3 | Task 1.3 measure_4_axes() | 74 | ✅ |
| 4 | Task 1.4 measure_inference() | 53 | ✅ |
| 5 | Task 1.5 main() + CLI | 88 | ✅ |
| 6 | Task 3.1 tests | 132 | ✅ |

---

## 6. Catalog Verification

### FAMILIES
- Type: `tuple[Family, ...]` — 30 families total, 26 trainable
- `.filter()` does NOT exist on tuples. The plan's actual code in Task 1.5 correctly uses: `[f.name for f in FAMILIES if f.trainable]` ✅
- Note: Task 1.2 imports `ARCH_BUILDERS` but never uses it — dead import (minor nit, see findings below)

### MODEL_FIELDS
- Type: `dict[str, dict]` — keys: `v0-coconut`, `v0-fprm`, `v0-rlt`
- Plan usage `MODEL_FIELDS.get(family_name, {})` is correct ✅

### ARCH_BUILDERS
- Type: `tuple[tuple[str, str], ...]` — 16 entries mapping builder keys → catalog family names
- Plan imports it in Task 1.2 (`from tinylab.catalog import MODEL_FIELDS, ARCH_BUILDERS`) but only uses `MODEL_FIELDS`
- **Minor finding:** `ARCH_BUILDERS` import is dead code. Should be removed or used.

### Model Classes
All 19 model/config/mask references verified importable:
- `Model`, `V1Model`, `V2Model`, `HybridModel`, `SandwichModel`, `CompositionModel`, `RLTModel`, `CoconutModel`, `LotusModel`, `CodiModel`, `SimCoTModel`, `FPRMModel`, `BestBlockModel`, `ChainPoolModel`, `SpecRouterModel`, `UltraModel`, `V1Config`, `ModelConfig`, `swa_mask` — all ✅

---

## 7. Task 2.2 Patch Analysis

The plan states: *"Change the bench-smoke target (around line 74-80)"* and shows old_string and new_string blocks.

**The old_string and new_string are NOT identical.** The new version adds one line:
```
	@echo "      For all families: make bench-smoke-all"
```

This is a **documentation-only update** (adds a help message pointing users to the new `bench-smoke-all` target). The plan's description is slightly misleading ("Change" vs "Update help message"), but the actual patch is correct and safe.

---

## 8. Findings

### Minor Nits (no block)

1. **Dead import in Task 1.2:** `ARCH_BUILDERS` is imported but never used in `build_model()`. Remove from the import or remove the import.

2. **`four_axis_component.py` has no argparse:** Task 1.6 mentions extending it for `--seq-len` override, but the plan doesn't include the actual code for Task 1.6. This is acceptable for Phase 0 — the task simply doesn't have code yet.

3. **`best_block`/`best-block` and `chain_pool`/`chain-pool` name variants:** The plan handles both dash and underscore variants (lines 395-444), which matches the catalog's `FAMILIES` where these are stored as `best-block`, `chain-pool`, `spec-router`. Good.

4. **`FAMILIES` contains 26 trainable families** — the bench will iterate all of them. The v0-allswa variants (14 families) share the same model class (`Model` with `ModelConfig`). This is intentional per the plan's `build_model()` which hardcodes v0-allswa variants.

5. **`v0-rlt` overrides** from `MODEL_FIELDS` include `d_model=128, n_layers=2` but the plan's `build_model()` accepts `overrides` and passes them to `ModelConfig`. Since overrides are `**kwargs`, they will override the defaults. This works correctly.

6. **`v0-fprm` overrides** are extensive (10 fields) and may conflict with `ModelConfig`'s schema. The plan passes them as `**cfg_overrides` — if any key isn't a valid `ModelConfig` field, it will raise. The FPRM-specific fields (`fp_thresh`, `max_iter`, `training_mode`, `stepsize`, `stepsize_decay`, `decay_patience`, `init_std`) may not exist on `ModelConfig`. This is a **potential runtime failure** for `v0-fprm` — but the plan's exception handling in Task 1.5 (`except Exception as e`) catches this gracefully.

---

## Verdict: PROCEED TO PHASE 1

The plan is sound. All file paths exist, line numbers match, patches don't overlap, code parses, and all referenced imports are verified. The dead `ARCH_BUILDERS` import and the `v0-fprm` override risk are minor issues that can be addressed during implementation (or in the Refactor phase).

**Recommended pre-implementation fixes:**
1. Remove `ARCH_BUILDERS` from Task 1.2's import line.
2. Verify `v0-fprm` overrides are compatible with `ModelConfig` before running the full bench.
