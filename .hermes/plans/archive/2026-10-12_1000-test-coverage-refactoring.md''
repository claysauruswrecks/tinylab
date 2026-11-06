---
title: "Test coverage + refactoring — priority order"
author: couchetard
created: "2026-10-12"
status: completed
completed: "2026-10-12"
---

# Test coverage + refactoring — priority order

## Goal

Address test coverage gaps and code quality issues in severity order.

## Current State (before)

- 106 source files (excl. scripts/tests)
- 46 test files, 682 test cases
- 18 modules fully covered, 55 completely untested

## Review Findings (from subagent review of 13 issues)

### Critical fixes applied:
- **Phase 2 test #6:** BPE tokenizers have no PUA markers → replaced with `test_loss_mask_bpe_all_ones`
- **Phase 2 test #8:** No turn:assistant → mask is ALL ONES (all graded), not all zeros
- **Phase 2 tests #13-14:** Reasoning mode seq_len handling doesn't exist in dataset.py → removed
- **Phase 2 test #18:** No "synthetic" data source → removed (arithmetic is the synthetic one)
- **Phase 2 test #11:** "Sliding window" is actually a buffer carry-over mechanism → renamed

### Added edge cases:
- `test_write_yaml_empty_input` — empty list handling
- `test_select_top_zero_n` — n=0 returns empty list
- `test_slug_boolean_false` — False flags excluded from slug
- `test_slug_deterministic` — same input → same slug
- `test_create_training_batch_shapes` — verify output tensor shapes
- `test_buffer_accumulation` — _buffer carries over between iterations

### Reordered phases:
**New order: Phase 1 → Phase 2 → Phase 3 → Phase 4 → Phase 5**
- Slug dedup first (pure refactor, prerequisite for safe metrics testing)
- Then new code tests (select_fastest)
- Then core tests (dataset)
- Then metrics helper refactor
- Phase 5 deferred (too vague, existing integration tests cover most)

---

## Phase 1: Slug dedup refactor in `launch.py` ✅ DONE

**File:** `tinylab/bench/runners/launch.py`
**Commit:** `6c50a8a`

Extracted `build_run_slug()` function, replaced 2 duplicate blocks (56 lines removed), 13 tests.

---

## Phase 2: `test_select_fastest.py` ✅ DONE

**File:** `m2r/tests/test_select_fastest.py`
**Commit:** `11c8e9e`

17 tests covering load, select, yaml, report, CLI, edge cases.

---

## Phase 3: `test_dataset.py` ✅ DONE

**File:** `m2r/tests/test_dataset.py`
**Commit:** `c7e2174`

14 tests covering loss mask, buffer carry-over, tokenizer selection, data sources.

---

## Phase 4: Metrics helper in `train.py` ✅ DONE

**File:** `m2r/train.py`
**Commit:** `007d1ca`

Extracted inline metrics block into `_write_metrics()` function.

---

## Phase 5: Deferred

**Files:** `model/core.py`, `model/linear_attention.py`, `model/rope.py`, `model/mixin.py`, `model/mlp.py`, `model/sliding_window_cache.py`

**Decision: Defer to a later plan.** Existing integration tests cover most model behavior.

---

## Summary

| Phase | Tests added | Status |
|-------|-------------|--------|
| 1 (slug dedup) | 13 | Done |
| 2 (select_fastest) | 17 | Done |
| 3 (dataset) | 14 | Done |
| 4 (metrics helper) | 0 (refactor only) | Done |
| 5 (model core) | 0 | Deferred |
| **Total** | **44** | |

**Full suite:** 73 unit tests pass (no regressions).

## Trade-offs

- **Unit vs integration tests:** Phases 1-4 focus on unit tests (fast, isolated). Phase 5 deferred.
- **Test scope for dataset.py:** Reduced from 18 to 14 tests after removing impossible/wrong tests. 7 already covered by `test_loss_mask_regression.py`.
- **Refactor first:** Slug dedup and metrics helper refactored before their tests, so tests verify the extracted functions.
- **Prioritization:** Phase 1 (refactor) is prerequisite for Phase 4. Phases 2-3 are independent. Phase 5 deferred due to scope creep risk.
