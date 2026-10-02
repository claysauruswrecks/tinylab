# Phase 10 Full Grid — Review Notes

**Date:** 2026-09-26
**Reviewer:** parent

## File Inventory

| File | Exists | Lines | Notes |
|------|--------|-------|-------|
| `bench/launch.py` | YES | 329 | Experiment launcher — reads YAML, builds CLI args, runs experiments |
| `bench/experiments_grid.yaml` | YES | ~47K | 266 experiments across all model types |
| `bench/experiments.yaml` | YES | 3K | 31 experiments (smaller set, used by default launch) |
| `bench/looping_benchmark.py` | YES | 54 | Phase 5 helper (stored-param comparison, not training) |

## Phase 0 Review (Plan vs Code)

### `launch.py`
- Reads YAML experiment configs correctly
- Builds CLI args for all model types: v0, v0-coconut, v0-fprm, v0-looped-sandwich, v0-advanced, v1, v2
- Supports all flags: --d-model, --n-layers, --window, --coconut, --fprm, --reasoning-mode, --lr, etc.
- W&B project naming: `{project}-{tokens}m-{timestamp}`
- Sequential execution via `os.system()` — safe, no parallelism needed

### `experiments_grid.yaml`
- 266 experiments covering all model types
- Covers all architectures: baseline v0, coconut (Phase 7), fprm (Phase 9), sandwich (Phase 8)
- Includes reasoning-mode, lr-sweep, arithmetic, and worked variants
- Each experiment specifies model type + all required params

### Dry-Run Validation
- All 266 experiments produce valid CLI args
- No model_type errors
- All flags map correctly to train.py args

## Verdict: PROCEED TO PHASE 2

Grid infrastructure is complete and validated. All experiments produce valid commands.
