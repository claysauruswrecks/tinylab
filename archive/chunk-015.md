
# ============================================================================
# ARCHIVAL REVIEW — chunk-015.md
# Date: 2026-11-23
# Files: _profile_seq.py, _profile_snapshot.py
# ============================================================================

## Files Reviewed

### _profile_seq.py
- **Purpose**: Quick debug — check sequence shape and dtype from dataset
- **Model**: TokenizedDataset, unicode tokenizer, vocab=16384, seq_length=4096
- **Key check**: seq.shape and seq.dtype

### _profile_snapshot.py
- **Purpose**: Profile `full_io_snapshot()` inference latency
- **Model**: SimCoTModel, d_model=128, n_layers=3, window=64
- **Key metric**: 5 full_io_snapshot calls time
- **Function**: `full_io_snapshot()` from `tinylab/train/snapshot.py`

## Grounding Against Codebase (Source of Truth)

**TokenizedDataset**: Lives in `tinylab/data/dataset.py`. Already integrated.
**full_io_snapshot**: Lives in `tinylab/train/snapshot.py`. Already integrated.
**UnicodeTokenizer**: Lives in `tinylab/data/tokenizer.py`. Already integrated.
**SimCoTModel**: Lives in `tinylab/model/simcot_model.py`. Already integrated.

## Grounding Against Wiki (Source of Inspiration)

- `wiki/concepts/swa-full-context-audit.md` — Documents SWA architecture
- **MISSING**: No wiki page for `full_io_snapshot` methodology

## What can be integrated for reproduction:
- **SNAPSHOT PROFILING**: The `full_io_snapshot()` latency measurement is useful for understanding inference overhead. **Action**: Include in `tinylab/bench/suites/bench_inference_latency.py` as an inference snapshot profiler.
- **DATASET SOURCE**: The `LittleCurriculum-Chat/math.parquet` file needs documentation. **Action needed**: Create `wiki/concepts/littlecurriculum-chat-dataset.md`.

**Verdict:** Minor code integration. Snapshot profiling is a useful bench addition. Document LittleCurriculum-Chat in the wiki.

## Summary for Chunk 15

| File | New Code to Integrate | Reproduction Actions |
|------|----------------------|---------------------|
| `_profile_seq.py` | None (debug script) | No action |
| `_profile_snapshot.py` | Snapshot profiler → `tinylab/bench/suites/bench_inference_latency.py` | Document LittleCurriculum-Chat in wiki |

**Action:** Move both files to `archive/` with this note as `archive/chunk-015.md`.
