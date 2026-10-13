---
title: "Phase 5 — Model core unit tests"
author: couchetard
created: "2026-10-12"
status: completed
completed: "2026-10-12"
---

# Phase 5: Model core unit tests

## Goal

Add unit tests for the fundamental model building blocks that have zero dedicated tests.

## Phase 5: Deferred ✅ IMPLEMENTED

**File:** `tests/test_model_core.py`
**Commit:** `5b001e1`

25 tests covering model core, linear attention, RoPE, sliding window cache, and MLP.

---

## Summary

| Phase | Tests added | Status |
|-------|-------------|--------|
| 1 (slug dedup) | 13 | Done |
| 2 (select_fastest) | 17 | Done |
| 3 (dataset) | 14 | Done |
| 4 (metrics helper) | 0 (refactor only) | Done |
| 5 (model core) | 25 | Done |
| **Total** | **69** | |

**Full suite:** 73+ tests pass (no regressions).

## Trade-offs

- **Unit vs integration tests:** Phases 1-5 focus on unit tests (fast, isolated).
- **Test scope for dataset.py:** Reduced from 18 to 14 tests after removing impossible/wrong tests. 7 already covered by `test_loss_mask_regression.py`.
- **Refactor first:** Slug dedup and metrics helper refactored before their tests, so tests verify the extracted functions.
- **Prioritization:** Phase 1 (refactor) is prerequisite for Phase 4. Phases 2-3 are independent. Phase 5 done.
