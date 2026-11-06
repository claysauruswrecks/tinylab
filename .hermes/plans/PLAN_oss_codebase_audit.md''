# Plan: OSS Codebase Audit — Bug Fixes and Test Quality

## Phase 0: Source Review (done)

Traced all essential paths:
- **Training entry**: `tinylab/train/main.py` → `training_loop()` → `_run_standard_step()` / `_run_reasoning_step()` → `model.loss()` → `model.body()` → Block forward
- **Eval path**: `evaluate()` → `align_next_token()` → `model.loss()` → `full_loss()`
- **ICL probes**: `icl_probe_reverse_string()` + `icl_probe_sum_mod_256()` → `model.body()` → direct logits
- **Inference**: `generate()` → `model.body()` → `model.tied_logits()` → top-k / argmax
- **Data pipeline**: `TokenizedDataset.__iter__()` → `_process_batch()` → `create_training_batch()` → `{input_ids, labels, loss_mask}`
- **Model body**: `emb[idx]` → blocks (swa/lin) → `nf(x)`
- **Loss**: `full_loss()` → `body()` → `tied_logits()` → log_softmax → gather → weighted mean

## Bugs Found

### BUG-1 (CRITICAL): `answer_loss` computed but discarded in `_run_reasoning_step`
**File**: `tinylab/train/loop.py`, lines 498-538
**What**: The function computes `answer_loss` and `advantage`, but returns only `loss` (the full sequence loss). The REINFORCE advantage is never applied. The function signature returns `torch.Tensor` but the advantage computation is dead code.
**Impact**: Reasoning mode trains on the wrong signal. The model sees full-sequence loss instead of graded answer loss, and the REINFORCE bonus/penalty is never applied.
**Fix**: Use `answer_loss` (or `loss + advantage`) as the returned loss.

### BUG-2 (CRITICAL): `_compiled_logits` does not exist — `torch.compile` path is dead code
**File**: `tinylab/train/loop.py`, line 557
**What**: `_run_standard_step` calls `model._compiled_logits(model, idx, None)` but no such method exists on any model class. `enable_compile()` sets `_compiled_loss_fn`, not `_compiled_logits`. The `hasattr(model, "_compiled_logits")` check on lines 574/583 always returns False, so the compiled path is never taken.
**Impact**: Setting `--compile` flag does nothing. The model trains without compilation.
**Fix**: Replace `_compiled_logits` call with `_compiled_loss_fn(idx, tgt, None)`, or fix the check to use `_compiled_loss_fn`.

### BUG-3 (MODERATE): `loss()` method never dispatches to `sampled_loss`
**File**: `tinylab/model/core.py`, lines 425-439
**What**: The `loss()` method only dispatches to `full_loss()` (or `adaptive_loss`). `sampled_loss()` is defined but never called from the training path. The `TrainConfig.loss = "factorized"` default suggests sampled loss was intended but the dispatch is missing.
**Impact**: Training always uses exact softmax (too slow for large vocabularies). The sampled loss path is dead code.
**Fix**: Add dispatch logic: if `n_clusters > 0` or config indicates sampled, call `sampled_loss()`.

### BUG-4 (MODERATE): `train/eval.py` evaluate() uses `model.loss()` with `loss_mask` but `model.loss()` always calls `full_loss()` — validation is too slow
**File**: `tinylab/train/eval.py`, line 54
**What**: Validation calls `model.loss(idx, tgt, mask, loss_mask=graded)` which dispatches to `full_loss()`. For a 16K sequence with 16K vocab, this computes exact softmax over the entire vocabulary for every position. This is fine for a small model but will be extremely slow for larger ones.
**Impact**: Validation is slow and may time out on longer sequences.
**Fix**: Use a smaller subsample for validation, or add a fast-loss path for eval.

### BUG-5 (LOW): Hardcoded `gate_scale = 0` in `LinearAttentionBlock.forward` disables decay
**File**: `tinylab/model/core.py`, lines 215-218
**What**: Line 217 has `a = torch.zeros_like(a)` which overrides the computed gate decay. The comment says "DIAGNOSTIC" but is NOT behind an environment variable. This makes linear attention pure accumulation (no forgetting).
**Impact**: V2Model and HybridModel's linear attention layers cannot forget. All positions accumulate equally.
**Fix**: Remove the hardcoded zero, or gate it behind `M2R_DIAGNOSTIC_PURE_ACCUMULATION=1`.

### BUG-6 (LOW): Duplicate padding logic in 4 locations
**Files**: `train/loop.py` (2x), `train/eval.py`, `infer.py`
**What**: The same `_pad_to_fit` / `_pad_sequence` logic is copy-pasted in 4 places. Any change to the padding algorithm requires 4 edits.
**Impact**: Risk of drift — one location could be fixed while others remain buggy.
**Fix**: Extract to `tinylab/train/utils.py` or `tinylab/model/utils.py`.

### BUG-7 (LOW): `scores_last_position` checks class name string only
**File**: `tinylab/training/next_token.py`, line 32
**What**: `scores_last_position(model)` checks `type(model).__name__ in LAST_POSITION_MODELS`. This is fragile — if a model class is renamed or a new model is added without updating the list, the behavior silently changes.
**Impact**: New model types may not get correct loss alignment without manual list updates.
**Fix**: Add a `scores_last_position` attribute to model classes, defaulting to False.

## Test Quality Assessment

### Good tests (substantive, clear assertions)
- `test_next_token_align.py` — 12 asserts, tests the core training contract
- `test_model_core.py` — 44 asserts, well-structured with fixtures
- `test_pua_decoding.py` — 21 asserts, tests special token decoding
- `test_special_tokens.py` — 17 asserts, clear unit tests
- `test_tokenizer.py` — 41 asserts, comprehensive tokenizer tests
- `test_training_methods.py` — 89 asserts, thorough model method tests
- `test_min_cfg_factory.py` — 97 asserts, parameterized tests
- `test_snapshot_decoding.py` — 23 asserts, snapshot format tests

### Tests needing improvement
- `test_dataset.py` (260 lines, 23 asserts) — imports HF streaming, should mock the dataset
- `test_integration.py` (166 lines, 9 asserts) — only 9 asserts for 166 lines, should test more
- `test_sample_script_loss_mask.py` (317 lines, 47 asserts) — imports HF, should use mock data
- `test_snapshot_rendering.py` (276 lines, 21 asserts) — imports HF, should use mock data
- `test_dataset_pipeline.py` (240 lines, 27 asserts) — imports HF, should use mock data

### Tests with no asserts
- None found (all test files with `def test_` have at least one assert)

### Test structure issues
1. **No `conftest.py` fixtures for model creation** — most tests repeat `ModelConfig(...)` boilerplate
2. **No `@pytest.mark.slow` markers** — tests that take >10s should be marked
3. **No `@pytest.mark.network` markers** — tests that need HF datasets should be marked
4. **Tests don't use `torch.no_grad()`** — some tests compute gradients unnecessarily

## Plan

### Task 1: Fix BUG-1 — reason_loss uses wrong loss value
- Read `tinylab/train/loop.py` lines 489-538
- Change `_run_reasoning_step` to return `answer_loss` (or `loss + advantage`) instead of `loss`
- Add a comment explaining the REINFORCE advantage computation
- Write test to verify reasoning mode returns non-zero advantage

### Task 2: Fix BUG-2 — torch.compile path is dead code
- Read `tinylab/train/loop.py` lines 556-591
- Replace `_compiled_logits(model, idx, None)` with `_compiled_loss_fn(idx, tgt, None)`
- Update `hasattr` check from `_compiled_logits` to `_compiled_loss_fn`
- Write test to verify `--compile` flag actually uses compiled path

### Task 3: Fix BUG-5 — hardcoded gate_scale=0
- Read `tinylab/model/core.py` lines 215-218
- Remove the hardcoded `a = torch.zeros_like(a)` line
- Gate behind `M2R_DIAGNOSTIC_PURE_ACCUMULATION` env var if needed for experiments
- Write test to verify linear attention decay is non-zero

### Task 4: Extract shared padding logic
- Read all 4 padding implementations
- Extract to `tinylab/train/utils.py:pad_to_fit()`
- Replace all 4 callers
- Write test for the padding function

### Task 5: Add test quality improvements
- Add `@pytest.mark.slow` and `@pytest.mark.network` markers
- Add `torch.no_grad()` to tests that don't need gradients
- Add conftest fixtures for small model creation
- Mock HF dataset in tests that import it

### Task 6: Add `scores_last_position` attribute to model classes
- Read `tinylab/training/next_token.py` and `tinylab/model/core.py`
- Add `scores_last_position = False` to `Model`, `V2Model`, `HybridModel`
- Set `scores_last_position = True` in RLTModel, CoconutModel, etc.
- Update `scores_last_position()` to check attribute instead of string matching
