
# ============================================================================
# ARCHIVAL REVIEW — chunk-020.md
# Date: 2026-11-23
# Files: _benchmark_simcot3.py, _debug_suite5.py
# ============================================================================

## Files Reviewed

### _benchmark_simcot3.py
- **Purpose**: Benchmark 3 SimCoT configurations (d=128/l=3/w=64, d=256/l=1/w=64, d=256/l=1/w=128)
- **Model**: SimCoTModel with SWA layers
- **Key metric**: Throughput comparison across 3 model sizes
- **Note**: Near-duplicate of `_benchmark_simcot.py` (chunk 2) — same methodology

### _debug_suite5.py
- **Purpose**: Debug script for Suite 5 trainers — tests StarTrainer, TPTTrainer, QuietStarTrainer, GRPOTrainer, CriticFreeRLTrainer, ScoreCenter
- **Model**: Tiny model (d_model=16, n_layers=1, vocab=64, layer_types=("lin",))
- **Key check**: Each trainer's `train_iteration` or `train_step` works with minimal setup

## Grounding Against Codebase (Source of Truth)

**SimCoTModel/swa_mask**: Already integrated in `tinylab/model/`.
**StarTrainer/TPTTrainer/QuietStarTrainer/GRPOTrainer/CriticFreeRLTrainer/ScoreCenter**: All already integrated in `tinylab/training/`.

## Grounding Against Wiki (Source of Inspiration)

- `wiki/concepts/swa-full-context-audit.md` — Documents SWA architecture
- **MISSING**: No wiki page for RL trainers (StarTrainer, GRPO, etc.)

## What can be integrated for reproduction:
- **SIMCOT BENCHMARK**: Already covered in chunk 2. No further action needed.
- **DEBUG SUITE 5**: This is a valuable trainer integration test. **Action**: Convert to `tinylab/tests/test_trainers.py` as a trainer smoke test suite.

**Verdict:** Trainer smoke test is a useful addition. Convert `_debug_suite5.py` to a proper test.

## Summary for Chunk 20

| File | New Code to Integrate | Reproduction Actions |
|------|----------------------|---------------------|
| `_benchmark_simcot3.py` | None (duplicate of chunk 2) | No action |
| `_debug_suite5.py` | Trainer smoke test → `tinylab/tests/test_trainers.py` | Add trainer wiki pages |

**Action:** Move both files to `archive/` with this note as `archive/chunk-020.md`.

**Completed (2026-11-23):** Trainer smoke test converted to `tinylab/tests/test_trainers.py` (6 passed, 1 skipped).
