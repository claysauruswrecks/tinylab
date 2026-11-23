
# ============================================================================
# ARCHIVAL REVIEW — chunk-021.md
# Date: 2026-11-23
# Files: _profile_bwd.py, _profile_create_training_batch.py
# ============================================================================

## Files Reviewed

### _profile_bwd.py
- **Purpose**: Profile forward+backward pass time (10 iterations)
- **Model**: SimCoTModel, d_model=128, n_layers=3, window=64
- **Key metric**: 10 forward+backward calls time

### _profile_create_training_batch.py
- **Purpose**: Profile `create_training_batch()` overhead (100 calls)
- **Data source**: `LittleCurriculum-Chat/math.parquet`
- **Key metric**: 100 create_training_batch calls time

## Grounding Against Codebase (Source of Truth)

**SimCoTModel.full_loss/swa_mask**: Already integrated in `tinylab/model/`.
**TokenizedDataset.create_training_batch**: Lives in `tinylab/data/dataset.py`. Already integrated.

## Grounding Against Wiki (Source of Inspiration)

- `wiki/concepts/swa-full-context-audit.md` — Documents SWA architecture
- **MISSING**: No wiki page for `LittleCurriculum-Chat` dataset

## What can be integrated for reproduction:
- **BACKWARD PROFILING**: The forward+backward timing is useful for understanding training bottleneck. **Action**: Include in `tinylab/bench/suites/bench_training_step.py` as a "backward" mode.
- **BATCH CREATION PROFILING**: The `create_training_batch()` overhead is useful for understanding data loading bottleneck. **Action**: Include in `tinylab/bench/suites/bench_dataloader.py` as a batch creation profiler.
- **DATASET SOURCE**: The `LittleCurriculum-Chat/math.parquet` file needs documentation. **Action needed**: Create `wiki/concepts/littlecurriculum-chat-dataset.md`.

**Verdict:** Minor code integration. Backward and batch creation profilers are useful bench additions. Document LittleCurriculum-Chat in the wiki.

## Summary for Chunk 21

| File | New Code to Integrate | Reproduction Actions |
|------|----------------------|---------------------|
| `_profile_bwd.py` | Backward profiler → `tinylab/bench/suites/bench_training_step.py` | Document LittleCurriculum-Chat in wiki |
| `_profile_create_training_batch.py` | Batch creation profiler → `tinylab/bench/suites/bench_dataloader.py` | Same wiki action |

**Action:** Move both files to `archive/` with this note as `archive/chunk-021.md`.
