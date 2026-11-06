# Fix nested tinylab/ and sys.path hacks (v1)

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Eliminate the nested `tinylab/` import confusion and remove all scattered `sys.path.insert` hacks. Use a single `conftest.py` to set up the import path.

**Date:** 2026-10-02
**Status:** DRAFT

---

## Problem

The package structure is `tinylab/` where the inner `m2r/` is the Python package. When running from the `m2r/` directory:
- `import m2r` → resolves to `tinylab/` (correct)
- But tests do `sys.path.insert(0, dirname/tests/..)` which inserts `tinylab/` instead of `m2r/`
- This works by accident (because `tinylab/` IS the `m2r` package) but is fragile and wrong
- 12 files have `sys.path.insert` hacks scattered throughout

## Solution

Add a single `conftest.py` at `tinylab/tests/` that adds `m2r/` (the parent) to `sys.path`. This is the correct path because `m2r/` contains the `tinylab/` package. Then remove all individual `sys.path.insert` hacks.

## Files to fix

### conftest.py (new)
Create `tinylab/tests/conftest.py`:
```python
"""Add m2r/ to sys.path so 'import m2r' works from tests/.

The package lives at tinylab/, so m2r/ must be on sys.path.
"""
from __future__ import annotations
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
```

### Files to remove sys.path.insert from (12 files)

**Tests (7):**
- `tinylab/tests/test_depth_sampler.py:21` — `sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))`
- `tinylab/tests/test_pua_decoding.py:13` — `sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))`
- `tinylab/tests/test_loop_block.py:21` — `sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))`
- `tinylab/tests/test_training_methods.py:22` — `sys.path.insert(0, str(M2R_ROOT))`
- `tinylab/tests/test_sandwich_model.py:22` — `sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))`
- `tinylab/tests/test_elicitation.py:26` — `sys.path.insert(0, str(M2R_ROOT))`

**Source (5):**
- `tinylab/bench/suites/bench_layers.py:34` — `sys.path.insert(0, str(_root))`
- `tinylab/bench/suites/bench_v1.py:22` — `sys.path.insert(0, str(_root))`
- `tinylab/bench/runners/grid.py:70` — `sys.path.insert(0, str(Path(__file__).parent.parent.parent))`
- `tinylab/bench/runners/grid_bench.py:66` — `sys.path.insert(0, str(Path(__file__).parent.parent.parent))`
- `tinylab/train_verify.py:20` — `sys.path.insert(0, str(Path(__file__).parent))`
- `tinylab/scripts/elicitation_playbook.py:37` — `sys.path.insert(0, str(M2R_ROOT))`

### Stray test files
- `m2r/test_stored_params.py` → move to `tinylab/tests/`
- `m2r/test_suite4_composition.py` → move to `tinylab/tests/`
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
2. `pytest tinylab/tests/` runs clean with no import errors
3. All 34 existing test files still pass
4. No stray test files outside `tinylab/tests/`
5. `__pycache__` directories removed from tracked directories
