---
title: "Test coverage + refactoring — review notes"
author: review-subagent
created: "2026-10-12"
status: review
---

# Test coverage + refactoring — Plan Review Notes

**Plan file:** `2026-10-12_1000-test-coverage-refactoring.md`
**Review date:** 2026-10-12

## Summary

The plan is well-structured and targets the right areas. However, several issues, gaps, and ordering concerns were identified that should be addressed before implementation.

---

## Issues Found

### Issue 1: Plan file path mismatch (BLOCKER)

The plan references `m2r/tests/test_select_fastest.py` and similar paths relative to `m2r/`, but the actual workspace is at `private/littlemachines/`. All file paths in the plan need to be prefixed with `m2r/` as relative paths from the `private/littlemachines/` repo root. The plan's file table (line 158-164) uses bare paths like `tests/test_select_fastest.py` which would resolve to the wrong location.

**Impact:** Tests would be created in the wrong directory or the plan would fail to guide implementation.

### Issue 2: Phase 2 test #6 is impossible — BPE tokenizers have no PUA markers

Test `test_loss_mask_amx_bpe_tokenizer` (Phase 2, item 6) claims: "PUA marker correctly identified in BPE tokenizer."

**Reality:** BPE tokenizers (both HF `bpe` and AMX `amx_bpe`) do **not** produce PUA markers. The loss mask in `dataset.py` lines 513-528 checks `if self.tokenizer.vocab_size > 256` and then looks for `[243, 176, 128, 129]`. For BPE tokenizers, vocab_size is typically 16384+ (AMX) or 50257 (HF), so the PUA check DOES enter, but BPE-encoded text will never contain those exact byte sequences. The result: BPE tokenizers produce `loss_mask = all ones` (line 528), which is the correct behavior.

**Fix:** Replace this test with `test_loss_mask_bpe_all_ones` — verify that BPE tokenizers produce all-ones masks (no PUA markers to find).

### Issue 3: Phase 2 test #7 — empty sequence edge case doesn't exist in code

Test `test_loss_mask_empty_sequence` (Phase 2, item 7): "Empty input returns empty mask."

**Reality:** `create_training_batch()` in `dataset.py` line 491 takes a `torch.Tensor` of shape `[seq_length]`. It calls `seq.unsqueeze(0)` (line 508), then iterates `range(len(ids) - 3)` (line 516). If `seq` is empty (length 0), `len(ids) - 3 = -3`, so the range is empty and the loop doesn't execute. The mask stays all-ones. This is technically reachable but the `seq_length` default is 16384 — you'd need to explicitly pass `seq_length=0` to trigger it.

**Assessment:** The test is valid as an edge case but should be marked as "defensive test" rather than "critical path." The code handles it without crashing, which is the main concern.

### Issue 4: Phase 2 test #8 — contradictory spec

Test `test_loss_mask_no_turn_assistant` (Phase 2, item 8): "Sequence without `turn:assistant` has all zeros."

**Reality:** `dataset.py` line 526-528: `if not found: loss_mask = torch.ones_like(batch, dtype=batch.dtype)`. When no turn:assistant is found, the mask is **all ones** (all graded), not all zeros. The plan says "all zeros" which is the opposite of the actual behavior.

**Fix:** Change to "all ones" — all positions are graded when no turn:assistant is found.

### Issue 5: Phase 2 test #11 — "covers full record" is not testable as stated

Test `test_sliding_window_covers_full_record` (Phase 2, item 11): "Sliding window ensures all tokens from a record are eventually yielded."

**Reality:** The current `TokenizedDataset.__iter__` doesn't have a "sliding window" in the traditional sense. It uses a `_buffer` that accumulates tokens from batched items and yields fixed-length sequences (line 480-483). Tokens don't get lost — they carry over in `_buffer`. But the test's claim about "sliding window" conflates the buffer carry-over with a concept that doesn't exist in the current code. The buffer doesn't slide — it accumulates.

**Fix:** Rename to `test_buffer_carries_over_between_yields` and test that tokens exceeding `seq_length` in `_buffer` are preserved and yielded in the next iteration.

### Issue 6: Phase 2 test #13-14 — "reasoning mode" features don't exist in dataset.py

Tests `test_reasoning_mode_generates_longer_sequences` (item 13) and `test_reasoning_mode_seq_len_cap` (item 14) reference "reasoning mode" features in the dataset.

**Reality:** `dataset.py` has no `reasoning_mode` parameter, no `seq_len_cap` handling in `create_training_batch`, and no logic for producing sequences longer than `seq_length`. The `seq_len_cap` is a CLI argument in `train.py` (line 2374) that's applied elsewhere (likely in the training loop or dataset construction), not in `create_training_batch` itself. The reasoning mode affects data formatting in `_format_lc_row` (it adds reasoning:start/end markers) but doesn't change sequence length behavior.

**Fix:** Remove these two tests from Phase 2. If seq_len_cap testing is needed, it belongs in a training loop integration test, not a dataset unit test.

### Issue 7: Phase 2 test #18 — "synthetic data source" doesn't exist

Test `test_dataset_data_source_synthetic` (Phase 2, item 18): "Synthetic data source generates data correctly."

**Reality:** `data_source` choices in `dataset.py` are: `arithmetic`, `local`, `mathcamps`, `huggingface`. There is no `synthetic` data source. The arithmetic source generates synthetic data but is not called "synthetic."

**Fix:** Either remove this test or rename it to `test_dataset_data_source_arithmetic` and test the arithmetic data generation.

### Issue 8: Phase 1 — Missing `test_write_yaml_empty_input`

The plan tests `write_yaml` with non-empty input (test #12). There's no test for calling `write_yaml([])` with an empty list — this would cause `first = entries[0] if entries else {}` to produce an empty dict, and then `first.get("data_source", "local")` would return `"local"` (safe). However, this is a boundary condition worth testing explicitly.

### Issue 9: Phase 3 — Slug dedup refactoring needs careful handling of boolean `False`

The plan says to extract `build_run_slug()` (Phase 3). Looking at the slug-building code in `build_train_args()` line 121-122:

```python
if isinstance(val, bool):
    slug_parts.append(f"{key}" if val else None)
```

When `val` is `False`, it appends `None`, which is then filtered out by line 150. This is correct — boolean flags that are `False` should not appear in the slug. But a naive extraction could lose this subtlety.

**Recommendation:** The test for `build_run_slug()` must include both `True` and `False` boolean experiment values to verify correct slug output.

### Issue 10: Phase 3 — The `run_experiment()` slug code is NOT identical to `build_train_args()` slug code

The plan states these are duplicated (line 99). Looking more carefully:

- `build_train_args()` slug (lines 105-151): builds `slug_parts`, joins with `-`, passes as `--wandb-run-name`.
- `run_experiment()` slug (lines 347-382): rebuilds the same `slug_parts` logic, joins with `-`, uses as filename prefix `metrics-{run_slug}.json`.

They are nearly identical but NOT byte-for-byte the same. The `run_experiment()` version starts at line 347 with `slug_parts = [model_type]` (same), uses the same `sweep_keys` set (same), but the comment block and exact line positions differ. The extraction is correct and safe.

### Issue 11: Phase 4 — `write_metrics()` function signature is overly complex

The plan proposes `write_metrics(metrics_dir, run_slug, status, throughput_tok_s, loss, params, trainable, l3_mb, efficiency_ratio, duration_s, tokens_seen, steps, best_val_loss, config, args)` — that's 15 parameters.

**Reality:** Looking at `train.py` lines 2247-2296, the metrics block constructs:
- `elapsed_total`, `tok_per_sec`, `final_loss`, `l3_mb`, `efficiency_ratio` from args/config
- `run_slug` from `args.wandb_run_name or args.model`
- The metrics dict includes config values accessed via `config.model.*`, `config.optim.*`, `config.data.*`, `config.train.*`

**Recommendation:** Instead of 15 parameters, the function should take a smaller set:
```python
def write_metrics(config, args, final_loss, step, tokens_seen, stored, trainable, best_val_loss, train_start) -> Path
```
The function internally computes `tok_per_sec`, `l3_mb`, `efficiency_ratio`, and `run_slug`. This matches the actual code structure more closely and reduces the chance of parameter mismatches.

### Issue 12: Phase 4 — `write_metrics()` doesn't handle the `status` field properly

In `train.py`, the metrics block always writes `status: "success"` (line 2261). The plan's function signature includes a `status` parameter, but in `train.py`, failure is handled via `raise` (the function never reaches the metrics block on failure). The `status` field should be hardcoded to `"success"` or removed from the function signature.

### Issue 13: Phase 5 — "Core model building blocks" is too broad

Phase 5 lists 7 model files and 6 test items but says "abbreviated — full list TBD." This phase has the least detail and highest risk of scope creep.

**Recommendation:** Either flesh out Phase 5 with specific test cases and file locations, or defer it to a later plan. The existing tests already cover model behavior through integration tests (see `test_model_components.py`, `test_build_model_variants.py`, `test_model_variants.py`).

---

## Reordering Recommendations

### Recommended order: Phase 3 → Phase 1 → Phase 2 → Phase 4 → Phase 5

**Rationale:**

1. **Phase 3 (slug dedup) first:** Pure refactor, no behavior change, no new code. It's a prerequisite for safe Phase 4 testing because `build_run_slug()` will be the shared function that both `launch.py` and `train.py` rely on.

2. **Phase 1 (select_fastest tests) second:** Tests the new code without requiring any refactoring. Fast to implement and verify.

3. **Phase 2 (dataset tests) third:** Core tests, but needs Phase 3's slug function as a dependency for the `create_training_batch` mask tests that reference `find_turn_assistant_pos`.

4. **Phase 4 (metrics helper) fourth:** Depends on Phase 3 (slug function). The refactoring itself is straightforward once Phase 3 is done.

5. **Phase 5 (model core tests) last:** Highest effort, lowest priority. Can be done in parallel with Phase 4 if needed.

### Alternative: Phase 3 → Phase 4 → Phase 1 → Phase 2 → Phase 5

If you want the refactoring done first to reduce cognitive load during testing, do Phase 3→4 first. The slug function and metrics helper both exist in the codebase already, so extracting them is mechanical. Then test everything.

---

## Test Completeness Assessment

### Phase 1 (`select_fastest.py`) — 16 tests
- ✅ Covers all public functions: `load_metrics`, `select_top`, `write_yaml`, `print_report`, `main`
- ✅ Good edge cases: empty file, malformed lines, file not found, all failed
- ⚠️ Missing: `test_write_yaml_empty_input` (empty list → graceful handling)
- ⚠️ Missing: `test_select_top_zero_n` (what happens when `n=0`? Returns empty list — should test)
- ✅ Good CLI tests: default, output path, report mode
- ✅ Overall: 14/16 tests are solid. Add 2 more edge cases.

### Phase 2 (`dataset.py`) — 18 tests
- ❌ Test #6 (BPE PUA) is impossible — BPE has no PUA
- ❌ Test #8 (no turn:assistant → all zeros) is wrong — should be all ones
- ❌ Tests #13-14 (reasoning mode) don't exist in dataset.py
- ❌ Test #18 (synthetic data source) doesn't exist
- ⚠️ Test #11 (sliding window covers full record) mischaracterizes the buffer mechanism
- ✅ Loss mask tests are thorough for unicode tokenizer
- ✅ Good coverage of tokenizer type selection
- ⚠️ Missing: `test_create_training_batch_shapes` — verify output tensor shapes `[1, seq_length]`
- ⚠️ Missing: `test_buffer_accumulation_across_epochs` — verify `_buffer` carries over between dataset iterations
- ⚠️ Missing: `test_pad_id_resolution` — verify `pad_id` property handles tokenizer with/without `pad_token_id`
- Overall: 10/18 tests are correct as stated. Need significant revision.

### Phase 3 (slug dedup) — 1 test
- ⚠️ Only 1 test for a function that handles 20+ sweep keys, multiple boolean flags, list values, and data file hashing
- Recommendation: Add tests for:
  - `test_slug_with_all_sweep_keys` — full experiment dict
  - `test_slug_with_boolean_true` — verifies flag appears
  - `test_slug_with_boolean_false` — verifies flag is excluded
  - `test_slug_with_list_value` — verifies list joins with `-`
  - `test_slug_with_synthetic_data` — verifies "synthetic" suffix
  - `test_slug_deterministic` — same input → same slug

### Phase 4 (metrics helper) — 1 test
- ⚠️ Only 1 test for a function that writes JSON and computes multiple derived values
- Recommendation: Add tests for:
  - `test_metrics_json_content` — verify all expected keys present
  - `test_metrics_throughput_computation` — verify tok_per_sec = tokens / elapsed
  - `test_metrics_l3_computation` — verify L3 formula
  - `test_metrics_efficiency_ratio` — verify ratio = tok_per_sec / loss
  - `test_metrics_wandb_run_name_fallback` — verify `args.model` used when `wandb_run_name` is None

### Phase 5 (model core) — 6 tests (abbreviated)
- ⚠️ No specific file locations, no specific assertions
- ⚠️ Depends on which model files are actually tested
- Recommendation: Flesh out with specific class/function targets before implementation

---

## Risk Assessment

| Risk | Severity | Likelihood | Mitigation |
|------|----------|------------|------------|
| Phase 2 tests #6, #8, #13-14, #18 are wrong/impossible | High | Certain | Fix test specs before writing |
| Slug dedup changes break metrics harvesting | High | Medium | Extract slug function, test both usages |
| Phase 5 scope creep | Medium | High | Define exact scope or defer |
| Dataset tests require HF data download | Medium | Certain | Use arithmetic data source for unit tests |
| `write_metrics()` refactoring changes JSON schema | Medium | Low | Keep all keys identical, verify with diff |

---

## Files Verified Against Plan

| Plan File Path | Actual Path | Status |
|----------------|-------------|--------|
| `m2r/bench/select_fastest.py` | `private/littlemachines/m2r/bench/select_fastest.py` | ✅ Found, 174 lines |
| `m2r/data/dataset.py` | `private/littlemachines/m2r/data/dataset.py` | ✅ Found, 629 lines |
| `m2r/bench/runners/launch.py` | `private/littlemachines/m2r/bench/runners/launch.py` | ✅ Found, 725 lines |
| `m2r/train.py` | `private/littlemachines/m2r/train.py` | ✅ Found, 2785 lines |
| `m2r/tests/test_sample_script_loss_mask.py` | `private/littlemachines/m2r/tests/test_sample_script_loss_mask.py` | ✅ Found, 317 lines |

## Existing Test Coverage (Additional Context)

The repo already has 46 test files with 682 test cases. Relevant existing tests:
- `test_loss_mask_regression.py` (70 lines) — Tests PUA encoding and loss mask for unicode/byte tokenizers
- `test_grid_launch.py` (163 lines) — Tests YAML parsing, disabled flags, data source defaults
- `test_sample_script_loss_mask.py` (317 lines) — Tests `build_loss_mask` consistency between `sample_datasets.py` and `dataset.py`
- `test_dataset_pipeline.py` — Tests dataset pipeline
- `test_dataset_tokenizer_types.py` — Tests tokenizer type selection

**Implication:** Phase 2 tests should check for overlap with existing tests to avoid duplication. Specifically, `test_loss_mask_regression.py` already covers PUA encoding and basic mask behavior. Phase 2 should focus on gaps not covered by existing tests.

---

## Conclusion

The plan is directionally correct but needs the following before implementation:

1. **Fix file paths** to use `m2r/` prefix relative to repo root
2. **Fix 4 incorrect test specs** (Phase 2 items #6, #8, #13, #14, #18)
3. **Remove tests for features that don't exist** (reasoning mode seq_len handling, synthetic data source)
4. **Add missing edge case tests** (empty input, zero-n selection, boolean False slug)
5. **Increase Phase 3/4 test coverage** (currently 1 test each for complex functions)
6. **Reduce Phase 2 to ~12 focused tests** (remove duplicates with existing tests)
7. **Reorder phases** to: 3 → 1 → 2 → 4 → 5 (or 3 → 4 → 1 → 2 → 5)
8. **Flesh out or defer Phase 5** (too vague for implementation)
