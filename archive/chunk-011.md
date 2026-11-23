
# ============================================================================
# ARCHIVAL REVIEW — chunk-011.md
# Date: 2026-11-23
# Files: _profile_full_step2.py, _profile_full_step3.py
# ============================================================================

## Files Reviewed

### _profile_full_step2.py
- **Purpose**: Near-duplicate of `_profile_full_step.py` — same 3-phase timing (data → fwd+bwd → opt)
- **Model**: SimCoTModel, d_model=128, n_layers=3, window=64
- **Data source**: `LittleCurriculum-Chat/math.parquet`
- **Note**: Identical to chunk 10's `_profile_full_step.py` (same methodology)

### _profile_full_step3.py
- **Purpose**: 4-phase timing with `_pad_to_fit` step added (data → pad → fwd+bwd → opt)
- **Model**: SimCoTModel, d_model=128, n_layers=3, window=64
- **Data source**: `LittleCurriculum-Chat/math.parquet`
- **Key addition**: `_pad_to_fit` timing from `tinylab/train/loop.py`

## Grounding Against Codebase (Source of Truth)

**SimCoTModel**: Lives in `tinylab/model/simcot_model.py`. Both scripts use the same model.
**_pad_to_fit**: Lives in `tinylab/train/loop.py`. Already integrated.
**ModelConfig/swa_mask/TokenizedDataset**: Same as chunk 10.

## Grounding Against Wiki (Source of Inspiration)

- `wiki/concepts/swa-full-context-audit.md` — Documents SWA architecture
- **MISSING**: No wiki page for `LittleCurriculum-Chat` dataset

## What can be integrated for reproduction:
- **4-PHASE PROFILING**: The `_pad_to_fit` addition is a useful refinement. **Action**: Include in `tinylab/bench/suites/bench_training_step.py` as an optional "with_padding" mode.
- **DATASET SOURCE**: The `LittleCurriculum-Chat/math.parquet` file needs documentation. **Action needed**: Create `wiki/concepts/littlecurriculum-chat-dataset.md`.
- **REPRODUCTION PACKAGE**: Create YAML config for reproducible profiling.

**Verdict:** Partial integration needed. The 4-phase profiler (with padding) is a useful refinement of chunk 10's 3-phase profiler. Move to `tinylab/bench/`. Document LittleCurriculum-Chat in the wiki.

## Summary for Chunk 11

| File | New Code to Integrate | Reproduction Actions |
|------|----------------------|---------------------|
| `_profile_full_step2.py` | None (duplicate of chunk 10) | No action |
| `_profile_full_step3.py` | 4-phase profiler with pad → `tinylab/bench/suites/bench_training_step.py` | Document LittleCurriculum-Chat, create YAML config |

**Action:** Move both files to `archive/` with this note as `archive/chunk-011.md`.
