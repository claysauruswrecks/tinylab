# Test Quality & Coverage Plan (v1)

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Audit existing tests for quality and substance, fix broken tests, add missing coverage, clean up stray files.

**Date:** 2026-10-02
**Status:** DRAFT

---

## 1. Current Test State

### Metrics
- 34 test files in `m2r/m2r/tests/`
- 506 test functions, 7226 LOC
- 98 source files in `m2r/m2r/`

### Stray test files (outside test suite)
- `m2r/test_stored_params.py` — duplicate of test in `m2r/m2r/tests/`
- `m2r/test_suite4_composition.py` — should be in `m2r/m2r/tests/`
- `test_stored_params.py` — root-level duplicate, should be deleted

### Modules with no dedicated test file
- `config` — only tested indirectly through build_model tests
- `moe` — no dedicated MoE tests (tested via v0 model tests)
- `swa` — no dedicated SWA tests (tested via v0 model tests)
- `linear_attention` — no dedicated LA tests (tested via v2 model tests)
- `rope` — no dedicated RoPE tests
- `mlp` — no dedicated MLP tests
- `training/trainers/` — no dedicated trainer tests (tested via test_elicitation.py)
- `bench/runners/` — only 2 bench modules tested (certification_bench, model_variants)
- `train.py` — only tested via test_build_model_variants.py (4 tests)

---

## 2. Issues Found

### 2.1 Stray files
- 3 stray test files outside `m2r/m2r/tests/` directory
- Need to consolidate into proper test directory or delete

### 2.2 Missing test coverage
- `config.py` (469L) — no dedicated tests for Config, V1Config, ModelConfig
- `moe.py` (467L) — MoEMLP, MoRRouter, load_balancing loss
- `swa.py` (SlidingWindowAttention) — attention mask, window behavior
- `linear_attention.py` — linear attention forward pass
- `rope.py` — RoPE positional encoding
- `mlp.py` — RMSNorm, MLP layers
- `training/trainers/` — individual trainer tests
- `bench/runners/` — grid.py orchestrator, launch.py, grid_bench.py

### 2.3 Tests that may need review
- `test_depth_sampler.py` (709L, 44 tests) — very large, may have redundancy
- `test_elicitation.py` (497L, 32 tests) — large, may benefit from splitting
- `test_training_methods.py` (416L, 31 tests) — large
- `test_v1_model.py` (398L, 26 tests) — large
- `test_sandwich_model.py` (413L, 34 tests) — large

### 2.4 test_build_model_variants.py issues
- Tests 20 model choices including LAYER_VARIANTS entries
- Does NOT test the 12 named model types from the registry (v0, v1, v2, hybrid, v0-looped-sandwich, v0-coconut, v0-fprm, v0-rlt, lotus, codi, simcot, composition)
- After registry refactor, need to verify all 12 registry entries work

---

## 3. Refactor Tasks

### Phase 0: Audit (subagent)
Read all 34 test files, verify they pass, identify issues, produce audit report.

### Phase 1.1: Clean up stray files
Move `m2r/test_stored_params.py` → `m2r/m2r/tests/`, delete `test_stored_params.py` (root), move `m2r/test_suite4_composition.py` → `m2r/m2r/tests/`.

### Phase 1.2: Add config.py tests
Create `tests/test_config.py` — test ModelConfig defaults, V1Config, Config, _variant_config.

### Phase 1.3: Add model component tests
Create `tests/test_swa.py` — SlidingWindowAttention mask, window behavior.
Create `tests/test_linear_attention.py` — linear attention forward pass.
Create `tests/test_rope.py` — RoPE positional encoding.
Create `tests/test_mlp.py` — RMSNorm, MLP layers.

### Phase 1.4: Add MoE tests
Create `tests/test_moe.py` — MoEMLP, MoRRouter, load balancing.

### Phase 1.5: Add trainer tests
Create `tests/test_star_trainer.py` — StarTrainer base class.
Create `tests/test_grpo_trainer.py` — GRPOTrainer.

### Phase 1.6: Add bench runner tests
Create `tests/test_grid_orchestrator.py` — grid.py suite discovery and orchestration.
Create `tests/test_launch.py` — launch.py experiment launcher.

### Phase 1.7: Fix test_build_model_variants.py
Update to test all 12 registry model types explicitly.

---

## 4. Implementation Order

```
Phase 0 → Phase 1.1 → Phase 1.2 → Phase 1.3 → Phase 1.4 → Phase 1.5 → Phase 1.6 → Phase 1.7
```

Each phase must pass verification (pytest) before proceeding.

---

## 5. Acceptance Criteria

1. All 34 existing tests pass
2. No stray test files outside `m2r/m2r/tests/`
3. New test files cover: config, swa, linear_attention, rope, mlp, moe, trainers, bench runners
4. test_build_model_variants.py tests all 12 registry model types
5. Total test count increases by at least 50 new tests
6. pytest runs clean with no warnings
