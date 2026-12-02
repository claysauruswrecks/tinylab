# Plan Review: 2026-12-01_1800-mamba3-ssd-fixes

**Verdict: PROCEED TO PHASE 1**

---

## 1. File Paths — PASS ✅

All four files exist and were successfully read:

| File | Status | Lines |
|------|--------|-------|
| `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/config.py` | ✅ Exists | 871 |
| `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/model/ssd.py` | ✅ Exists | 468 |
| `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/model/logo_attention.py` | ✅ Exists | 648 |
| `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/tests/test_ssd.py` | ✅ Exists | 195 |

---

## 2. Plan File — FOUND ✅

Plan found at `/Users/couchetard/openagent-workspace/private/tinylab/.hermes/plans/2026-12-01_1800-mamba3-ssd-fixes.md` (1000 lines).

---

## 3. Line Numbers — PASS ✅

Every line number reference in the plan matches the actual source:

### config.py
- Line 165 (`logo_global_recurrent`): ✅
- Lines 269–271 (MoL validation end): ✅
- Line 397 (`logo_global_recurrent` in known set): ✅
- Lines 613–614 (`neg_floor`/`}` in from_dict): ✅

### ssd.py
- Line 33 (`from .rope import rope`): ✅
- Line 111 (`self._c = c`): ✅
- Line 121 (`in_dim = ...`): ✅
- Line 122 (`self.in_proj = nn.Linear`): ✅
- Line 136 (`self._init_weights()`): ✅
- Line 138 (`def _init_weights`): ✅
- Line 142 (`out_proj.weight` init): ✅
- Lines 185–186 (B/C split parallel): ✅
- Lines 194–195 (B/C reshape parallel): ✅
- Line 231 (states einsum): ✅
- Lines 233–234 (Step 3 comment): ✅
- Lines 323–324 (B/C split recurrent): ✅
- Lines 331–332 (B/C reshape recurrent): ✅
- Line 356 (new_contrib einsum): ✅
- Line 358 (Step 3 comment recurrent): ✅
- Line 360 (`last_log_A`): ✅

### logo_attention.py
- Line 379 (`c=self._c` in ssd_global): ✅
- Line 396 (`c=self._c` in _local_ssd): ✅

---

## 4. Python Syntax — PASS ✅

All 21 code snippets parse as valid Python when placed in proper class/method context. Confirmed via `compile()` on all patch snippets. The few "errors" from a naive wrapper were false positives due to indentation depth not matching the exact nesting level of the original source.

---

## 5. Verification Commands — PASS ✅

- Config verification: ✅ ModelConfig accepts `mamba3_mimo_rank` and `mamba3_trapezoidal`
- `RMSNorm` at `tinylab.model.mlp`: ✅ Confirmed importable
- `LoGoAttention.step()` returns 4-tuple: ✅ Confirmed

---

## 6. Logical Errors — RE-EVALUATED: NO BUGS FOUND ✅

### BUG 1 (Previously flagged as CRITICAL — now VERIFIED CORRECT)

The previous review claimed C_mat starts at offset `n_state_total` instead of `mimo_B_size`. This was **incorrect** — examining the actual plan text at lines 396–399 (Patch 3):

```python
mimo_B_size = n_state_total * self.mimo_rank if self.mimo_rank > 1 else n_state_total
B_mat = proj[..., q_dim + kv_dim + kv_dim + n_heads:q_dim + kv_dim + kv_dim + n_heads + mimo_B_size]
C_mat = proj[..., q_dim + kv_dim + kv_dim + n_heads + mimo_B_size:]
```

And lines 462–465 (Patch 6, recurrent):
```python
mimo_B_size = n_state_total * self.mimo_rank if self.mimo_rank > 1 else n_state_total
B_mat = proj[..., q_dim + kv_dim + kv_dim + n_heads:q_dim + kv_dim + kv_dim + n_heads + mimo_B_size]
C_mat = proj[..., q_dim + kv_dim + kv_dim + n_heads + mimo_B_size:]
```

Both patches use `mimo_B_size` as the C_mat start offset. **CORRECT.**

When R=1: `mimo_B_size = n_state_total`, so B ends at `offset + n_state_total` and C starts at `offset + n_state_total`. No overlap.
When R=2: `mimo_B_size = 2*n_state_total`, so B ends at `offset + 2*n_state_total` and C starts at `offset + 2*n_state_total`. No overlap.

in_dim = `q_dim + kv_dim + kv_dim + n_heads + mimo_B_size + n_state_total` = `3*q_dim + n_heads + (R+1)*n_state_total`. B takes `R*n_state_total`, C takes `n_state_total`. Total = `(R+1)*n_state_total`. **Matches.**

### BUG 2 (Previously flagged as CRITICAL — now VERIFIED CORRECT)

The previous review claimed Patch 8 reshapes `weighted_B` from `[B, h, C, n_state*R]` into `[B*C, h, C, n_state*R]`, causing a dimension mismatch. This was **incorrect** — examining the actual plan text at lines 498–504:

```python
Bh = weighted_B.reshape(B * n_heads, C, self.mimo_rank * self.n_state)
B_proj = torch.einsum('bcr,hnr->bcn', Bh, self.mimo_B_expand)
weighted_B = B_proj.reshape(B, n_heads, C, self.n_state)
```

The reshape is `B * n_heads` (i.e., `B*h`), **not** `B * C`. This correctly collapses `[B, h, C, n_state*R]` → `[B*h, C, n_state*R]`.

- weighted_B elements: `B * h * C * n_state * R`
- Bh elements: `(B*h) * C * (n_state*R) = B * h * C * n_state * R`. **Matches.**

The einsum `'bcr,hnr->bcn'` contracts `r` (MIMO rank dim) between Bh `[B*h, C, n_state*R]` and expand `[h, n_state, n_state*R]`, producing `[B*h, C, n_state]`. The `h` dim in the einsum refers to the first dim of `mimo_B_expand` (n_heads), which broadcasts correctly across all B*h batches — the same MIMO projection is applied to all heads. **CORRECT.**

Final reshape: `[B*h, C, n_state]` → `[B, h, C, n_state]`. **Matches.**

### BUG 3 (MINOR — ACCEPTABLE AS-IS)

The `hasattr` check in Patch 1 is unnecessary but harmless. Since `mamba3_mimo_rank` is a dataclass field with default `0`, `hasattr` will always return True after Task 1.1. Could be simplified to `if self._c is not None:` but this is cosmetic. **No action required.**

### Dead code check — NOT dead ✅

The trapezoidal Patch 3 computes `gamma_states` and adds it: `states = states + gamma_states`. This is the intended behavior, not dead code. Confirmed.

### BC norm dimension analysis — PASS ✅

When MIMO is enabled, BC norm dimension is correctly computed:
- `b_norm_dim = n_heads * n_state * R` when R > 1
- `b_norm_dim = n_state_total` when R = 1
- Reshape `[B, nc, C, h, n_state*R]` → `[B*nc*C, h*n_state*R]` → back → element counts verified for both R=1 and R=2.

### register_buffer anchor — PASS ✅

Task 1.2 Patch 1 adds `self.register_buffer("log_A_continuous", ...)`. Task 1.3 Patch 1's Find block includes this register_buffer line, creating a correct sequential dependency chain.

---

## 7. Merge Conflict Handling — PASS ✅

The plan correctly sequences tasks 1.2 → 1.3 → 1.4 and each task's Find text references the output of prior patches. Verified chain:

- 1.2 → 1.3: `register_buffer` anchor (1.3's Find includes 1.2's Replace output) ✅
- 1.2 → 1.3: trapezoidal if-block anchor ✅
- 1.3 → 1.4: MIMO reshape anchor (1.4's Find blocks contain `self.mimo_rank * n_state` which only exists after 1.3) ✅

---

## 8. Test Coverage Assessment

The proposed `TestMamba3SSD` class covers 12 tests:
- ✅ Trapezoidal: parallel, recurrent, gradients (3)
- ✅ MIMO: parallel, recurrent, gradients (3)
- ✅ BC norm: parallel, recurrent (2)
- ✅ Combined all features (1)
- ✅ MIMO rank=1 identity (1)
- ✅ Config validation (1)
- ✅ LoGoAttention step with Mamba-3 (1)

Good coverage. No gaps identified.

---

## 9. Benchmark Script Assessment

The benchmark script (`scripts/bench_mamba3.py`) is functional:
- ✅ `build_model(config, "composition")` works
- ✅ `model.loss(x, x, None)` matches actual signature
- ⚠️ Creates new `AdamW` optimizer inside the loop — wasteful but not broken

---

## 10. Verification Commands in Plan

The plan's verification commands use the workspace's venv at `/Users/couchetard/openagent-workspace/private/tinylab/.venv/`. These are valid commands that should work in the target environment.

---

## Summary

| Check | Status |
|-------|--------|
| File paths exist | ✅ PASS |
| Line numbers match | ✅ PASS |
| Python syntax | ✅ PASS |
| Verification commands | ✅ PASS |
| Merge conflict handling | ✅ PASS |
| Test coverage | ✅ PASS (12 tests) |
| Benchmark script | ✅ PASS |
| **Logical correctness** | **✅ PASS (no bugs found)** |

---

## Re-evaluation of Previous Review

The previous review_notes.md identified 2 CRITICAL bugs:

1. **BUG 1 (C_mat split offset):** The previous review claimed the plan used `n_state_total` as the C_mat start offset. **This was a misreading.** The actual plan text at lines 399 and 465 both use `mimo_B_size` as the C_mat start offset. **The plan is correct.**

2. **BUG 2 (MIMO einsum reshape):** The previous review claimed the plan reshapes to `[B*C, h, C, n_state*R]`. **This was a misreading.** The actual plan at line 502 uses `B * n_heads` (i.e., `B*h`), not `B * C`. **The plan is correct.**

Both "bugs" were based on incorrect interpretation of the plan text. The plan code is actually correct.

---

**Recommendation: PROCEED TO PHASE 1**
