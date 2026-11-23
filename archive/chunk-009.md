
# ============================================================================
# ARCHIVAL REVIEW — chunk-009.md
# Date: 2026-11-23
# Files: _profile_error.py, _profile_format.py
# ============================================================================

## Files Reviewed

### _profile_error.py
- **Purpose**: Debug forward pass error (idx/tgt shape + mask shape + full_loss)
- **Model**: SimCoTModel, d_model=128, n_layers=3, window=64
- **Key check**: Verify forward pass doesn't error

### _profile_format.py
- **Purpose**: Profile `_format_lc_row()` import overhead + full sequence throughput
- **Key finding**: `name_to_str` is imported every call (performance issue)
- **Data source**: `LittleCurriculum-Chat/math.parquet`
- **Key metric**: 8 format calls time + 10 sequences tok/s

## Grounding Against Codebase (Source of Truth)

**SimCoTModel**: Lives in `tinylab/model/simcot_model.py`. Both scripts use the same model.
**swa_mask**: Lives in `tinylab/model/swa.py`. Used in `_profile_error.py`.
**TokenizedDataset**: Lives in `tinylab/data/dataset.py`. Used in `_profile_format.py`.
**_format_lc_row**: Lives in `tinylab/data/dataset.py`. The import-every-call issue is a known performance bug — the import should be at module level.
**name_to_str**: Lives in `tinylab/data/special_tokens.py`. Used in `_format_lc_row`.

## Grounding Against Wiki (Source of Inspiration)

- `wiki/concepts/data-loading-reproducibility.md` — Documents data loading reproducibility practices
- **MISSING**: No wiki page for `LittleCurriculum-Chat` dataset

## What can be integrated for reproduction:
- **FORMAT IMPORT BUG FIX**: `_profile_format.py` documents that `name_to_str` is imported every call to `_format_lc_row()`. This is a performance bug — the import should be at module level. **Action needed**: Verify this is fixed in the current codebase. If not, move the fix to `tinylab/data/dataset.py`.
- **DATASET SOURCE**: The `LittleCurriculum-Chat/math.parquet` file needs documentation. **Action needed**: Create `wiki/concepts/littlecurriculum-chat-dataset.md`.

**Verdict:** Minor code fix potential (import at module level). Check if already fixed. No major code to integrate.

## Summary for Chunk 9

| File | New Code to Integrate | Reproduction Actions |
|------|----------------------|---------------------|
| `_profile_error.py` | None (debug script) | No action |
| `_profile_format.py` | Check if `name_to_str` import fix needed in `tinylab/data/dataset.py` | Document LittleCurriculum-Chat in wiki |

**Action:** Move both files to `archive/` with this note as `archive/chunk-009.md`.
