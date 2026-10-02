# M2R OSS Refactor Plan (v3)

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Freshen the stale v2 dry-up plan against current code, then execute test consolidation, wiki hygiene, and OSS readiness tasks so the repo is clean enough for public release. Junior engineers should be able to read, run, and modify the code without decoding 30+ stale plans or a 150K-char monolith.

**Architecture:** The m2r project has grown from the v2 plan's snapshot to 2376-line train.py, 35 pytest files, 10 standalone bench scripts, 150 wiki pages, 6 YAML experiment files, and 40+ plans in `.hermes/plans/`. The old DRY refactor (LAYER_VARIANTS table, model_kwargs rename, top-level launcher shim) was already applied. What remains: test consolidation, grid.py extraction, wiki cleanup, bench script consolidation, OSS scaffolding (README, LICENSE, .gitignore), and plan archive.

**Tech Stack:** Python 3.14, PyTorch 2.14, pytest 9.1, uv, PyYAML, markdown/wiki

**Status:** PENDING

**Plan slug:** `2026-10-02_v3-m2r-oss-refactor`

**Repo root:** `/Users/couchetard/openagent-workspace/private/littlemachines`

**Code root:** `/Users/couchetard/openagent-workspace/private/littlemachines/m2r`

---

## Execution tracking

| Phase | Status | Commit |
|-------|--------|--------|
| 0 Plan review | pending | |
| 1.1 Move root smoke tests to pytest | pending | |
| 1.2 Consolidate bench scripts to pytest | pending | |
| 1.3 Extract grid.py suites | pending | |
| 2.1 Archive stale plans | pending | |
| 2.2 Add OSS scaffolding (README, LICENSE, .gitignore) | pending | |
| 2.3 Fix wiki inconsistencies | pending | |
| 3 Refactor review | pending | |
| 4 Refactor implementation | pending | |
| Handoff | pending | |

---

## Phase 0: Plan Review

**Objective:** Verify this plan against actual source code before implementation.

**Review subagent instructions:**

1. Read `m2r/m2r/train.py` — confirm 2378 lines, `LAYER_VARIANTS` at lines 128-143 (15 keys), `build_model` at lines 165-296, `--model` choices at line 1918. Confirm 12 direct `elif model_type ==` checks (v0, v1, v2, hybrid, v0-looped-sandwich, v0-coconut, v0-fprm, v0-rlt, lotus, codi, simcot, composition) plus 1 `in LAYER_VARIANTS` lookup.

2. Read `m2r/m2r/bench/grid.py` — confirm 3185 lines, 18 suites (Suite 1 through Suite 18), inline code with wall-time cap.

3. Read `m2r/test_stored_params.py` — confirm it is a standalone smoke test (not pytest, no `def test_` functions).

4. Read `m2r/test_suite4_composition.py` — confirm it duplicates Suite 4 logic from grid.py (tests 15+ model types).

5. Read all bench scripts in `m2r/m2r/bench/`: `bench_v1.py`, `bench_v1_model.py`, `bench_v1_tokenizers.py`, `bench_layers.py`, `bench_speed.py`, `model_variants.py`, `precision_scan.py`, `model_bench.py`, `certification_bench.py`, `grid_bench.py`. Confirm each is standalone (not imported by grid.py).

6. Read `m2r/m2r/bench/launch.py` — confirm 409 lines, has `build_train_args`, top-level shim exists.

7. Check wiki pages: count actual pages per directory, verify index total, check for frontmatter issues and TODO markers.

8. Check `.hermes/plans/` — count active vs. completed plans, identify stale ones.

9. Verify `m2r/pyproject.toml` has `pytest>=9.1.1` and `hf>=1.33.0`.

10. Check if README.md exists at `m2r/README.md`.

11. Check if LICENSE exists at `m2r/LICENSE`.

12. Verify `m2r/.gitignore` covers `.venv/`, `checkpoints/`, `*.pt`, `wandb/`, `*.log`, `.env`.

**Write findings to:** `.hermes/plans/2026-10-02_v3-m2r-oss-refactor_review_notes.md`

**Criteria checklist:**
- [ ] train.py confirmed as 2378 lines with LAYER_VARIANTS (15 keys) + 12 elif branches
- [ ] grid.py confirmed as 3185 lines with 18 suites
- [ ] test_stored_params.py confirmed as non-pytest smoke test
- [ ] test_suite4_composition.py confirmed as duplicate of Suite 4
- [ ] 10 bench scripts confirmed as standalone
- [ ] launch.py confirmed as 409 lines with build_train_args
- [ ] Wiki page counts verified (23 entities, 124 concepts, 2 comparisons, 1 query = 150 total)
- [ ] Index total page count verified (says 123, actual 150)
- [ ] 40+ plans in .hermes/plans/ confirmed
- [ ] README.md confirmed missing
- [ ] LICENSE confirmed missing
- [ ] .gitignore confirmed present with correct patterns

**Do not edit product code in Phase 0.**

---

## Phase 1: Test Consolidation

### Task 1.1: Move root smoke tests into pytest

**Objective:** Convert `test_stored_params.py` and `test_suite4_composition.py` into proper pytest classes in `m2r/m2r/tests/`.

**Files:**
- **Create:** `m2r/m2r/tests/test_suite4_smoke.py` — Convert `test_suite4_composition.py` into pytest class with parametrized model tests
- **Create:** `m2r/m2r/tests/test_stored_params.py` — Convert `test_stored_params.py` into pytest class
- **Delete:** `m2r/test_suite4_composition.py`
- **Delete:** `m2r/test_stored_params.py`

**Code:** Convert the existing standalone scripts to pytest classes. Each model in `_make_model()` becomes a parametrized test. Use `_min_cfg()` from `m2r.bench.min_cfg_factory`. The `test_stored_params.py` verifies `model.stored_params() == sum(p.numel() for p in model.parameters())` for all model types.

**Verification:** `cd /Users/couchetard/openagent-workspace/private/littlemachines/m2r && .venv/bin/python3 -m pytest m2r/tests/test_suite4_smoke.py m2r/tests/test_stored_params.py --collect-only -q` — should discover all tests from both files.

**Constraints:**
- Do NOT change the model instantiation logic — only restructure into pytest
- Keep the same model names and composition hierarchy
- Use `os.environ['TORCH_COMPILE_DISABLE'] = '1'` at module level

### Task 1.2: Consolidate bench scripts into pytest

**Objective:** Move all 10 standalone bench scripts into `m2r/m2r/tests/` as proper pytest modules.

**Files:**
- **Create:** `m2r/m2r/tests/test_bench_v1.py` — Convert `m2r/bench/bench_v1.py`
- **Create:** `m2r/m2r/tests/test_bench_v1_model.py` — Convert `m2r/bench/bench_v1_model.py`
- **Create:** `m2r/m2r/tests/test_bench_v1_tokenizers.py` — Convert `m2r/bench/bench_v1_tokenizers.py`
- **Create:** `m2r/m2r/tests/test_bench_layers.py` — Convert `m2r/bench/bench_layers.py`
- **Create:** `m2r/m2r/tests/test_bench_speed.py` — Convert `m2r/bench/bench_speed.py`
- **Create:** `m2r/m2r/tests/test_model_variants.py` — Convert `m2r/bench/model_variants.py`
- **Create:** `m2r/m2r/tests/test_precision_scan.py` — Convert `m2r/bench/precision_scan.py`
- **Create:** `m2r/m2r/tests/test_model_bench.py` — Convert `m2r/bench/model_bench.py`
- **Create:** `m2r/m2r/tests/test_certification_bench.py` — Convert `m2r/bench/certification_bench.py`
- **Create:** `m2r/m2r/tests/test_grid_bench.py` — Convert `m2r/bench/grid_bench.py`

**Code:** Each bench script becomes a pytest module. Bench-specific functions become test functions. Timing measurements become assertions (tolerance-based, not exact). Bench CSV output writes to temp files.

**Verification:** `cd /Users/couchetard/openagent-workspace/private/littlemachines/m2r && .venv/bin/python3 -m pytest m2r/tests/test_bench_v1.py m2r/tests/test_bench_layers.py m2r/tests/test_bench_speed.py --collect-only -q`

**Constraints:**
- Bench scripts have timing assertions — use `pytest.approx()` with tolerance
- Keep bench CSV output logic but write to temp files
- Do NOT break existing bench CSV format

### Task 1.3: Extract grid.py suites into modular suite functions

**Objective:** Break the 3185-line `grid.py` into a thin orchestrator + 18 suite modules.

**Files:**
- **Create:** `m2r/m2r/bench/suites/__init__.py`
- **Create:** `m2r/m2r/bench/suites/_shared.py` — Shared helpers (`_v0_cfg`, `_v1_cfg`, `_make_model`, `_build_mask`, `_run_minimal`, `_pin_cpu`)
- **Create:** `m2r/m2r/bench/suites/suite_1_grid.py` — Suite 1: Grid Benchmark (v0 vs v1)
- **Create:** `m2r/m2r/bench/suites/suite_2_certification.py` — Suite 2: Certification Benchmark
- **Create:** `m2r/m2r/bench/suites/suite_3_transformer.py` — Suite 3: BPE Vulnerability
- **Create:** `m2r/m2r/bench/suites/suite_4_architecture.py` — Suite 4: Model Architecture
- **Create:** `m2r/m2r/bench/suites/suite_5_training.py` — Suite 5: Training Methods
- **Create:** `m2r/m2r/bench/suites/suite_6_optimization.py` — Suite 6: Optimization Features
- **Create:** `m2r/m2r/bench/suites/suite_7_loss.py` — Suite 7: Loss Functions
- **Create:** `m2r/m2r/bench/suites/suite_8_elicitation.py` — Suite 8: Elicitation Playbook
- **Create:** `m2r/m2r/bench/suites/suite_9_moe.py` — Suite 9: MoE / Expert Routing
- **Create:** `m2r/m2r/bench/suites/suite_10_loopblock.py` — Suite 10: LoopBlock / Deep Recursion
- **Create:** `m2r/m2r/bench/suites/suite_11_v2_hybrid.py` — Suite 11: V2 + Hybrid Models
- **Create:** `m2r/m2r/bench/suites/suite_12_precision.py` — Suite 12: Precision Scan
- **Create:** `m2r/m2r/bench/suites/suite_13_speed.py` — Suite 13: Speed Benchmark
- **Create:** `m2r/m2r/bench/suites/suite_14_components.py` — Suite 14: Component Benchmarks
- **Create:** `m2r/m2r/bench/suites/suite_15_data.py` — Suite 15: Data Pipeline
- **Create:** `m2r/m2r/bench/suites/suite_16_4axis.py` — Suite 16: 4-Axis Component Benchmarks
- **Create:** `m2r/m2r/bench/suites/suite_17_composed.py` — Suite 17: Composed Models
- **Create:** `m2r/m2r/bench/suites/suite_18_training_grid.py` — Suite 18: Training Grid
- **Modify:** `m2r/m2r/bench/grid.py` — Replace inline suite code with imports from `m2r.bench.suites`

**Code:** Extract each suite's code block from grid.py (identified by `# Suite N:` comments) into its own file. Each file exports a `run(dry_run=True, **kwargs) -> dict` function. The `run_all()` function in grid.py imports and calls each suite. Shared helpers move to `_shared.py`.

**Verification:** `cd /Users/couchetard/openagent-workspace/private/littlemachines/m2r && .venv/bin/python3 -m m2r.bench.grid --dry-run` — should produce same output as before.

**Constraints:**
- Each suite function signature: `run(dry_run=True, **kwargs) -> dict`
- Shared helpers move to `m2r/bench/suites/_shared.py`
- Do NOT change suite logic — only extract
- Keep the wall-time cap logic in `run_all()`

---

## Phase 2: OSS Readiness

### Task 2.1: Archive stale plans

**Objective:** Move completed/stale plans to `.hermes/plans/archive/` so new contributors see only relevant plans.

**Files:**
- **Move:** All completed plans to `.hermes/plans/archive/`
- **Keep active:** `2026-10-02_v3-m2r-oss-refactor.md` (this plan), `TEMPLATE_plan.md`

**Logic:** Plans with "Status: COMPLETE" in their frontmatter or handoff files that exist are done. Plans from Sep 25-29 with handoff/refactor_plan files are complete. Plans from Sep 28-30 that reference completed phases are done.

**Verification:** List files in `.hermes/plans/` and `.hermes/plans/archive/` — only active plans should remain in the root.

### Task 2.2: Add OSS scaffolding

**Objective:** Create the files every OSS project needs.

**Files:**
- **Create:** `m2r/README.md` — Project overview, architecture diagram, quick start, training commands, benchmark commands, model variants table, test commands
- **Create:** `m2r/LICENSE` — MIT License (standard OSS)
- **Modify:** `m2r/.gitignore` — Add `checkpoints/`, `wandb/`, `*.log`, `.env`, `data/`, `results/`, `logs/`

**README.md structure:**
```markdown
# M2R — Tiny Reasoning Models

M2R is a research codebase for training tiny causal language models on single-core AMX hardware. It covers model architectures (v0-v2, hybrid, coconut, FPRM, RLT, LOTUS, CODI, SimCoT), training methods (TPT, Quiet-STaR, GRPO, Critic-Free RL), and a 18-suite benchmark harness.

## Quick Start

```bash
cd m2r
uv sync
uv run python -m m2r.bench.launch --dry-run
uv run python -m pytest m2r/tests/ -q
```

## Architecture

- `train.py` — CLI entry point, build_model table, 12 model types + 15 layer variants
- `bench/grid.py` — 18-suite benchmark harness (extracted to `bench/suites/`)
- `bench/launch.py` — YAML experiment launcher
- `m2r/model/` — Model implementations (v0, v1, v2, hybrid, coconut, fprm, rlt, lotus, codi, simcot, composition)
- `m2r/tokenizer/` — Tokenizers (AMX BPE, Unicode, ByteTokenizer, ClosedVocab)
- `m2r/tests/` — 35+ pytest test modules

## Model Variants

| Model | Description |
|-------|-------------|
| v0 | Base causal LM with SWA |
| v1 | V1Config with latent dimensions |
| v2 | V2Model |
| hybrid | HybridModel |
| v0-allswa* | 15 all-SWA layer variants (LAYER_VARIANTS table) |
| v0-looped-sandwich | SandwichModel with LoopBlock |
| v0-coconut | Coconut latent token looping |
| v0-fprm | FPRM fixed-point adaptive halting |
| v0-rlt | RLTModel recurrent decoder |
| lotus | LOTUS latent-CoT |
| codi | CODI latent-CoT |
| simcot | SimCoT GRU readout |
| composition | CompositionModel (BestBlock + ChainPool + SpecRouter) |

## Benchmarks

```bash
uv run python -m m2r.bench.launch --dry-run          # Dry run all experiments
uv run python -m m2r.bench.grid --dry-run             # Run all 18 suites
uv run python -m pytest m2r/tests/ -q                 # Run all tests
```

## Testing

```bash
uv run python -m pytest m2r/tests/ -q                 # All tests
uv run python -m pytest m2r/tests/test_build_model_variants.py -v  # Model variants
```

## License

MIT License — see LICENSE file.
```

**Verification:** `cat m2r/README.md | head -5` — should show frontmatter or title. `cat m2r/LICENSE | head -3` — should show MIT.

### Task 2.3: Fix wiki inconsistencies

**Objective:** Clean up wiki pages that are stale or inconsistent.

**Files:**
- **Modify:** `wiki/index.md` — Update "Total pages: 123" to "Total pages: 150"
- **Modify:** `wiki/concepts/concurrent-training-inference-l3.md` — Has real content but marked TODO. Change `type: query` to `type: concept`, remove TODO marker
- **Modify:** `wiki/concepts/dataset-engineering-lexical-graph.md` — Has real content but marked TODO. Change `type: query` to `type: concept`, remove TODO marker
- **Modify:** `wiki/concepts/layer-variant-cycling.md` — Has real content but marked TODO. Remove TODO marker, fix frontmatter (double `---`)

**Verification:** Re-run wiki health check — all pages should have valid frontmatter, no TODO markers, index count matches.

---

## Phase 3: Refactor Review

**Objective:** After all implementation phases, dispatch a refactor review subagent to read ALL modified files and check for:
- Duplication between extracted suite functions
- Dead code in grid.py remnants
- Inconsistent function signatures across suites
- Missing imports or circular dependencies
- Test coverage gaps created by restructuring

**Write findings to:** `.hermes/plans/2026-10-02_v3-m2r-oss-refactor_refactor_plan.md`

---

## Phase 4: Refactor Implementation

**Objective:** Apply residual nits found in refactor review. Re-run all verification checks.

**Write handoff to:** `.hermes/plans/2026-10-02_v3-m2r-oss-refactor_refactor_handoff.md`

---

## Handoff

**Final checklist:**
- [ ] `test_stored_params.py` and `test_suite4_composition.py` moved to `m2r/tests/` as proper pytest
- [ ] 10 standalone bench scripts moved to `m2r/tests/` as pytest modules
- [ ] `grid.py` refactored: 3185 lines → thin orchestrator + 18 suite modules + `_shared.py`
- [ ] Stale plans archived to `.hermes/plans/archive/`
- [ ] README.md created with architecture overview, model variants table, quick start
- [ ] LICENSE created (MIT)
- [ ] .gitignore updated
- [ ] Wiki index page count corrected (150)
- [ ] 3 TODO query pages converted to concept pages
- [ ] All pytest tests discoverable: `pytest --collect-only -q` shows all tests
- [ ] `grid --dry-run` produces same output as before
- [ ] Git commit with all changes

**Key findings to track:**
- train.py grew from ~1000 lines (Sep 25) to 2378 lines — 12 model types + 15 layer variants
- bench/ grew from 5 standalone scripts to 10
- Wiki grew from 102 pages to 150 pages (index says 123, actual 150)
- 35 pytest test files exist (grew from 26 in v2 plan)
- 40+ plans in `.hermes/plans/` — need archival
- No README.md or LICENSE — not OSS-ready
- Old DRY refactor (LAYER_VARIANTS, model_kwargs, launcher shim) was already applied
- LAYER_VARIANTS has 15 keys (grew from 14 in old plan — added v0-allswa-4l)

**Next steps:** After this plan completes, run the full test suite on a development machine to verify all tests pass. Consider adding CI configuration (GitHub Actions) for automated test runs on PR.

---

## Key Findings / Gotchas

- [ ] LAYER_VARIANTS has 15 keys (not 14 as in old plan) — `v0-allswa-4l` was added
- [ ] train.py has 12 direct `elif model_type ==` checks + 1 `in LAYER_VARIANTS` lookup
- [ ] CLI choices at line 1918 explicitly lists all model types including non-LAYER_VARIANTS ones
- [ ] bench/ has 26 items (was 10 in old plan) — includes CSV outputs, logs, grid_bench.py
- [ ] m2r/m2r/model/ has 28 items (was much smaller in old plan) — coconut, fprm, rlt, lotus, codi, simcot, composition all added
- [ ] m2r/m2r/data/ has 12 items — local data, synthetic data, tokenizer data
- [ ] m2r/m2r/elicitation/ has 5 items — tracer/filter/retrain loop
- [ ] m2r/m2r/tokenizer/ has 1 item — ByteTokenizer
- [ ] m2r/m2r/training/ has 1 item — trainer classes
- [ ] 6 YAML experiment files total (17 + 0 + 0 + 0 + 0 + 0 experiments by name pattern — others may use different format)
- [ ] test_stored_params.py and test_suite4_composition.py still at root level (not yet moved)
- [ ] No README.md, no LICENSE — not OSS-ready
- [ ] .hermes/plans/ has 40+ files — need archival

---

## Git History

```
HEAD: c0fd3baa264763f07a38ac1402171f7091be8a15 (add train-all-smoke target)
Branch: main
Commits since Sep 25: 80+ (train-all, RLT grid, snapshot logging, PUA markers, special tokens, WandB fixes, tokenizer improvements)
```

---

## To Pass to Next Agent

1. [ ] Phase 0 review notes must exist before any code edit
2. [ ] Test consolidation first (smoke tests → bench scripts → grid.py extraction)
3. [ ] Then OSS scaffolding (README, LICENSE, .gitignore, plan archive, wiki cleanup)
4. [ ] Parent verifies pytest after each task
5. [ ] After handoff, the repo should be OSS-ready
