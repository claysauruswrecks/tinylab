# Phase 7 Coconut — Refactor Plan

**Date:** 2026-09-26

## Bugs Found in Phase 7 Implementation

### Bug 1: `train.py` — `args` out of scope in `build_model()`

**File:** `m2r/train.py` line 187
**Issue:** `elif model_type == "v0-coconut" or args.model == "v0-coconut":` references `args` which is not in `build_model()` scope. This was a duplicate handler left over from incomplete implementation.
**Fix:** Remove the entire elif block (lines 187-192). Only the correct handler at line 221 remains.
**Risk:** Low — only dead code was removed.

## Checklist

- [x] Re-read `m2r/train.py` — verified duplicate handler removed
- [x] Re-read `tinylab/model/coconut_model.py` — no issues
- [x] Re-read `bench/experiments.yaml` — no issues
- [x] Re-read `m2r/tests/test_coconut.py` — no issues
- [x] `ast.parse` on all .py files — passed
- [x] `build_model` name unchanged
- [x] Duplicate handler removed — only one v0-coconut branch at line 221
