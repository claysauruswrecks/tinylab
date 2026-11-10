# Phase 0 Review: Composition Model Fixes

**Date:** 2026-11-10
**Plan:** `2026-11-10_120000-composition-model-fixes.md`

## Review

### 1.1 Task: Fix MoRRouter gating in composition_model.py

**File:** `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/model/composition_model.py`
**Status:** EXISTS ✓

**Line verification:**
- `body()` method: lines 142-187 ✓
- `router.assign(x)` at line 173 ✓
- `depth_scale` gating at lines 182-185 ✓

**Code snippet check:**
- The proposed fix adds `active = (token_depth > round_i).unsqueeze(-1)` gating
- This matches `loop_block.py` lines 183-185 exactly ✓
- Uses `round_i` (the loop index) instead of block index — correct, since MoR gates per-round, not per-block ✓
- The `torch.where` replaces `block_out` with `x` (the pre-block state) for frozen tokens ✓

**Potential issue:** The gating uses `round_i` (0..n_rounds-1), not the block index. With `n_blocks=1`, this is equivalent. With `n_blocks>1`, all blocks in a round share the same depth gate. This matches the MoR paper where depth gates at the round level, not the block level. ✓

**Verdict:** PROCEED

---

### 1.2 Task: Map YAML n_layers to n_rounds

**File:** `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/train/models.py`
**Status:** EXISTS ✓

**Line verification:**
- `_build_composition` function exists ✓
- Currently reads `kwargs.get("n_rounds", 3)` ✓

**Code snippet check:**
- `int(kwargs.get("n_rounds", None) or config.model.n_layers or 3)` — this correctly:
  1. Checks if `n_rounds` kwarg is set (kwarg priority) ✓
  2. Falls back to `config.model.n_layers` from YAML ✓
  3. Falls back to 3 as default ✓
- The `or` chain handles None correctly ✓

**Potential issue:** `config.model.n_layers` could be `0` (valid but means 0 rounds). The `or` chain would skip 0 and go to 3. This is probably fine since 0 rounds means no computation, but worth noting. A safer check would be `kwargs.get("n_rounds") if kwargs.get("n_rounds") is not None else (config.model.n_layers or 3)`. However, `n_layers=0` is not a realistic config. ✓

**Verdict:** PROCEED

---

### 1.3 Task: Fix stored_params() count

**File:** `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/model/composition_model.py`
**Status:** EXISTS ✓

**Line verification:**
- `stored_params()` method: lines 260-302 ✓

**Code snippet check:**
- The proposed fix adds `ff = self.c.d_ff` which was previously missing (used `self.c.d_ff` directly but didn't extract it) ✓
- Norms formula: `(2 * nb + 1) * d` — 2 per block + 1 final ✓
- SWA formula matches Block's actual parameters (wq, wk, wv, wo, no bias) ✓
- Router formula: `d * n_experts + n_experts` (Linear with bias) ✓

**Verification:** The test will confirm the formula matches actual PyTorch count. ✓

**Verdict:** PROCEED

---

### 1.4 Task: Update module docstring

**File:** `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/model/composition_model.py`
**Status:** EXISTS ✓

**Code snippet check:**
- Docstrings accurately describe the MoR gating behavior that will be added ✓
- No code logic changes ✓

**Verdict:** PROCEED

---

### 2. Verification Tests

**File:** `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/model/tests/test_composition_mor.py`
**Status:** WILL CREATE ✓

**Test content check:**
- `test_mor_gating_basics` — basic sanity ✓
- `test_mor_gating_affects_output` — verifies n_rounds changes output ✓
- `test_mor_gating_freeze_behavior` — verifies depth assignments are valid ✓
- `test_stored_params_matches_actual` — verifies param count ✓

**Potential issue:** The test file path `tinylab/model/tests/` may not exist. Need to check if tests live elsewhere.

Let me verify the test directory structure.

---

### Cross-cutting checks

**No two tasks modify the same file:**
- Task 1.1: `composition_model.py` (body method + docstrings)
- Task 1.2: `models.py` (_build_composition function)
- Task 1.3: `composition_model.py` (stored_params method)
- Task 1.4: `composition_model.py` (docstrings)

**Issue:** Tasks 1.1, 1.3, and 1.4 all modify `composition_model.py`. The order matters:
1.1 (body method) should come first
1.3 (stored_params) can come second
1.4 (docstrings) should come last (docstrings at top of file)

**Merge safety:** The patches target different method bodies, so they won't conflict if applied in order. ✓

**Constraints check:**
- No training runs included ✓
- No commit commands included ✓
- One file per task (mostly) ✓

---

## Verdict

**REVISE PLAN** — Need to add merge order notes for the 3 tasks that modify `composition_model.py`. Apply 1.1 → 1.3 → 1.4 in that order. Also verify the test directory exists before Phase 2.

Everything else is correct and feasible.

---

**Reviewed by:** subagent
**Date:** 2026-11-10
