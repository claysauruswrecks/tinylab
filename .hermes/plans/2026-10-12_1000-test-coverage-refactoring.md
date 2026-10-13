---
title: "Test coverage + refactoring — priority order"
author: couchetard
created: "2026-10-12"
status: draft
reviewed: "2026-10-12"
---

# Test coverage + refactoring — priority order

## Goal

Address test coverage gaps and code quality issues in severity order.

## Current State

- 106 source files (excl. scripts/tests)
- 46 test files, 682 test cases
- 18 modules fully covered, 55 completely untested
- Recent additions: `select_fastest.py`, metrics harvesting in `train.py`/`launch.py`
- Known bug-prone areas: loss mask, sliding window, tokenizer, reasoning mode data

## Review Findings (from subagent review of 13 issues)

### Critical fixes applied:
- **Phase 2 test #6:** BPE tokenizers have no PUA markers → replaced with `test_loss_mask_bpe_all_ones`
- **Phase 2 test #8:** No turn:assistant → mask is ALL ONES (all graded), not all zeros
- **Phase 2 tests #13-14:** Reasoning mode seq_len handling doesn't exist in dataset.py → removed
- **Phase 2 test #18:** No "synthetic" data source → removed (arithmetic is the synthetic one)
- **Phase 2 test #11:** "Sliding window" is actually a buffer carry-over mechanism → renamed

### Added edge cases:
- `test_write_yaml_empty_input` — empty list handling
- `test_select_top_zero_n` — n=0 returns empty list
- `test_slug_boolean_false` — False flags excluded from slug
- `test_slug_deterministic` — same input → same slug
- `test_create_training_batch_shapes` — verify output tensor shapes
- `test_buffer_accumulation` — _buffer carries over between iterations

### Reordered phases:
**New order: Phase 3 → Phase 1 → Phase 2 → Phase 4 → Phase 5**
- Slug dedup first (pure refactor, prerequisite for safe metrics testing)
- Then new code tests (select_fastest)
- Then core tests (dataset)
- Then metrics helper refactor
- Phase 5 deferred (too vague, existing integration tests cover most)

---

## Phase 1: Slug dedup refactor in `launch.py`

**File:** `m2r/bench/runners/launch.py`

The slug-building logic is duplicated between `build_train_args()` (lines 104-151) and `run_experiment()` (lines 343-390). This duplication is a maintenance risk — if one changes and the other doesn't, metrics harvesting will break.

### Changes:

1. **Extract `build_run_slug(experiment)` function** — Shared helper that takes an experiment dict and returns the run slug string
2. **Replace inline slug building in `build_train_args()`** — Call `build_run_slug()` and use result for `--wandb-run-name`
3. **Replace inline slug building in `run_experiment()`** — Call `build_run_slug()` for metrics file lookup
4. **Add tests for `build_run_slug()`**

### Implementation approach:
- Extract the slug-building logic into a pure function: `def build_run_slug(experiment: dict) -> str`
- Keep the existing behavior exactly the same (same sweep_keys, same flag handling)
- Tests cover: full experiment dict, boolean True/False, list values, synthetic data suffix, determinism

### Tests to write (7 tests):
1. **`test_slug_with_all_sweep_keys`** — Full experiment dict produces expected slug
2. **`test_slug_with_boolean_true`** — True flag appears in slug
3. **`test_slug_with_boolean_false`** — False flag is excluded from slug
4. **`test_slug_with_list_value`** — List joins with `-`
5. **`test_slug_with_synthetic_data`** — "synthetic" suffix added
6. **`test_slug_deterministic`** — Same input → same slug
7. **`test_slug_no_reasoning_mode`** — Without reasoning_mode, no "reason" suffix

---

## Phase 2: `test_select_fastest.py` — New code tests

**File:** `m2r/tests/test_select_fastest.py`

Test the new `bench/select_fastest.py` script to ensure it works correctly and won't regress.

### Tests to write (18 tests):

1. **`test_load_metrics_valid`** — Load a JSONL file with valid entries, verify all parsed
2. **`test_load_metrics_empty_file`** — Load empty JSONL, expect empty list
3. **`test_load_metrics_malformed_lines`** — JSONL with mix of valid/invalid lines, verify malformed are skipped with warning
4. **`test_load_metrics_file_not_found`** — Non-existent file, expect sys.exit(1)
5. **`test_select_top_filters_failures`** — Entries with status="failed" are excluded
6. **`test_select_top_sorts_by_throughput`** — Entries sorted descending by throughput_tok_s
7. **`test_select_top_picks_n`** — Top 3 from 10 entries returns exactly 3
8. **`test_select_top_no_throughput`** — Entries without throughput_tok_s are excluded
9. **`test_select_top_all_failed`** — All entries failed, expect empty result
10. **`test_select_top_zero_n`** — n=0 returns empty list
11. **`test_write_yaml_structure`** — Output YAML has wandb_project, data_source, data_file, experiments keys
12. **`test_write_yaml_preserves_params`** — All config params (d_model, n_layers, lr, etc.) are preserved
13. **`test_write_yaml_multiple_experiments`** — Multiple experiments written correctly
14. **`test_write_yaml_empty_input`** — Empty list produces valid YAML with defaults
15. **`test_print_report_format`** — Report has correct formatting (header, counts, top-N list)
16. **`test_cli_top_default`** — Default --top is 10
17. **`test_cli_output_path`** — --output flag sets output path
18. **`test_cli_report_mode`** — --report flag triggers report instead of selection

### Implementation approach:
- Create a temporary JSONL file with known test data
- Call `load_metrics()`, `select_top()`, `write_yaml()` directly
- Verify return values, file contents, output format
- Use `tmp_path` fixture from pytest for temp files

---

## Phase 3: `test_dataset.py` — Core data pipeline tests

**File:** `m2r/tests/test_dataset.py`

Test the `data/dataset.py` module which handles the dataset pipeline, loss mask, sliding window, and reasoning mode data generation. This is the highest-bug-density area based on recent history.

**NOTE:** `test_loss_mask_regression.py` already covers PUA encoding and basic mask behavior. Phase 2 focuses on gaps not covered by existing tests.

### Tests to write (14 tests):

1. **`test_loss_mask_all_zeros_before_turn_assistant`** — All positions before `turn:assistant` are masked (0)
2. **`test_loss_mask_first_graded_after_turn_assistant`** — First graded position is right after `turn:assistant` PUA marker
3. **`test_loss_mask_all_ones_after_turn_assistant`** — All positions after `turn:assistant` are graded (1)
4. **`test_loss_mask_unicode_tokenizer`** — PUA marker `[243, 176, 128, 128]` correctly identified as `turn:assistant`
5. **`test_loss_mask_bpe_all_ones`** — BPE tokenizers produce all-ones mask (no PUA markers to find)
6. **`test_loss_mask_empty_sequence`** — Empty input returns all-ones mask (defensive test)
7. **`test_loss_mask_no_turn_assistant`** — Sequence without `turn:assistant` has all ones (all graded)
8. **`test_build_loss_mask_vocab_size_check`** — Mask length matches input length
9. **`test_create_training_batch_shapes`** — Output tensor has shape `[1, seq_length]`
10. **`test_buffer_carries_over_between_yields`** — Tokens exceeding `seq_length` in `_buffer` are preserved and yielded next iteration
11. **`test_dataset_tokenizer_type_selection`** — Correct tokenizer selected per model type
12. **`test_dataset_special_token_handling`** — PUA tokens preserved through pipeline
13. **`test_dataset_data_source_local`** — Local data source loads files correctly
14. **`test_dataset_data_source_arithmetic`** — Arithmetic data source generates data correctly

### Removed tests (from original plan):
- `test_loss_mask_amx_bpe_tokenizer` — BPE has no PUA markers (replaced with #5)
- `test_sliding_window_covers_full_record` — Mischaracterizes buffer mechanism (renamed to #10)
- `test_reasoning_mode_generates_longer_sequences` — Doesn't exist in dataset.py
- `test_reasoning_mode_seq_len_cap` — seq_len_cap is in train.py, not dataset.py
- `test_dataset_data_source_synthetic` — No "synthetic" data source exists (renamed to #14)

### Implementation approach:
- Create minimal synthetic input data for unit testing
- Mock file I/O where needed
- Test loss mask logic with explicit token arrays
- Test buffer carry-over with controlled input sequences
- Use arithmetic data source (no HF download needed)

---

## Phase 4: Metrics helper in `train.py`

**File:** `m2r/train.py`

The metrics JSON block at the end of `train()` is ~60 lines of inline code. Should be extracted to a `write_metrics()` helper function for readability and testability.

### Changes:

1. **Extract `write_metrics()` function** — Takes config, args, final_loss, step, tokens_seen, stored, trainable, best_val_loss, train_start; internally computes derived values
2. **Replace inline metrics block** — Call `write_metrics()` at end of `train()`
3. **Add tests for `write_metrics()`**

### Implementation approach:
- Function signature: `def write_metrics(config, args, final_loss, step, tokens_seen, stored, trainable, best_val_loss, train_start) -> Path`
- Internally computes: `tok_per_sec`, `l3_mb`, `efficiency_ratio`, `run_slug`
- Returns the path written for verification in tests
- Status is hardcoded to "success" (failure never reaches this block)

### Tests to write (6 tests):
1. **`test_metrics_json_content`** — Verify all expected keys present in JSON
2. **`test_metrics_throughput_computation`** — Verify tok_per_sec = tokens_seen / elapsed
3. **`test_metrics_l3_computation`** — Verify L3 formula: stored * bytes_per_param / 1024^2
4. **`test_metrics_efficiency_ratio`** — Verify ratio = tok_per_sec / loss
5. **`test_metrics_wandb_run_name_fallback`** — Verify `args.model` used when `wandb_run_name` is None
6. **`test_metrics_dtype_bytes`** — bf16 uses 2 bytes, float32 uses 4 bytes

---

## Phase 5: Deferred

**Files:** `model/core.py`, `model/linear_attention.py`, `model/lin_attn.py`, `model/rope.py`, `model/mixin.py`, `model/mlp.py`, `model/sliding_window_cache.py`

These are the fundamental building blocks used by all model variants. No dedicated tests exist.

**Decision: Defer to a later plan.** Existing integration tests (`test_model_components.py`, `test_build_model_variants.py`, `test_model_variants.py`) cover most model behavior. Phase 5 has the most scope creep risk and least detail. Can be fleshed out separately when time allows.

---

## Files to create/modify

| Phase | New file | Modified files |
|-------|----------|----------------|
| 1 | `tests/test_build_run_slug.py` | `bench/runners/launch.py` |
| 2 | `tests/test_select_fastest.py` | — |
| 3 | `tests/test_dataset.py` | — |
| 4 | `tests/test_write_metrics.py` | `train.py` |

## Dependencies

- All phases use `pytest` (already configured)
- Phase 2 may need `tmp_path` fixture (built-in pytest)
- Phase 1 needs `yaml` module (already installed)
- No new dependencies required

## Verification

1. `pytest tests/test_build_run_slug.py` — 7 tests pass
2. `pytest tests/test_select_fastest.py` — 18 tests pass
3. `pytest tests/test_dataset.py` — 14 tests pass
4. `pytest tests/test_write_metrics.py` — 6 tests pass
5. `pytest tests/` — all 682+ tests still pass (no regressions)

## Trade-offs

- **Unit vs integration tests:** Phases 1-4 focus on unit tests (fast, isolated). Phase 5 deferred.
- **Test scope for dataset.py:** Reduced from 18 to 14 tests after removing impossible/wrong tests. 7 already covered by `test_loss_mask_regression.py`.
- **Refactor first:** Slug dedup and metrics helper refactored before their tests, so tests verify the extracted functions.
- **Prioritization:** Phase 1 (refactor) is prerequisite for Phase 4. Phases 2-3 are independent. Phase 5 deferred due to scope creep risk.
