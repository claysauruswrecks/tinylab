
# ============================================================================
# ARCHIVAL REVIEW — chunk-007.md
# Date: 2026-11-23
# Files: _profile_data5.py, _profile_data6.py
# ============================================================================

## Files Reviewed

### _profile_data5.py
- **Purpose**: 4-step data loading profiling (iteration → format → tokenize → yield)
- **Data source**: `LittleCurriculum-Chat/math.parquet` (HuggingFace snapshot `16eaf62`)
- **Tokenizer**: UnicodeTokenizer, vocab=16384, seq_length=4096
- **Key functions**: `TokenizedDataset.__init__()`, `_format_lc_row()`, `UnicodeTokenizer()`, `_process_batch()`

### _profile_data6.py
- **Purpose**: Throughput profiling at scale (100 + 1000 sequences)
- **Data source**: Same `LittleCurriculum-Chat/math.parquet`
- **Tokenizer**: UnicodeTokenizer, vocab=16384, seq_length=4096
- **Key metric**: tok/s throughput

## Grounding Against Codebase (Source of Truth)

**TokenizedDataset**: Lives in `tinylab/data/dataset.py`. Both scripts use the same modern implementation.
**UnicodeTokenizer**: Lives in `tinylab/data/tokenizer.py`. Both scripts use the same implementation.
**_process_batch**: Lives in `tinylab/data/dataset.py`. The batch processing logic is already integrated.

## Grounding Against Wiki (Source of Inspiration)

- `wiki/concepts/data-loading-reproducibility.md` — Documents data loading reproducibility practices
- `wiki/concepts/data-pipeline-review.md` — Documents data pipeline review process
- **MISSING**: No wiki page for `LittleCurriculum-Chat` dataset

## What can be integrated for reproduction:
- **4-STEP PROFILING METHODOLOGY**: The step-by-step breakdown (iteration → format → tokenize → yield) is a useful template for data pipeline profiling. **Action**: Move to `tinylab/bench/suites/bench_data_loading.py` as a 4-step profiling mode.
- **SCALED THROUGHPUT**: The 100/1000 sequence throughput measurement is useful for understanding data pipeline scaling. **Action**: Include in `tinylab/bench/suites/bench_data_loading.py` as a scaled throughput test.
- **DATASET SOURCE**: The `LittleCurriculum-Chat/math.parquet` file needs documentation. **Action needed**: Create `wiki/concepts/littlecurriculum-chat-dataset.md` with the exact parquet file path, column names, and statistics.
- **REPRODUCTION PACKAGE**: The wiki has data loading concepts but not the LittleCurriculum-Chat specifics. **Action**: Create the wiki page + YAML config for reproducible data loading benchmarks.

**Verdict:** Partial integration needed. Move the 4-step profiling methodology to `tinylab/bench/`. Document LittleCurriculum-Chat dataset in the wiki. Create YAML config for reproducible data loading benchmarks.

## Summary for Chunk 7

| File | New Code to Integrate | Reproduction Actions |
|------|----------------------|---------------------|
| `_profile_data5.py` | 4-step profiling → `tinylab/bench/suites/bench_data_loading.py` | Document LittleCurriculum-Chat dataset, create YAML config |
| `_profile_data6.py` | Scaled throughput → `tinylab/bench/suites/bench_data_loading.py` | Same wiki + config actions |

**Action:** Move both files to `archive/` with this note as `archive/chunk-007.md`.
