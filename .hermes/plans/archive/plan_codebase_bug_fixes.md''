# SSDD Plan: Critical Codebase Bug Fixes

**Date:** 2026-10-19
**Goal:** Fix all bugs found during critical codebase review.
**Scope:** Import errors, silent failure modes, edge cases in dataset pipeline.

## Bugs Found

### Bug 1: Broken import in `bpe_vulnerability.py`
- **File:** `tinylab/data/bpe_vulnerability.py`, line 20
- **Issue:** `from data.bpe_vulnerability_struct import ...` uses a bare package import instead of a relative import. This causes `ModuleNotFoundError` when the module is imported as `from tinylab.data.bpe_vulnerability import BpeVulnerabilityAnalyzer`.
- **Impact:** Blocks `test_bpe_vulnerability.py` collection; breaks anyone trying to use the BPE vulnerability analyzer.
- **Fix:** Change to `from .bpe_vulnerability_struct import BpeVulnerabilityReport, TokenBoundaryResult`

### Bug 2: Silent failure in `create_training_batch` for `amx_bpe`
- **File:** `tinylab/data/dataset.py`, lines 546-547
- **Issue:** The `amx_bpe` loss mask branch wraps everything in `try/except Exception: pass`. If the AMX tokenizer file is missing, the loss mask silently defaults to all-ones (full sequence training). This means the model trains on user prompts, which is wrong.
- **Impact:** Silent data corruption — training silently uses wrong loss mask.
- **Fix:** Replace `except Exception: pass` with a warning log and fall through to the unicode byte-pattern branch (which also handles it correctly for sequences that contain PUA bytes).

### Bug 3: Silent failure in `truncate_to_single_record` for `amx_bpe`
- **File:** `tinylab/train/snapshot.py`, `truncate_to_single_record` function
- **Issue:** If the AMX tokenizer file is missing during snapshot logging, the function returns the full 16384-token sequence. This produces "smashed" records in the INPUT section of logs.
- **Impact:** Snapshot logs show unreadable, truncated records.
- **Fix:** Same as Bug 2 — log a warning and fall through to unicode byte-pattern detection.

### Bug 4: `has_lc_format` IndexError risk
- **File:** `tinylab/data/dataset.py`, line 438
- **Issue:** `batch_texts[0]` is accessed without checking if the list is empty. While the caller (`__iter__`) always passes non-empty lists, this is fragile and could break if refactored.
- **Impact:** Potential `IndexError` if batch is empty.
- **Fix:** Add `if not batch_texts: return` guard.

### Bug 5: `sample_datasets.py` `find_turn_assistant_pos` is unicode-only
- **File:** `tinylab/scripts/sample_datasets.py`, lines 141-153
- **Issue:** The diagnostic script only supports byte-pattern search for `find_turn_assistant_pos`. It won't work correctly for `amx_bpe` data.
- **Impact:** Diagnostic script gives wrong results for `amx_bpe` data.
- **Fix:** Add `amx_bpe` branch with text-based detection.

## Execution Order

1. ✅ **Phase 1:** Fix broken import in `bpe_vulnerability.py` (one-line patch)
2. ✅ **Phase 2:** Fix silent failure in `create_training_batch` for `amx_bpe` in `dataset.py`
3. ✅ **Phase 3:** Fix silent failure in `truncate_to_single_record` for `amx_bpe` in `snapshot.py`
4. ✅ **Phase 4:** Add `IndexError` guard in `_process_batch` in `dataset.py`
5. ✅ **Phase 5:** Add `amx_bpe` support to `sample_datasets.py`

## Acceptance Criteria

- All tests pass: `pytest m2r/tests/ --ignore=m2r/tests/test_bpe_vulnerability.py -v --tb=short`
- `test_bpe_vulnerability.py` imports correctly after fix
- No silent failure paths remain — all exceptions should produce visible warnings
- `sample_datasets.py` works with both `unicode` and `amx_bpe` tokenizers
