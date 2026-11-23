# Chunk 1: _benchmark_data.py + _benchmark_parquet.py

## File 1: scripts/_benchmark_data.py

**What it does:** Benchmarks data loading throughput for TokenizedDataset with a JSONL file (nemotron-logic.jsonl). Measures:
1. TokenizedDataset creation + 10-sequence iteration speed (tok/s)
2. `_format_lc_row` call latency (100 iterations)

**What's already in the codebase:** 
- `TokenizedDataset` class in `tinylab/data/dataset.py` fully implements this. The `_format_lc_row` method (line 681) is the same method being benchmarked. The dataset loading loop is identical.
- Tests in `tinylab/tests/test_format_lc_row.py` and `tinylab/tests/test_dataset_processing.py` verify `_format_lc_row` correctness.
- `tinylab/tests/test_integration.py` line 114-115 tests `_format_lc_row` output.

**What's already in the wiki:**
- `wiki/concepts/data-pipeline-review.md` documents the full data flow: Raw Dataset → `_format_lc_row` → tokenization → buffer → yield. Confirms `_format_lc_row` produces PUA-delimited formatted text.
- `wiki/concepts/data-loading-reproducibility.md` documents streaming, shuffle, and DataLoader patterns.
- `wiki/concepts/nemotron-datasets.md` documents the Nemotron dataset family.

**What can be integrated for reproduction:**
- **BENCHMARK METHODOLOGY**: The pattern (measure dataset iteration + format call latency) is useful as a reproducible benchmark. **Action**: Move this script (or a cleaned-up version with configurable paths) to `tinylab/bench/suites/bench_data_loading.py` so others can reproduce the data loading throughput numbers.
- **DATASET PATH**: The hardcoded path `nemotron-logic.jsonl` needs to be documented. This file is a slice from the Nemotron dataset family. The wiki (`nemotron-datasets.md`) documents the family but not the exact slice. **Action needed**: Add the dataset source URL/config to the wiki and/or create a data download script that fetches the exact slice used in these benchmarks.

**Verdict:** Partial integration needed. Move the benchmark methodology to `tinylab/bench/` with configurable paths. Document the dataset source in the wiki.

---

## File 2: scripts/_benchmark_parquet.py

**What it does:** Reads a parquet file (LittleCurriculum-Chat math.parquet) using pandas, measures read time, prints column names and first row.

**What's already in the codebase:**
- `tinylab/data/dataset.py` line 416: `df = pd.read_parquet(self.data_file)` — the exact same pandas parquet reading is used in the modern codebase.
- The `_load_cached_parquet` method in `TokenizedDataset` handles this.
- The parquet column discovery (`_find_text_column`) is implemented in `dataset.py` line 245.

**What's already in the wiki:**
- `wiki/concepts/data-pipeline-review.md` documents the parquet column discovery: `"problem"` column is prioritized over `"text"` and `"instruction"`.
- `wiki/concepts/data-loading-reproducibility.md` documents the `select_columns` fix.

**What can be integrated for reproduction:**
- **DATASET SOURCE**: The `LittleCurriculum-Chat` parquet file is a HuggingFace dataset. The wiki documents the column discovery but not the exact parquet file path or version used. **Action needed**: Document the exact HuggingFace dataset config and parquet file path in the wiki.
- **BENCHMARK METHODOLOGY**: The one-off parquet inspection (read time, column names, first row) is not a reusable benchmark pattern. Skip integration.

**Verdict:** No code to integrate. Document the dataset source in the wiki.

---

## Summary for Chunk 1

| File | New Code to Integrate | Reproduction Actions |
|------|----------------------|---------------------|
| `_benchmark_data.py` | Benchmark methodology → `tinylab/bench/suites/bench_data_loading.py` | Document dataset source (nemotron-logic.jsonl), create download script |
| `_benchmark_parquet.py` | None | Document HuggingFace dataset config (LittleCurriculum-Chat math parquet) |

**Action:** Move both files to `archive/` with this note as `archive/chunk-001.md`.
