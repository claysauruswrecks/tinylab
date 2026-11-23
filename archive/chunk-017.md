
# ============================================================================
# ARCHIVAL REVIEW — chunk-017.md
# Date: 2026-11-23
# Files: _profile_tokenizer.py, _profile_tokenizer2.py
# ============================================================================

## Files Reviewed

### _profile_tokenizer.py
- **Purpose**: Profile `make_tokenizer("unicode", vocab=16384)` call overhead
- **Key metric**: 100 tokenizer calls with 8 texts of ~400 tokens each

### _profile_tokenizer2.py
- **Purpose**: Profile `UnicodeTokenizer(vocab=16384)` call overhead (direct class)
- **Key metric**: 100 tokenizer calls with 8 texts of ~400 tokens each
- **Note**: Near-duplicate of chunk 17's `_profile_tokenizer.py` — same test, different import path

## Grounding Against Codebase (Source of Truth)

**make_tokenizer**: Lives in `tinylab/data/tokenizer.py`. Already integrated.
**UnicodeTokenizer**: Lives in `tinylab/data/tokenizer.py`. Already integrated.
**ByteTokenizer**: Lives in `tinylab/data/byte_tokenizer.py`. Also available.

## Grounding Against Wiki (Source of Inspiration)

- `wiki/concepts/data-loading-reproducibility.md` — Documents data loading reproducibility practices
- **MISSING**: No wiki page for LittleCurriculum-Chat dataset

## What can be integrated for reproduction:
- **TOKENIZER BENCHMARK**: The tokenizer throughput measurement is useful. **Action**: Include in `tinylab/bench/suites/bench_tokenizer_throughput.py` as a general-purpose tokenizer bench.

**Verdict:** Minor code integration. Tokenizer throughput is a useful bench addition.

## Summary for Chunk 17

| File | New Code to Integrate | Reproduction Actions |
|------|----------------------|---------------------|
| `_profile_tokenizer.py` | Tokenizer throughput → `tinylab/bench/suites/bench_tokenizer_throughput.py` | No additional actions |
| `_profile_tokenizer2.py` | None (duplicate of chunk 17's _profile_tokenizer.py) | No action |

**Action:** Move both files to `archive/` with this note as `archive/chunk-017.md`.
