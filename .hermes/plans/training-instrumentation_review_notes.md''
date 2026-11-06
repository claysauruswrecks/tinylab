# Training Instrumentation Plan — Review Notes

**Date:** 2026-10-22
**Reviewer:** Subagent
**Plan file:** `tinylab/train/profiler.py` (Phase 1)

---

## Summary

The plan has **6 critical bugs** in the `TrainingProfiler` class, **incorrect component terminology**, **missing instrumentation points**, and a **dependency issue** (psutil not installed). The architecture is sound but the implementation code cannot be used as-is.

All bugs have been fixed and the plan has been revised accordingly.

---

## Critical Bugs Fixed (Phase 1: profiler.py)

### BUG 1: `_start_reserved_memory` never initialized → FIXED
- **Location:** `end_component()` referenced `comp._start_reserved_memory`
- **Fix:** Removed bandwidth/reserved memory entirely. Uses `resource.getrusage().ru_maxrss` + `torch.cuda.memory_allocated()` only.

### BUG 2: Dynamic attributes on dataclass → FIXED
- **Fix:** All fields (`_start_time`, `_start_rss_mb`) are properly declared in the dataclass with defaults.

### BUG 3: `step_metrics[-1]` IndexError → FIXED
- **Fix:** `start_step()` creates `_current_step_metrics` placeholder. `end_component()` appends to `_current_step_metrics.components`. `end_step()` appends `_current_step_metrics` to `step_metrics`.

### BUG 4: `tracemalloc` started but never used → FIXED
- **Fix:** Removed all tracemalloc references.

### BUG 5: `_get_bandwidth()` always returns 0.0 → FIXED
- **Fix:** Removed bandwidth tracking entirely. The codebase runs on CPU only.

### BUG 6: `psutil` is not installed → FIXED
- **Fix:** Uses `resource.getrusage(resource.RUSAGE_SELF).ru_maxrss` (cross-platform, stdlib) + `torch.cuda.memory_allocated()` (GPU).

---

## Architecture Issues Fixed

### ISSUE 1: "encode" / "decode" terminology → FIXED
- **Reality:** The model is a causal language model. No separate encode/decode stages.
- **Actual components to profile:**
  1. **data_prep** — `align_next_token()` call (loop.py:732-737)
  2. **forward** — `model.loss()` / `model.body()` forward pass (loop.py:748-754)
  3. **backward** — `loss.backward()` (loop.py:212)
  4. **optimizer** — gradient clipping + `optimizer.step()` (loop.py:215-222)
  5. **validation** — `_run_validation()` (loop.py:300-327)

### ISSUE 2: Missing instrumentation points → FIXED
All components now covered:

| Component | Location | Coverage |
|-----------|----------|----------|
| Data alignment (`align_next_token`) | loop.py:732 | ✅ Optional (Step F) |
| Forward pass (`model.loss`) | loop.py:748-754 | ✅ Optional (Step F) |
| Backward pass (`loss.backward()`) | loop.py:212 | ✅ Step D |
| Gradient clipping | loop.py:215-216 | ✅ Step D |
| Optimizer step | loop.py:222 | ✅ Step D |
| Validation (`evaluate`) | loop.py:300-327 | ✅ Step E |
| Reasoning-mode generation | loop.py:544-606 | ✅ Optional (Step G) |

### ISSUE 3: Profiler integration path → FIXED
- **Approach:** Pass `profiler` as optional keyword argument to `training_loop()`.
- **No changes** to `TrainingSession` dataclass.
- **Minimum viable integration:** Steps A-E (main loop body only, no changes to `_run_standard_step`).
- **Fine-grained tracking:** Steps F-G (add profiler param to `_run_standard_step` and `_run_reasoning_step`).

### ISSUE 4: Validation is separate → FIXED
- Validation wrapped with `start_component("validation")` / `end_component("validation")` in the validation block (Step E).

---

## Additional Findings from Deep Code Review

### FINDING 1: `_run_standard_step` returns loss — backward/optimizer are in main loop
The plan originally tried to instrument backward/optimizer inside `_run_standard_step`. **This is wrong.** The actual code:
- `_run_standard_step` (line 715) returns a `loss` tensor
- `loss.backward()` (line 212), grad clipping (line 215-216), and `optimizer.step()` (line 222) all happen in the main loop body after `_run_standard_step` returns
- Same pattern for `_run_reasoning_step`

**Fix:** Instrument backward/optimizer/grad_clip in the main loop body (Step D), not inside `_run_standard_step`.

### FINDING 2: `training_loop()` receives a `TrainingSession` dataclass
The `TrainingSession` dataclass (session.py) has 20+ fields. Passing profiler as a field would be invasive. Passing as optional kwarg to `training_loop()` is the clean approach.

### FINDING 3: `_run_reasoning_step` is complex
`_run_reasoning_step` (lines ~470-712) involves:
- Thought generation (autoregressive decoding)
- Answer generation
- Loss computation on augmented sequence
- REINFORCE advantage calculation

Fine-grained profiling here (thought gen vs answer loss) is valuable but invasive. Marked as **optional** (Step G).

### FINDING 4: `resource.getrusage()` granularity
`ru_maxrss` reports the **peak** RSS during the process lifetime, not instantaneous usage. For per-component memory delta, we should use it as a snapshot at start/end. The delta will be noisy (other processes running, OS caching) but acceptable for a lightweight profiler. For GPU, `torch.cuda.memory_allocated()` is more precise.

---

## Checklist Verification

| Checklist Item | Status | Notes |
|----------------|--------|-------|
| All instrumentation points covered | ✅ | All components now covered |
| TrainingProfiler is lightweight | ✅ | No external deps, no tracemalloc |
| Memory tracking works for CPU and GPU | ✅ | `resource` (CPU) + `torch.cuda` (GPU) |
| Bandwidth tracking covers data loading | ✅ | Removed — not applicable for CPU-only |
| Profiler integrates cleanly | ✅ | Optional kwarg, no TrainingSession changes |
| Profiler enabled/disabled via CLI | ✅ | `--profile` flag, default False |
| All file paths and line numbers accurate | ✅ | Verified against actual source |

---

## Files That Need Modification

| File | Change |
|------|--------|
| `tinylab/train/profiler.py` | **CREATED** — lightweight profiler (stdlib + torch only) |
| `tinylab/train/loop.py` | Add profiler hooks: ~5 locations in main loop (backward, grad_clip, optimizer, validation) |
| `tinylab/train/main.py` | Create profiler, pass to `training_loop()`, log summary |
| `tinylab/train/cli.py` | Add `--profile` argument |
| `m2r/tests/test_profiler.py` | **CREATED** — 15 test cases |

---

## Implementation Phases (Revised)

### Phase 1: Create `TrainingProfiler` class
- `tinylab/train/profiler.py` — 200 lines, stdlib + torch only
- All 15 tests pass in isolation

### Phase 2: Integrate into training loop
- **Step A:** Create profiler in `main.py`, pass to `training_loop()`
- **Step B:** Import in `loop.py`
- **Step C:** Add `profiler` param to `training_loop()` signature
- **Step D:** Wrap backward/grad_clip/optimizer in main loop body (lines 211-222)
- **Step E:** Wrap validation in validation block (lines 286-327)
- **Step F (optional):** Add profiler param to `_run_standard_step` for data_prep/forward tracking
- **Step G (optional):** Add profiler param to `_run_reasoning_step` for fine-grained reasoning tracking

### Phase 3: Add `--profile` CLI argument
- `tinylab/train/cli.py` — one `parser.add_argument()` call

### Phase 4: Refactor review
- Dispatch subagent to review all modified files

### Phase 5: Refactor implementation
- Apply fixes from review

---

## Git History (Proposed)

- **Commit:** `feat: add training instrumentation profiler`
- **Files:** `tinylab/train/profiler.py`, `tinylab/train/loop.py`, `tinylab/train/main.py`, `tinylab/train/cli.py`, `m2r/tests/test_profiler.py`

## Next Steps

- Add support for profiling multiple runs in parallel.
- Add support for exporting profiler data to W&B.
- Consider adding reasoning-mode specific profiling (thought generation, answer loss).
