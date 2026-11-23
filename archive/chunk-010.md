
# ============================================================================
# ARCHIVAL REVIEW — chunk-010.md
# Date: 2026-11-23
# Files: _profile_full_loss.py, _profile_full_step.py
# ============================================================================

## Files Reviewed

### _profile_full_loss.py
- **Purpose**: Profile `model.full_loss()` + backward pass throughput
- **Model**: SimCoTModel, d_model=128, n_layers=3, window=64
- **Key metric**: 10 full_loss calls time + tok/s throughput

### _profile_full_step.py
- **Purpose**: Full training step profiling with real data (data → fwd+bwd → opt)
- **Model**: SimCoTModel, d_model=128, n_layers=3, window=64
- **Data source**: `LittleCurriculum-Chat/math.parquet`
- **Key metric**: Step timing breakdown + avg throughput

## Grounding Against Codebase (Source of Truth)

**SimCoTModel**: Lives in `tinylab/model/simcot_model.py`. Both scripts use the same model.
**ModelConfig**: Lives in `tinylab/config.py`. Both scripts use the same config.
**swa_mask**: Lives in `tinylab/model/swa.py`. Used in both scripts.
**TokenizedDataset**: Lives in `tinylab/data/dataset.py`. Used in `_profile_full_step.py`.
**full_loss()**: Lives in `tinylab/model/simcot_model.py`. The forward+backward timing is already measured in the bench harness.

## Grounding Against Wiki (Source of Inspiration)

- `wiki/concepts/swa-full-context-audit.md` — Documents SWA architecture
- `wiki/concepts/banded-swa.md` — Documents SWA masking strategy
- **MISSING**: No wiki page for full training step profiling results

## What can be integrated for reproduction:
- **FULL LOSS PROFILING**: The `full_loss()` + backward timing is a useful benchmark. **Action**: Move to `tinylab/bench/suites/bench_latency_profile.py` as a general-purpose forward+backward profiler.
- **FULL STEP PROFILING**: The 3-phase timing (data → fwd+bwd → opt) is a useful template. **Action**: Move to `tinylab/bench/suites/bench_training_step.py`.
- **DATASET SOURCE**: The `LittleCurriculum-Chat/math.parquet` file needs documentation. **Action needed**: Create `wiki/concepts/littlecurriculum-chat-dataset.md`.
- **REPRODUCTION PACKAGE**: The wiki has architecture docs but not the exact config + profiling methodology. **Action**: Create YAML config for reproducible profiling.

**Verdict:** Partial integration needed. Move both profiling methodologies to `tinylab/bench/`. Document LittleCurriculum-Chat in the wiki. Create YAML config for reproducible profiling.

## Summary for Chunk 10

| File | New Code to Integrate | Reproduction Actions |
|------|----------------------|---------------------|
| `_profile_full_loss.py` | full_loss profiler → `tinylab/bench/suites/bench_latency_profile.py` | Document LittleCurriculum-Chat in wiki, create YAML config |
| `_profile_full_step.py` | 3-phase step profiler → `tinylab/bench/suites/bench_training_step.py` | Same wiki + config actions |

**Action:** Move both files to `archive/` with this note as `archive/chunk-010.md`.
