# Phase 3 Refactor Review — Phase 8 DeepLoop

**Date:** 2026-09-25
**Plan:** `.hermes/plans/2026-09-25_194807-phase8-deeploop.md`
**Parent Plan:** `.hermes/plans/looping-benchmark-13-phase.md`
**Verdict:** **ISSUES FOUND** — 2 minor code quality issues + 1 critical test bug

---

## What Was Reviewed

| File | Change | Status |
|------|--------|--------|
| `tinylab/model/loop_block.py` | alpha/beta: `nn.Parameter` → `register_buffer`; DeepLoop scaling fixed | See findings |
| `m2r/tests/test_deeploop.py` | 7 new tests for DeepLoop buffers, values, forward, sandwich | See findings |
| `tinylab/model/sandwich_model.py` | Read for cross-check (stored_params +2 on line 342) | Verified clean |

---

## Findings

### ISSUE 1 (CRITICAL) — `_inner()` creates invalid ModelConfig → 6 of 8 tests crash

**File:** `m2r/tests/test_deeploop.py`, lines 14–26, `_inner()` helper

**Problem:** `_inner()` passes `n_layers=2` but does not override `layer_types`, which defaults to `("lin", "swa", "swa", "lin", "swa", "lin")` — a 6-element tuple. The `ModelConfig.__post_init__` validation raises:

```
ValueError: 6 layer_types for n_layers=2
```

**Impact:** All 6 tests that call `_inner()` fail before reaching their actual assertions:
- `test_alpha_beta_are_buffers`
- `test_deeploop_disabled_defaults`
- `test_deeploop_enabled_values`
- `test_forward_finite`
- `test_reinjection_at_every_step`
- `test_no_reinjection_fallback`

The 2 passing tests (`test_sandwich_with_deeploop`, `test_sandwich_params_match`) use `_cfg()` which correctly sets `layer_types=tuple("swa" for _ in range(2))`.

**Fix (Phase 4):** Add `layer_types=("swa", "swa")` to the `_inner()` helper, matching `n_layers=2`.

---

### ISSUE 2 (MINOR) — Dead import: `Tuple` from `typing`

**File:** `tinylab/model/loop_block.py`, line 24

```python
from typing import List, Optional, Tuple
```

`Tuple` is never used in any type annotation in the file. Only `List` and `Optional` are used.

**Fix (Phase 4):** Remove `Tuple` from the import.

---

### ISSUE 3 (MINOR) — Dead import: `RMSNorm` from `.mlp`

**File:** `tinylab/model/loop_block.py`, line 29

```python
from .mlp import RMSNorm
```

`RMSNorm` is never instantiated or referenced in actual code. It only appears in docstring comments (lines 103, 115, 122) describing what the boundary operator does conceptually. The actual boundary implementation uses an in-line RMSNorm formula (`s / (s.pow(2).mean(-1, keepdim=True) + 1e-6).sqrt()`), not the `RMSNorm` class.

**Fix (Phase 4):** Remove `from .mlp import RMSNorm`.

---

## Verified Clean

| Check | Result |
|-------|--------|
| AST parse — loop_block.py | PASS |
| AST parse — test_deeploop.py | PASS |
| alpha/beta are buffers (not parameters) | PASS — `register_buffer` used on lines 94-98 |
| alpha/beta not in `named_parameters()` | PASS — confirmed by code inspection |
| No duplication across files | PASS — alpha/beta registered only in `loop_block.py` |
| No trainable alpha/beta | PASS — `register_buffer` creates non-trainable buffers |
| SandwichModel `stored_params` accounts for +2 | PASS — line 342: `total += 2` |
| DeepLoop forward logic correct | PASS — line 195: `s = self.alpha * s + (1.0 - self.alpha) * prev_s` matches `s = alpha*s + (1-alpha)*prev_s` formula |
| No dead code in sandwich_model.py | PASS |
| No dead code in test_deeploop.py | PASS |

---

## Test Results Summary

```
============================= test session starts ==============================
collected 8 items

PASSED  m2r/tests/test_deeploop.py::TestDeepLoopSandwich::test_sandwich_with_deeploop
PASSED  m2r/tests/test_deeploop.py::TestDeepLoopSandwich::test_sandwich_params_match
FAILED  m2r/tests/test_deeploop.py::TestDeepLoopScaling::test_alpha_beta_are_buffers (ValueError)
FAILED  m2r/tests/test_deeploop.py::TestDeepLoopScaling::test_deeploop_disabled_defaults (ValueError)
FAILED  m2r/tests/test_deeploop.py::TestDeepLoopScaling::test_deeploop_enabled_values (ValueError)
FAILED  m2r/tests/test_deeploop.py::TestDeepLoopScaling::test_forward_finite (ValueError)
FAILED  m2r/tests/test_deeploop.py::TestInputReinjection::test_reinjection_at_every_step (ValueError)
FAILED  m2r/tests/test_deeploop.py::TestInputReinjection::test_no_reinjection_fallback (ValueError)

6 failed, 2 passed
========================= 6 failed, 2 passed in 11.28s =========================
```

---

## Action Items for Phase 4

1. **Fix `_inner()` helper** in `test_deeploop.py`: add `layer_types=("swa", "swa")` to match `n_layers=2`.
2. **Remove dead import `Tuple`** from `loop_block.py` line 24.
3. **Remove dead import `RMSNorm`** from `loop_block.py` line 29.

After these 3 fixes: **all 8 tests should pass**, and the code will be clean.
