
# ============================================================================
# ARCHIVAL REVIEW — chunk-016.md
# Date: 2026-11-23
# Files: _profile_snapshot2.py, _profile_step.py
# ============================================================================

## Files Reviewed

### _profile_snapshot2.py
- **Purpose**: Profile `full_io_snapshot()` with real dataset batch (not random tensor)
- **Model**: SimCoTModel, d_model=128, n_layers=3, window=64
- **Data source**: `LittleCurriculum-Chat/math.parquet`
- **Key metric**: 5 full_io_snapshot calls with real data
- **Note**: Near-duplicate of `_profile_snapshot.py` (chunk 15), just uses real data batch instead of random tensor

### _profile_step.py
- **Purpose**: 4-phase step profiling (data → forward → backward → opt) with detailed per-phase timing
- **Model**: SimCoTModel, d_model=128, n_layers=3, window=64
- **Data source**: `LittleCurriculum-Chat/math.parquet`
- **Key metric**: Per-step breakdown (data/forward/backward/opt) over 10 steps
- **Note**: Similar to `_profile_full_step.py` (chunk 10) but with more granular timing (separate forward vs backward)

## Grounding Against Codebase (Source of Truth)

**full_io_snapshot**: Lives in `tinylab/train/snapshot.py`. Already integrated.
**TokenizedDataset**: Lives in `tinylab/data/dataset.py`. Already integrated.
**SimCoTModel/full_loss/swa_mask/AdamW**: All already integrated in `tinylab/`.

## Grounding Against Wiki (Source of Inspiration)

- `wiki/concepts/swa-full-context-audit.md` — Documents SWA architecture
- **MISSING**: No wiki page for `LittleCurriculum-Chat` dataset

## What can be integrated for reproduction:
- **SNAPSHOT WITH REAL DATA**: The `full_io_snapshot()` with real dataset batch is a useful refinement. **Action**: Include in `tinylab/bench/suites/bench_inference_latency.py` as a "real-data" mode.
- **GRANULAR STEP TIMING**: The 4-phase per-step timing (data/forward/backward/opt) is useful. **Action**: Include in `tinylab/bench/suites/bench_training_step.py`.
- **DATASET SOURCE**: The `LittleCurriculum-Chat/math.parquet` file needs documentation. **Action needed**: Create `wiki/concepts/littlecurriculum-chat-dataset.md`.

**Verdict:** Minor code integration. Both scripts refine existing profiling patterns. Move to `tinylab/bench/`. Document LittleCurriculum-Chat in the wiki.

## Summary for Chunk 16

| File | New Code to Integrate | Reproduction Actions |
|------|----------------------|---------------------|
| `_profile_snapshot2.py` | Snapshot profiler with real data → `tinylab/bench/suites/bench_inference_latency.py` | Document LittleCurriculum-Chat in wiki |
| `_profile_step.py` | 4-phase step profiler → `tinylab/bench/suites/bench_training_step.py` | Same wiki action |

**Action:** Move both files to `archive/` with this note as `archive/chunk-016.md`.
