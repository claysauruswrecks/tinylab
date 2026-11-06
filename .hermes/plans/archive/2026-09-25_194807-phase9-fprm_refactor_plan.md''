# Phase 9 FPRM — Refactor Plan Review

> **Phase 0 Plan Review** — reads `fprm_model.py`, `test_fprm.py`, `train.py`, `launch.py`, compares against plan spec `2026-09-25_194807-phase9-fprm.md`.

---

## Summary of Implementation Completeness

| Plan Task | File | Status |
|-----------|------|--------|
| 1.1: FPRMModel class + FixedPointState | `fprm_model.py` | ✅ Complete |
| 2.1: Tests | `test_fprm.py` | ✅ Complete |
| 3.1: train.py integration | `train.py` | ✅ Mostly wired |
| launch.py experiment params | `launch.py` | ✅ FPRM params covered |

The implementation follows M2R conventions: `body()`, `full_loss()`, `tied_logits()`, `stored_params()`, `flat_bias()`, `moe_layers()`, `touched()`, `_take_aux()` are all present.

---

## Issues Found

### 🔴 CRITICAL: FP State Not Initialized from Embedding

**Plan spec (line 107):**
> Initialize fixed-point state: `y = h.clone()` (or fixed_init vector if set)

**Implementation (line 352-355):**
```python
h = self.emb[idx]  # [B, T, d]
state = self.fp_state.reset(B, T, d_model, dtype, dev)
```

The embedding `h` is computed but **never passed** to the FP state. `reset()` initializes `y` with `Normal(0, init_std)` regardless. The plan's intent is that the fixed-point loop starts from the input embedding representation, so the first iteration has a meaningful starting point.

**Impact:** The fixed-point iteration starts from random noise rather than from the input embedding. This means the loop never truly "reasons" about the input — it starts from scratch each iteration. This is a correctness issue relative to the spec.

**Fix:** In `reset()`, accept an optional `y_init` tensor. In `body()`, pass `h` to `reset()`:
```python
state = self.fp_state.reset(B, T, d_model, dtype, dev, y_init=h)
```

### 🟡 MEDIUM: `training_mode` kwarg not mapped to `max_iter_dist`

**train.py line 547:**
```python
model_kwargs["training_mode"] = args.training_mode
```

**FPRMModel.__init__ (line 241):** expects `max_iter_dist`, not `training_mode`.

The CLI arg `--training-mode` produces `training_mode="det"` / `"gamma"` / `"expon"`, but FPRMModel's constructor parameter is named `max_iter_dist`. Since train.py passes `**kwargs` to FPRMModel, `training_mode` is passed as an **unrecognized keyword argument** and will raise `TypeError: __init__() got an unexpected keyword argument 'training_mode'`.

**Impact:** Any training run with `--fprm --training-mode gamma` (or even the default `det`) will crash at model construction time.

**Fix:** In `train.py` line 547, rename the key:
```python
model_kwargs["max_iter_dist"] = args.training_mode
```
Or add a mapping: `model_kwargs["max_iter_dist"] = args.training_mode`.

### 🟡 MEDIUM: `stepsize_decay_eval` not exposed via CLI

The plan spec lists `stepsize_decay_eval: 0.99` as a vendor parameter. The model has it in the constructor, but `train.py` never sets it from CLI args. It will always use the default `0.99`, which is fine for now, but it's missing from the `model_kwargs` block alongside the other FPRM params.

**Recommendation:** Add `stepsize_decay_eval` to the model_kwargs block for completeness. Not a bug (default is correct), but an inconsistency in coverage.

### 🟡 MEDIUM: `use_checkpointing` not passed to FPRM via model_kwargs

`train.py` sets `use_cp = args.use_checkpointing` (line 594) and passes it to `full_loss()` calls (lines 754, 768), but does not wire it into `model_kwargs` for FPRMModel construction. The FPRM `body()` accepts `use_checkpointing` as a parameter, and `full_loss()` passes it through, so the feature works correctly end-to-end. However, it's inconsistent with how other model kwargs are built.

**Verdict:** Not a bug — it works correctly because `full_loss()` already passes `use_checkpointing` to `body()`. Low priority.

### 🟢 MINOR: CLI defaults differ from vendor spec defaults

| Parameter | Vendor spec | train.py CLI default | model default |
|-----------|-------------|---------------------|---------------|
| `fp_thresh` | 0.1 | 1e-4 | 0.1 |
| `max_iter` | 1000 | 64 | 1000 |
| `stepsize` | 1.0 | 0.01 | 1.0 |
| `stepsize_decay` | 0.9 | 0.99 | 0.9 |
| `decay_patience` | 5 | 3 | 5 |
| `init_std` | 1.0 | 0.02 | 1.0 |

The CLI defaults are **intentionally different** from the vendor spec — they're tuned for training stability (smaller stepsize, tighter convergence, lower init_std). The model constructor defaults match the vendor spec. This is a design choice, not a bug.

**Recommendation:** Add a comment in `train.py` noting that CLI defaults are tuned for training, not matching vendor defaults.

### 🟢 MINOR: `max_iter_dist` distribution params not wired

`gamma_alpha`, `gamma_scale`, `expon_scale`, `additive_noise_std`, `outlier_quantile`, and `eps` are not exposed via CLI. They always use model defaults. For initial Phase 9 this is acceptable — the distributions can be explored in Phase 10+.

---

## Test Coverage Assessment

| Test Category | Plan Requirement | Coverage |
|---------------|-----------------|----------|
| Init | Basic init, custom params, stored_params | ✅ 3 tests |
| Forward | Shape, finite, various seq lengths | ✅ 3 tests |
| Convergence | max_iter budget, low thresh, high thresh | ✅ 3 tests |
| Loss | Scalar output, backward pass | ✅ 2 tests |
| FP State | reset shape, iter increment, blending, cont(), stepsize=1.0 | ✅ 5 tests |

**Strengths:**
- Good coverage of FixedPointState mechanics (reset, step blending, cont() halting).
- Tests distinct stepsize behaviors (1.0 = no blending, 0.5 = 50/50).
- Forward tests cover edge case of T=1.

**Gaps (non-blocking):**
- No test for `fixed_init=True` initialization path.
- No test for `max_iter_dist="gamma"` or `"expon"` sampling.
- No test for additive noise regularization.
- No test for loss with `loss_mask`.
- No test for `tied_logits()` chunked output.
- No test for `flat_bias()`, `moe_layers()`, `touched()`, `_take_aux()` interface methods.
- No test verifying that the FP loop actually converges in the expected number of iterations (timing/iteration-count check).

---

## Verdict: LISTED ISSUES (not CLEAN)

The implementation is structurally complete and follows M2R conventions well. However, there are two issues that must be addressed before Phase 1:

### Issues for Phase 3 to address:

1. **CRITICAL:** FP state must be initialized from embedding `h` (plan line 107), not random noise. Fix: accept `y_init` in `reset()` and pass `h` from `body()`.

2. **CRITICAL:** `training_mode` kwarg will cause `TypeError` — must be mapped to `max_iter_dist` in `train.py` line 547.

3. **MEDIUM:** Add `stepsize_decay_eval` to `model_kwargs` block in `train.py` for completeness.

4. **PHASE 3 NIT:** Add comment noting CLI defaults are training-tuned, not vendor-matching.

### Pre-PHASE 3 blockers:
- Issues #1 and #2 block any training run from succeeding.

**Recommendation:** Fix the two critical issues in Phase 3, then run `pytest m2r/tests/test_fprm.py -v` to verify nothing regressed.
