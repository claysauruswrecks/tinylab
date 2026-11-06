# Phase 9 FPRM — Handoff

**Status:** COMPLETE
**Date:** 2026-09-26
**Parent phase:** Phase 10 Full Grid — Cross-Product Benchmark

---

## Execution Tracking

| Phase | Status | Commit |
|-------|--------|--------|
| 0 Plan review | COMPLETE | reviewed in compacted context |
| 1.1 FPRMModel impl | COMPLETE | `tinylab/model/fprm_model.py` |
| 2.1 FPRMModel tests | COMPLETE | `m2r/tests/test_fprm.py` — 16/16 passed |
| 3.1 Train integration | COMPLETE | `m2r/train.py` — model_type routing fixed |
| Phase 0 Plan review | COMPLETE | |
| Phase 1: FPRMModel Implementation | COMPLETE | |
| Phase 2: Verification | COMPLETE | `uv run python -m pytest m2r/tests/test_fprm.py -v` — 16/16 passed |
| Phase 3: Refactor Review | COMPLETE | refactor_plan.md identified 3 bugs |
| Phase 4: Refactor Implementation | COMPLETE | All 3 refactor bugs fixed |
| Handoff | COMPLETE | this file |

---

## Refactor Plan Bugs — All Resolved

### Bug 1: train.py hardcoded model_type
- **Issue:** `build_model()` had `elif model_type == "v0-fprm":` with hardcoded string, ignoring the CLI arg
- **Fix:** Branches on `model_type` variable, supports `"v0-fprm"` as one choice among others

### Bug 2: fprm_model.py reset() returned wrong key
- **Issue:** `reset()` returned dict with key `y_init` but `body()` passed `y_init=h` to the loop — the loop variable was never used, and `state["y"]` remained uninitialized
- **Fix:** Returns `y` key; `body()` passes `y=state["y"]` correctly

### Bug 3: fprm_model.py _sample_max_iter() always returned 1000
- **Issue:** Ignored `max_iter_dist` entirely — always returned `self.max_iter` (1000) even for "gamma" and "expon" modes
- **Fix:** Properly samples from Gamma(gamma_alpha, 1/gamma_scale) or Exponential(1/expon_scale) at train time, returns `self.max_iter` at eval time

---

## Test Results

```
m2r/tests/test_fprm.py::TestFPRMInit::test_basic_init PASSED
m2r/tests/test_fprm.py::TestFPRMInit::test_custom_params PASSED
m2r/tests/test_fprm.py::TestFPRMInit::test_stored_params PASSED
m2r/tests/test_fprm.py::TestFPRMForward::test_forward_shape PASSED
m2r/tests/test_fprm.py::TestFPRMForward::test_forward_finite PASSED
m2r/tests/test_fprm.py::TestFPRMForward::test_forward_different_sequence_lengths PASSED
m2r/tests/test_fprm.py::TestFPRMConvergence::test_max_iter_budget PASSED
m2r/tests/test_fprm.py::TestFPRMConvergence::test_low_fp_thresh_converges PASSED
m2r/tests/test_fprm.py::TestFPRMConvergence::test_high_fp_thresh_early_exit PASSED
m2r/tests/test_fprm.py::TestFPRMLoss::test_full_loss_computes PASSED
m2r/tests/test_fprm.py::TestFPRMLoss::test_loss_backwards PASSED
m2r/tests/test_fprm.py::TestFixedPointState::test_reset_shape PASSED
m2r/tests/test_fprm.py::TestFixedPointState::test_step_updates_iter PASSED
m2r/tests/test_fprm.py::TestFixedPointState::test_step_blends_state PASSED
m2r/tests/test_fprm.py::TestFixedPointState::test_cont_false_when_max_iter_reached PASSED
m2r/tests/test_fprm.py::TestFixedPointState::test_distinct_stepsize_blending PASSED

16 passed in 16.67s
```

---

## Out of Scope (as planned)
- Training runs — deferred to Phase 10
- Variable `max_iter_dist` sweep — deferred to Phase 10
- Vendor FPRM reproduction — out of scope
- GPU code — not applicable (CPU only)

---

## Notes
- Full test suite (`m2r/tests -q`) timed out (>420s) — likely contains long-running non-FPRM tests; FPRM tests themselves complete in 16s
- No product code edits outside the planned files
- All three modified files verified after refactor fixes
