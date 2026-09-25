# Phase 0 Plan Review — FPRM Fixed-Point Adaptive Halting

**Date:** 2026-09-25  
**Plan:** `.hermes/plans/2026-09-25_194807-phase9-fprm.md`  
**Reviewer:** Phase 0 Plan Review Subagent

---

## 1. Wiki Concepts Coverage

| Wiki Concept | Covered in Plan? | Notes |
|---|---|---|
| Fixed-point loop (h_{t+1} = f(h_t)) | ✅ | body() implements the loop correctly |
| Adaptive halting (fp_thresh + stepsize + stepsize_decay + decay_patience) | ✅ | cont() checks all three conditions |
| Fixed-point state (y, residues, stepsize, patience, iter_idx, best_residues) | ✅ | FixedPointState covers all six fields |
| Signal propagation (pre-norm + residual scaling) | ⚠️ | Params in constructor but **not used in the loop** |
| max_iter_dist training modes (det/gamma/expon) | ⚠️ | `_sample_max_iter` has a bug (see §3) |
| n_backwards_L (with-grad FP steps) | ⚠️ | Param in constructor but **not used in body()** |
| residual_scale, alpha_1_init, alpha_2_init | ❌ | Params accepted but **never applied** |
| additive_noise_std | ❌ | Not in plan's FixedPointState at all |
| outlier_quantile for cont() | ⚠️ | Hardcoded 0.75 (= 1-0.25) — matches default but not configurable |

---

## 2. Vendor Code Comparison

### 2.1 FixedPointOptimizer — Method Alignment

| Vendor Method | Plan Equivalent | Match? | Notes |
|---|---|---|---|
| `reset(reset_flag, shape, dtype, device, state, reset_metadata)` | `reset(batch_size, seq_len, d_model, dtype, device)` | ⚠️ | Plan omits `reset_flag` batch-level reset logic and `reset_metadata` parameter. Vendor handles partial batch reset with `torch.where(reset_flag_3d, ...)`. Plan always resets everything. |
| `step(state, y)` | `step(state, y_new)` | ✅ | Core blending formula matches: `y = y_new * stepsize + y * (1 - stepsize)`. Residue computation matches. |
| `cont(state, thresh)` | `cont(state, max_iter)` | ⚠️ | Plan passes `max_iter` as `thresh` in the `while` condition, but `cont()` uses `max_iter` correctly as the iteration budget check. The parameter naming is misleading though — `thresh` in vendor means `fp_thresh`, not `max_iter`. |
| `detach_state(state)` | N/A | ❌ | Plan does not implement detach_state. Vendor uses this to detach all tensors in state (for eval-mode inference without gradient tracking through the state machine). |

### 2.2 Missing Vendor Features in Plan

| Vendor Feature | Present in Plan? | Impact |
|---|---|---|
| `additive_noise_std` in step() | ❌ | Vendor adds `additive_noise_std * torch.randn_like(state['y'])` to the blended state. This is a regularization technique during training. |
| `stepsize_decay_train` / `stepsize_decay_eval` (separate) | ❌ | Plan uses single `stepsize_decay`. Vendor has `stepsize_decay_train=0.9` and `stepsize_decay_eval=0.99`. Plan should use `self.training` to select. |
| `fixed_init` with trunc_normal | ⚠️ | Plan implements fixed_init but uses `torch.empty().normal_()` instead of `trunc_normal_init_`. |
| `eps` in reset() best_residues | ✅ | Both initialize `best_residues = torch.inf`. |
| Per-batch stepsize tensor | ✅ | Both use `(1, 1, 1)` shaped stepsize for broadcasting. |

### 2.3 `_sample_max_iter` — Bug Found

Vendor uses scipy:
```python
gamma.rvs(a=self.config.gamma_alpha, scale=self.config.gamma_scale)
expon.rvs(scale=self.config.expon_scale)
```

Plan uses PyTorch:
```python
torch.gamma(torch.tensor(alpha), torch.tensor(scale/alpha))  # WRONG
torch.exponential(torch.tensor(1.0 / expon_scale))           # Correct
```

**The gamma sampling is wrong.** PyTorch's `torch.gamma(input, beta)` uses `beta` as the inverse scale. The correct conversion should be `torch.gamma(torch.tensor(alpha), torch.tensor(1.0/scale))`. The plan passes `scale/alpha` instead of `1/scale`, which produces a completely wrong distribution (mean would be `alpha * (alpha/scale)` instead of `alpha * scale`).

### 2.4 Cont() Halting — Quantile Mismatch

Vendor uses configurable `outlier_quantile` (default 0.25):
```python
q = 1 - self.outlier_quantile if self.training else 1.0
```
During training: `quantile(residues, q=0.75)`. During eval: `quantile(residues, q=1.0)`.

Plan hardcodes `q=0.75` always. During eval it should use `q=1.0` (full max) to be conservative, matching vendor behavior. This means the plan's eval halting is **aggressive** — it may halt earlier than the vendor at eval because the 75th percentile is lower than the true max.

---

## 3. Integration Consistency with Existing M2R Models

### 3.1 API Consistency

| Method | V0 Model | CoconutModel | Plan FPRMModel | Match? |
|---|---|---|---|---|
| `body(idx, mask)` | ✅ | ✅ (via encode+generate) | ✅ | ✅ |
| `tied_logits(hidden)` | ✅ | ✅ | ✅ | ✅ |
| `full_loss(idx, tgt, mask)` | ✅ | ✅ | ✅ | ✅ |
| `stored_params()` | ✅ | ✅ | ✅ | ✅ |
| `flat_bias()` | ✅ | ✅ | ✅ (returns None) | ✅ |
| `moe_layers()` | ✅ | ✅ | ✅ (returns []) | ✅ |
| `touched()` | ✅ | ✅ | ✅ (returns []) | ✅ |
| `_take_aux()` | ✅ | ✅ | ✅ (returns None) | ✅ |

**Verdict:** API is consistent with existing models.

### 3.2 Constructor Signature Differences

V0 Model: `Model(c: ModelConfig)`  
CoconutModel: `CoconutModel(c: ModelConfig, n_layers=6, latent_tokens=4)`  
Plan FPRMModel: Takes ~14 constructor params instead of reading them from ModelConfig.

**Issue:** The plan does not read FPRM-specific config from ModelConfig. If a user wants to swap between `v0` and `v0-fprm` via CLI, they'd need to manually pass all FP parameters. The plan's `build_model()` in train.py only passes `fp_thresh` and `max_iter` via kwargs — everything else uses defaults.

### 3.3 Dead Code Artifact

**Critical bug in `body()` at line 466:**
```python
h_norm = self.fp_state.__class__.__bases__[0]  # placeholder
```
This line assigns the `torch.nn.Module` base class to `h_norm` and is immediately overwritten by line 468. It's clearly a copy-paste/placeholder artifact that should be deleted. It does nothing harmful (line 468 overwrites it), but it's sloppy and will confuse any code reviewer.

---

## 4. Test Coverage Assessment

### 4.1 What's Tested

| Test Category | Tests | Coverage |
|---|---|---|
| Init/basic params | 3 tests | ✅ |
| Forward shape/finiteness | 3 tests | ✅ |
| Max_iter budget enforcement | 1 test | ✅ |
| Low/high fp_thresh convergence | 2 tests | ✅ |
| Loss computation (scalar, backward) | 2 tests | ✅ |
| FixedPointState reset shape | 1 test | ✅ |
| FixedPointState.step iter_idx | 1 test | ✅ |
| FixedPointState.step blending | 2 tests | ✅ |
| cont() max_iter exit | 1 test | ✅ |

### 4.2 Missing Tests

| Missing Test | Priority | Why |
|---|---|---|
| max_iter_dist gamma sampling distribution | High | `_sample_max_iter` has a bug; no test verifies gamma/expon sampling |
| max_iter_dist expon sampling | Medium | Same as above |
| stepsize_decay when patience exhausted | High | Core adaptive halting behavior — not tested |
| cont() with varying residue thresholds | Medium | Tests the actual convergence logic |
| FixedPointState with fixed_init | Medium | fixed_init path not tested |
| Train vs eval stepsize_decay | Medium | Vendor uses different decays; plan doesn't either |
| Detach behavior (no grad through state) | Medium | Should verify gradients flow through `y` but not through state tracking |
| Edge case: stepsize=1.0 (no blending) | Low | Partially tested in `test_distinct_stepsize_blending` |
| Batch-level reset behavior | Medium | Plan omits partial-batch reset; no test covers this |
| `outlier_quantile` behavior in cont() | Low | Not configurable in plan but expected behavior not tested |

---

## 5. CLI / Train Integration Issues

### 5.1 Missing CLI Args

Plan adds only `--fprm` and `--max-iter`. Missing flags that should be exposed:
- `--fp-thresh` (default 0.1)
- `--stepsize` (default 1.0)
- `--stepsize-decay` (default 0.9)
- `--decay-patience` (default 5)
- `--max-iter-dist` (default "det", choices: det/gamma/expon)
- `--init-std` (default 1.0)
- `--gamma-alpha`, `--gamma-scale`, `--expon-scale`
- `--fixed-init` (boolean flag)

### 5.2 build_model() Parameter Passing

Plan's build_model() only passes `fp_thresh` and `max_iter` from kwargs. All other FPRM params use constructor defaults regardless of CLI args. This means users cannot exercise different FPRM configurations from the command line.

---

## 6. Edge Cases and Inconsistencies

### 6.1 Critical

1. **`_sample_max_iter` gamma bug** — `torch.gamma(alpha, scale/alpha)` produces wrong distribution. Should be `torch.gamma(alpha, 1/scale)`.
2. **Dead code line** in `body()` — `self.fp_state.__class__.__bases__[0]` placeholder.
3. **`n_backwards_L` unused** — constructor accepts it but body() always runs single-step forward. Vendor uses this for differentiating through N backprop steps.

### 6.2 Significant

4. **`additive_noise_std` missing** — vendor adds noise during training; plan omits this.
5. **No train/eval stepsize_decay differentiation** — vendor uses 0.9 for train, 0.99 for eval. Plan uses single value.
6. **cont() eval quantile** — plan uses q=0.75 in both train and eval. Vendor uses q=0.75 for train, q=1.0 for eval (more conservative at eval).
7. **fixed_init uses normal_ not trunc_normal_** — vendor uses `trunc_normal_init_` for bounded initialization.
8. **reset() interface** — plan doesn't support partial batch resets (no `reset_flag`). This may be intentional simplification but differs from vendor.

### 6.3 Minor

9. **alpha_1_init / alpha_2_init / residual_scale** accepted in constructor but never used. These are for signal propagation across iterations per the wiki.
10. **outlier_quantile hardcoded** to 0.75 in cont(). Should be configurable or use `self.fp_state` parameter.
11. **No sampled_loss** — plan mentions it but only implements full_loss. The V0 Model uses sampled_loss for training efficiency.

---

## 7. Final Verdict: REVISE PLAN

The plan is structurally sound and covers the core fixed-point loop concept, but has **critical bugs** and **significant omissions** that must be fixed before Phase 1 implementation:

### Must-Fix Before Phase 1

| # | Issue | Fix |
|---|---|---|
| 1 | `_sample_max_iter` gamma distribution wrong | Change `torch.tensor(self.gamma_scale / self.gamma_alpha)` → `torch.tensor(1.0 / self.gamma_scale)` |
| 2 | Dead code line in `body()` at line 466 | Delete `h_norm = self.fp_state.__class__.__bases__[0]` |
| 3 | `additive_noise_std` missing from FixedPointState | Add to constructor and step() method |
| 4 | `n_backwards_L` unused | Either implement forward-backward loop or remove param |
| 5 | Train/eval stepsize_decay not differentiated | Use `self.stepsize_decay_train if self.training else self.stepsize_decay_eval` |
| 6 | cont() eval quantile should use q=1.0 | Add `q = 0.75 if self.training else 1.0` |
| 7 | fixed_init uses normal_ not trunc_normal_ | Import `trunc_normal_init_` from vendor and use it |
| 8 | Missing CLI args | Add `--fp-thresh`, `--stepsize`, `--decay-patience`, `--max-iter-dist`, `--init-std`, `--stepsize-decay` |
| 9 | build_model() only passes 2 of 14+ FPRM params | Pass all FPRM-relevant CLI args |
| 10 | Missing tests for stepsize_decay, gamma/expon sampling, fixed_init, train vs eval | Add to test suite |

### Optional (Nice-to-Have for Phase 1+)

| # | Issue | Suggestion |
|---|---|---|
| 11 | alpha_1_init / alpha_2_init unused | Implement pre-norm residual scaling in the loop |
| 12 | No sampled_loss | Add sampled_loss if training efficiency is needed |
| 13 | reset() doesn't support batch-level reset | Consider adding `reset_flag` support if multi-seq batches needed |
| 14 | outlier_quantile hardcoded | Pass through as constructor param |
| 15 | No detach_state method | Add if eval-mode gradient detachment through state is needed |
