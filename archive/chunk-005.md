
# ============================================================================
# ARCHIVAL REVIEW — chunk-005.md
# Date: 2026-11-23
# Files: _profile_data.py, _profile_data2.py
# ============================================================================

## Files Reviewed

### _profile_data.py
- **Purpose**: Profile TokenizedDataset creation + data loading + `_format_lc_row()` latency
- **Data source**: `LittleCurriculum-Chat/math.parquet` (HuggingFace snapshot `16eaf62`)
- **Tokenizer**: UnicodeTokenizer, vocab=16384, seq_length=4096
- **Key functions**: `TokenizedDataset.__init__()`, `TokenizedDataset._format_lc_row()`

### _profile_data2.py
- **Purpose**: Profile dataset iteration (raw parquet → dict) → `_format_lc_row()` → tokenizer call
- **Data source**: Same `LittleCurriculum-Chat/math.parquet`
- **Tokenizer**: UnicodeTokenizer, vocab=16384
- **Key functions**: `TokenizedDataset.__init__()`, `TokenizedDataset._format_lc_row()`, `UnicodeTokenizer()`

## Grounding Against Codebase (Source of Truth)

**TokenizedDataset**: Lives in `tinylab/data/dataset.py`. Both scripts use the same modern implementation. No changes needed.
**UnicodeTokenizer**: Lives in `tinylab/data/tokenizer.py`. Both scripts use the same implementation. No changes needed.
**_format_lc_row**: Lives in `tinylab/data/dataset.py`. The function is already integrated.

## Grounding Against Wiki (Source of Inspiration)

- `wiki/concepts/data-loading-reproducibility.md` — Documents data loading reproducibility practices
- `wiki/concepts/data-pipeline-review.md` — Documents data pipeline review process
- `wiki/concepts/nemotron-datasets.md` — Documents Nemotron dataset family
- **MISSING**: No wiki page for `LittleCurriculum-Chat` dataset (the actual data source used)

## What can be integrated for reproduction:
- **BENCHMARK METHODOLOGY**: The three-phase profiling (dataset creation → iteration → format call → tokenizer) is a useful template for data pipeline profiling. **Action**: Move to `tinylab/bench/suites/bench_data_loading.py` with configurable B, T, and data_source params.
- **DATASET SOURCE**: The `LittleCurriculum-Chat/math.parquet` file is a HuggingFace dataset. The wiki documents Nemotron but NOT LittleCurriculum-Chat. **Action needed**: Add a wiki page for LittleCurriculum-Chat dataset with exact config and parquet file path.
- **REPRODUCTION PACKAGE**: The wiki has data loading concepts but not the exact recipe. **Action**: Create a YAML config for data loading benchmarks (tokenizer_type, vocab_size, seq_length, data_file) so others can reproduce the throughput numbers.

**Verdict:** Partial integration needed. Move the profiling methodology to `tinylab/bench/`. Document LittleCurriculum-Chat dataset in the wiki. Create a YAML config for reproducible data loading benchmarks.

## Summary for Chunk 5

| File | New Code to Integrate | Reproduction Actions |
|------|----------------------|---------------------|
| `_profile_data.py` | Profiling methodology → `tinylab/bench/suites/bench_data_loading.py` | Document LittleCurriculum-Chat dataset in wiki, create YAML config |
| `_profile_data2.py` | (same as above — two scripts profile same thing) | Same wiki + config actions |

**Action:** Move both files to `archive/` with this note as `archive/chunk-005.md`.
