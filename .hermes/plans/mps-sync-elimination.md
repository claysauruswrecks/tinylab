# Plan: Eliminate MPS GPU Synchronization Bottlenecks

## Problem

On macOS MPS, every `.item()` call on a GPU tensor forces a full device synchronization — the GPU must drain its entire kernel queue before the scalar can be read. This is confirmed by:

- **Ajish Pradeep's benchmark** (2026): Reading 22 gradient norms per step made training **5.6× slower** at small batch sizes. Loss every step = 6% overhead.
- **SharedLLM "Bet 17"**: Per-layer `.item()` in forward hooks = **40% overhead** on MPS (vs 10-15% on CUDA).
- **NVIDIA CUDA Graph docs**: `.item()` triggers `cuStreamSynchronize` under the hood. On MPS, the sync cost dominates for small models.

Our training loop has **12+ `.item()` calls per step** on MPS tensors, each forcing a GPU drain.

## Strategy

**Deferred extraction**: Keep all statistics as tensors on MPS during the forward/backward pass. Extract scalars via `.item()` only once, after all GPU work is complete (post-optimizer-step). This converts `N` syncs per step into `1` sync per step.

## Completed Changes

### 1. `tinylab/train/loop.py` — Main training loop

#### Site A: Gradient-overlap tracking (lines 312-336) ✅

**Before**: 3 separate `.item()` calls per step (grad_norm, grad_dot_avg, _avg_norm_sq)
**After**: All norms kept as tensors, extracted once at `step % effective_log_every == 0`. Fixed pyright issue where `grad_dot_avg` was `0.0` (float) on first step — now only extracted when `_grad_avg is not None`.

#### Site B: Per-step gradient stats in `_log_step` (line 1150) ✅

**Before**: Loop over all parameters calling `.item()` per gradient norm
**After**: Accumulate `p.grad.norm() ** 2` into single tensor `grad_norm_sq_tensor`, extract once with `.sqrt().item()`

#### Site C: Validation loss dedup (line 1390) ✅

**Before**: Two separate `loss.item()` calls (one for Pareto dict, one for W&B log)
**After**: Single `_train_loss = loss.item()`, reused for both

#### Site D: Per-layer validation gradient (line 1329) ✅

**Before**: Per-parameter `.item()` inside validation gradient loop
**After**: Collect tensors, `torch.stack(grad_vals).mean().item()` — one extract per layer

#### Additional: `_log_step` loss extraction (lines 351, 510) ✅

**Before**: `loss.item()` called inside `_log_step` — sync at every log step
**After**: Loss extracted in the loop before calling `_log_step`, passed as `loss_val` parameter. `_log_step` now takes `loss_val` as its 5th parameter.

### 2. `tinylab/train/eval.py` — Evaluation loss ✅

#### Site E: All three loss accumulation sites ✅

- **`evaluate()`** (line 97): `total_loss` now tensor on device, `.sum().item()` at return
- **`icl_probe_reverse_string()`** (line 195): `total_reverse_loss` now tensor, `.sum().item()` at return
- **`icl_probe_sum_mod_256()`** (line 245): `total_loss` now tensor, `.sum().item()` at return

### 3. Remaining `.item()` calls (not changed — justified)

| File:Line | Context | Why left |
|-----------|---------|----------|
| loop.py:627 | Final metrics `loss.item()` | Runs once at end of training, negligible |
| loop.py:821, 848 | Reasoning mode token generation | Inside `torch.no_grad()`, per-token (10-50 tokens), not per-step |
| loop.py:953 | `answer_loss.item()` in REINFORCE | One per reasoning batch, needed for baseline EMA |
| snapshot.py:379 | Snapshot loss logging | Runs during validation (already a sync point) |
| snapshot.py:475, 508, 519, 521, 535 | Generation loop EOS checks | Per-token sync in autoregressive loop — would need tensor comparison refactoring |
| snapshot.py:846 | Top-k selection | Control flow, needed for generation |
| eval.py:248 | `pred = logit_z.argmax().item() - 11` | Control flow, needed for accuracy check |

## Verification

- ✅ All modules import successfully
- ✅ 257 tests pass (excluding 3 pre-existing failures unrelated to these changes)
- ✅ `_log_step` signature updated: new `loss_val` parameter at index 4
- ✅ Syntax validated via AST parse
- ✅ Pyright clean on loop.py and eval.py (after fixes)

## Impact Summary

**Syncs eliminated per training step:**
- ~20+ per-parameter `.item()` calls → 1 tensor extraction (Site B)
- 3 separate norm extractions → 1 batch extraction (Site A)
- 2 `loss.item()` calls → 1 (Site C)
- Per-parameter validation gradients → 1 per layer (Site D)
- Per-batch eval loss → 1 per eval run (Site E)

**Estimated MPS speedup:** Based on SharedLLM data, per-parameter gradient norm extraction was the dominant sync source. Converting N parameter syncs → 1 sync should yield measurable improvement, especially on small models where sync overhead dominates compute time.
