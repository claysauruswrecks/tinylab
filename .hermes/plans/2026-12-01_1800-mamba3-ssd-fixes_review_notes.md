# Review: Mamba-3 SSD Alignment Fixes (2026-12-01_1800-mamba3-ssd-fixes)

**Verdict: REVISE PLAN**

---

## 1. File Existence — PASS

All four source files exist:
- `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/config.py` (871 lines)
- `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/model/ssd.py` (468 lines)
- `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/model/logo_attention.py` (648 lines)
- `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/tests/test_ssd.py` (195 lines)

---

## 2. Line Number Accuracy — FAIL

The plan's line number references are **not accurate** relative to the current source:

| Plan Reference | Plan Says | Actual |
|---|---|---|
| config.py line 165 | after `logo_global_recurrent` | ✅ Correct (line 165) |
| config.py line 272 | after LoGo validation | ✅ Close (line 272 is blank, validation ends ~line 271) |
| config.py line 396 | `model()` known set | ✅ Close (line 397 is `logo_global_recurrent`) |
| config.py line 613 | `from_dict()` known set | ✅ Correct (line 613 is `neg_floor`) |
| ssd.py line 118 | `in_proj` area | ❌ Off by ~6 (line 118 is comment about Q/K/V dims; `self.mode = mode` is at line 112) |
| ssd.py line 200 | state update | ❌ Off (line 203 is `log_A_cum.cumsum`; weighted_B is at line 230) |
| ssd.py line 300 | Step 1 in step() | ❌ Off (line 300 is `B, T, _ = x.shape`; B_mat is at line 323) |
| ssd.py line 350 | B projection in step() | ❌ Off (line 350 is `attn_w = softmax`; B_mat is at line 323) |
| logo_attention.py line 270 | step() method | ❌ Off by ~287 (step() is at line 557, not 270) |

---

## 3. Merge Conflict Analysis — FAIL

Tasks 1.2, 1.3, and 1.4 **all modify `ssd.py`** in overlapping regions (`__init__` and `_chunkwise_forward` Step 2 area). The plan provides no merge instructions or sequential ordering. These three tasks cannot be applied in parallel.

---

## 4. Code Snippet Syntax — PARTIAL

All snippets parse as valid Python syntax when stripped of context indentation. However:

- **Task 1.2**: `_compute_discrete_params_trapezoidal` declares return type `tuple[torch.Tensor, torch.Tensor]` but returns **3 values** (`log_alpha, log_beta, log_gamma`). Signature mismatch.
- **Task 1.4**: Uses `RMSNorm(...)` but `RMSNorm` is **not imported** in `ssd.py` (it's defined in `mlp.py`).

---

## 5. Verification Commands — FAIL

The verification commands in the plan will **not execute** as written:

- **Task 1.5**: `model.step(x)` returns a 4-tuple `(global_out, new_global_state, local_out, new_local_state)`, but the verification code expects `(out, cache)`. The unpacking `out, cache = model.step(x)` will raise `ValueError: too many values to unpack`.
- **Phase 3.1**: `bench_mamba3.py` calls `model.sampled_loss()` but `CompositionModel` has **no `sampled_loss` method** (only `_hapax_ce_loss`, `compiled_loss`, `full_loss`, `imitation_loss`, `unlikelihood_loss`). Also references `model._emb` which may not exist on all model types.

---

## 6. Logical/Code Errors — FAIL (6 critical issues)

### 6.1 Task 1.3: `self.simo_rank` typo (confirmed)
Line 263 of the plan uses `self.simo_rank > 1` — should be `self.mimo_rank`. The plan acknowledges this on line 271 ("Fix the typo") but the actual code snippet still contains the typo.

### 6.2 Task 1.2: Trapezoidal not applied to `_chunkwise_forward_step`
The trapezoidal discretization is only added to `_chunkwise_forward` (parallel mode). The recurrent step `_chunkwise_forward_step` is **not updated**, so autoregressive decode will use exponential-Euler even when `mamba3_trapezoidal=True`.

### 6.3 Task 1.3: MIMO einsum drops the R rank
When `mimo_rank=2`, `weighted_B` becomes `[B, nc, h*2, n_state, d_head]` but the einsum `bnhcs,bnhcd->bnhsd` still outputs `[B, nc, h, n_state, d_head]`. The R-rank dimension is **silently dropped** — the output shape doesn't expand to account for R. This is a silent correctness bug.

### 6.4 Task 1.3: References non-existent `self.ssd_B` and `self.ssd_C`
The plan's "find and replace" code references `self.ssd_B(x_c)` and `self.ssd_C(x_c)` but `ssd.py` has **no separate B/C projection layers**. B and C are projected via the unified `in_proj` (line 122) and split at lines 185-186. The plan's replacement code would not find its target strings.

### 6.5 Task 1.2: Uses `self.c` instead of `self._c`
`ssd.py` stores the config as `self._c` (line 111). The plan's code snippets use `self.c.mamba3_trapezoidal` which would raise `AttributeError`.

### 6.6 Task 1.1: Duplicate `mamba3_mimo_rank` in `from_dict()` known set
Lines 105-106 of the plan list `"mamba3_mimo_rank"` twice in the `from_dict()` known set.

---

## Summary of Required Fixes Before Proceeding

1. **Fix Task 1.3**: Rewrite the B/C projection logic to work with the actual unified `in_proj` split, not non-existent `self.ssd_B`/`self.ssd_C` layers. Fix the einsum to preserve the R-rank dimension. Fix the `self.simo_rank` typo.
2. **Fix Task 1.2**: Update the trapezoidal method signature to return 3 values. Apply trapezoidal to `_chunkwise_forward_step` as well. Change `self.c` to `self._c` throughout.
3. **Fix Task 1.4**: Import `RMSNorm` from `..mlp` (or `from .mlp import RMSNorm`).
4. **Fix Task 1.1**: Remove duplicate `mamba3_mimo_rank` from `from_dict()` known set.
5. **Fix Task 1.5**: Correct the verification command to unpack the 4-tuple return value.
6. **Fix Phase 3.1**: Replace `model.sampled_loss()` with an existing method (e.g., `model.loss()`).
7. **Add merge instructions**: Specify that Tasks 1.2 → 1.3 → 1.4 must be applied sequentially to `ssd.py`.
8. **Update line number references** to match the actual current source.

**Overall assessment**: The plan's architecture is sound (adding Mamba-3 features as optional gated modules is a good approach), but the implementation details contain multiple bugs that would prevent the code from compiling or running correctly. The plan needs substantive revision before Phase 1.
