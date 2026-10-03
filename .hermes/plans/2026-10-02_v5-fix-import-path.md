# Fix nested m2r/m2r/ and sys.path hacks (v1)

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Eliminate the nested `m2r/m2r/` import confusion and remove all scattered `sys.path.insert` hacks. Use a single `conftest.py` to set up the import path.

**Date:** 2026-10-02
**Status:** DRAFT

---

## Problem

The package structure is `m2r/m2r/` where the inner `m2r/` is the Python package. When running from the `m2r/` directory:
- `import m2r` → resolves to `m2r/m2r/` (correct)
- But tests do `sys.path.insert(0, dirname/tests/..)` which inserts `m2r/m2r/` instead of `m2r/`
- This works by accident (because `m2r/m2r/` IS the `m2r` package) but is fragile and wrong
- 12 files have `sys.path.insert` hacks scattered throughout

## Solution

Add a single `conftest.py` at `m2r/m2r/tests/` that adds `m2r/` (the parent) to `sys.path`. This is the correct path because `m2r/` contains the `m2r/m2r/` package. Then remove all individual `sys.path.insert` hacks.

## Files to fix

### conftest.py (new)
Create `m2r/m2r/tests/conftest.py`:
```python
"""Add m2r/ to sys.path so 'import m2r' works from tests/.

The package lives at m2r/m2r/, so m2r/ must be on sys.path.
"""
from __future__ import annotations
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
```

### Files to remove sys.path.insert from (12 files)

**Tests (7):**
- `m2r/m2r/tests/test_depth_sampler.py:21` — `sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))`
- `m2r/m2r/tests/test_pua_decoding.py:13` — `sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))`
- `m2r/m2r/tests/test_loop_block.py:21` — `sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))`
- `m2r/m2r/tests/test_training_methods.py:22` — `sys.path.insert(0, str(M2R_ROOT))`
- `m2r/m2r/tests/test_sandwich_model.py:22` — `sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))`
- `m2r/m2r/tests/test_elicitation.py:26` — `sys.path.insert(0, str(M2R_ROOT))`

**Source (5):**
- `m2r/m2r/bench/suites/bench_layers.py:34` — `sys.path.insert(0, str(_root))`
- `m2r/m2r/bench/suites/bench_v1.py:22` — `sys.path.insert(0, str(_root))`
- `m2r/m2r/bench/runners/grid.py:70` — `sys.path.insert(0, str(Path(__file__).parent.parent.parent))`
- `m2r/m2r/bench/runners/grid_bench.py:66` — `sys.path.insert(0, str(Path(__file__).parent.parent.parent))`
- `m2r/m2r/train_verify.py:20` — `sys.path.insert(0, str(Path(__file__).parent))`
- `m2r/m2r/scripts/elicitation_playbook.py:37` — `sys.path.insert(0, str(M2R_ROOT))`

### Stray test files
- `m2r/test_stored_params.py` → move to `m2r/m2r/tests/`
- `m2r/test_suite4_composition.py` → move to `m2r/m2r/tests/`
- Delete `test_stored_params.py` at workspace root (duplicate)

### Cleanup
- Remove `__pycache__/` directories from `bench/suites/`, `bench/`, `tests/`, `elicitation/`, `model/`, `model/v1/`, `data/`

---

## Implementation Order

```
Phase 1: Create conftest.py
Phase 2: Remove sys.path.insert from tests
Phase 3: Remove sys.path.insert from source files
Phase 4: Move stray test files
Phase 5: Clean __pycache__
Phase 6: Verify pytest runs clean
```

## Acceptance Criteria

1. No `sys.path.insert` calls remain in any source or test file
2. `pytest m2r/m2r/tests/` runs clean with no import errors
3. All 34 existing test files still pass
4. No stray test files outside `m2r/m2r/tests/`
5. `__pycache__` directories removed from tracked directories
