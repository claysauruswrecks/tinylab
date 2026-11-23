
# ============================================================================
# ARCHIVAL REVIEW — chunk-006.md
# Date: 2026-11-23
# Files: _profile_data3.py, _profile_data4.py
# ============================================================================

## Files Reviewed

### _profile_data3.py
- **Purpose**: Data exploration — text length statistics for problem/solution/answer columns
- **Data source**: `LittleCurriculum-Chat/math.parquet` (HuggingFace snapshot `16eaf62`)
- **Analysis**: Column length distributions (describe()), total text length stats

### _profile_data4.py
- **Purpose**: Data exploration — column presence checks (problem/solution/answer vs messages)
- **Data source**: Same `LittleCurriculum-Chat/math.parquet`
- **Analysis**: Row counts by column presence, sample row inspection

## Grounding Against Codebase (Source of Truth)

**TokenizedDataset**: Lives in `tinylab/data/dataset.py`. The dataset handles both `problem/solution/answer` and `messages` column formats.
**No code integration needed**: These scripts are pure data exploration (pandas reads + stats). They don't contain any reusable code — just ad-hoc data statistics.

## Grounding Against Wiki (Source of Inspiration)

- `wiki/concepts/data-loading-reproducibility.md` — Documents data loading reproducibility practices
- `wiki/concepts/data-pipeline-review.md` — Documents data pipeline review process
- `wiki/concepts/nemotron-datasets.md` — Documents Nemotron dataset family
- **MISSING**: No wiki page for `LittleCurriculum-Chat` dataset (the actual data source used)

## What can be integrated for reproduction:
- **DATA STATISTICS**: The text length stats (problem/solution/answer distributions) are useful metadata for understanding the dataset. **Action**: Add these statistics to a wiki page for LittleCurriculum-Chat dataset (row count, column distribution, text length percentiles).
- **DATASET SOURCE**: The parquet file path and HuggingFace repo need documentation. **Action needed**: Create `wiki/concepts/littlecurriculum-chat-dataset.md` with the exact parquet file path, column names, and statistics.
- **REPRODUCTION PACKAGE**: The wiki has data loading concepts but not the LittleCurriculum-Chat specifics. **Action**: Create the wiki page with the dataset source URL, parquet path, and text length stats.

**Verdict:** No code to integrate. These are pure data exploration scripts with no reusable code. The statistics they produced (text length distributions, column presence counts) should be captured in a wiki page for the LittleCurriculum-Chat dataset.

## Summary for Chunk 6

| File | New Code to Integrate | Reproduction Actions |
|------|----------------------|---------------------|
| `_profile_data3.py` | None | Add text length stats to LittleCurriculum-Chat wiki page |
| `_profile_data4.py` | None | Add column presence stats to LittleCurriculum-Chat wiki page |

**Action:** Move both files to `archive/` with this note as `archive/chunk-006.md`.
