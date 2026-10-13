---
title: "Test coverage + refactoring — priority order"
author: couchetard
created: "2026-10-12"
status: draft
---

# Test coverage + refactoring — priority order

## Goal

Address test coverage gaps and code quality issues in severity order:
1. New code (`select_fastest.py`) needs tests
2. Core bug-prone code (`data/dataset.py`) needs tests
3. Code quality (slug dedup, metrics helper) needs refactoring

## Current State

- 106 source files (excl. scripts/tests)
- 46 test files, 682 test cases
- 18 modules fully covered, 55 completely untested
- Recent additions: `select_fastest.py`, metrics harvesting in `train.py`/`launch.py`
- Known bug-prone areas: loss mask, sliding window, tokenizer, reasoning mode data

---

## Phase 1: `test_select_fastest.py` — New code tests

**File:** `m2r/tests/test_select_fastest.py`

Test the new `bench/select_fastest.py` script to ensure it works correctly and won't regress.

### Tests to write:

1. **`test_load_metrics_valid`** — Load a JSONL file with valid entries, verify all parsed
2. **`test_load_metrics_empty_file`** — Load empty JSONL, expect empty list
3. **`test_load_metrics_malformed_lines`** — JSONL with mix of valid/invalid lines, verify malformed are skipped with warning
4. **`test_load_metrics_file_not_found`** — Non-existent file, expect sys.exit(1)
5. **`test_select_top_filters_failures`** — Entries with status="failed" are excluded
6. **`test_select_top_sorts_by_throughput`** — Entries sorted descending by throughput_tok_s
7. **`test_select_top_picks_n`** — Top 3 from 10 entries returns exactly 3
8. **`test_select_top_no_throughput`** — Entries without throughput_tok_s are excluded
9. **`test_select_top_all_failed`** — All entries failed, expect empty result
10. **`test_write_yaml_structure`** — Output YAML has wandb_project, data_source, data_file, experiments keys
11. **`test_write_yaml_preserves_params`** — All config params (d_model, n_layers, lr, etc.) are preserved
12. **`test_write_yaml_multiple_experiments`** — Multiple experiments written correctly
13. **`test_print_report_format`** — Report has correct formatting (header, counts, top-N list)
14. **`test_cli_top_default`** — Default --top is 10
15. **`test_cli_output_path`** --output flag sets output path
16. **`test_cli_report_mode`** — --report flag triggers report instead of selection

### Implementation approach:
- Create a temporary JSONL file with known test data
- Call `load_metrics()`, `select_top()`, `write_yaml()` directly
- Verify return values, file contents, output format
- Use `tmp_path` fixture from pytest for temp files

---

## Phase 2: `test_dataset.py` — Core data pipeline tests

**File:** `m2r/tests/test_dataset.py`

Test the `data/dataset.py` module which handles the dataset pipeline, loss mask, sliding window, and reasoning mode data generation. This is the highest-bug-density area based on recent history.

### Tests to write:

1. **`test_loss_mask_all_zeros_before_turn_assistant`** — All positions before `turn:assistant` are masked (0)
2. **`test_loss_mask_first_graded_after_turn_assistant`** — First graded position is right after `turn:assistant` PUA marker
3. **`test_loss_mask_all_ones_after_turn_assistant`** — All positions after `turn:assistant` are graded (1)
4. **`test_loss_mask_no_reasoning_mode`** — Without reasoning mode, mask covers all tokens after first `turn:assistant`
5. **`test_loss_mask_unicode_tokenizer`** — PUA marker `[243, 176, 128, 128]` correctly identified as `turn:assistant`
6. **`test_loss_mask_amx_bpe_tokenizer`** — PUA marker correctly identified in BPE tokenizer
7. **`test_loss_mask_empty_sequence`** — Empty input returns empty mask
8. **`test_loss_mask_no_turn_assistant`** — Sequence without `turn:assistant` has all zeros
9. **`test_build_loss_mask_vocab_size_check`** — Mask length matches input length
10. **`test_sliding_window_yields_fixed_length`** — Dataloader yields sequences of fixed length (config.data.sequence_length)
11. **`test_sliding_window_covers_full_record`** — Sliding window ensures all tokens from a record are eventually yielded
12. **`test_sliding_window_leftover_carries_over`** — Tokens exceeding window size carry to next yield
13. **`test_reasoning_mode_generates_longer_sequences`** — Reasoning mode can produce sequences > seq_length
14. **`test_reasoning_mode_seq_len_cap`** — seq_len_cap truncates reasoning sequences to valid length
15. **`test_dataset_tokenizer_type_selection`** — Correct tokenizer selected per model type
16. **`test_dataset_special_token_handling`** — PUA tokens preserved through pipeline
17. **`test_dataset_data_source_local`** — Local data source loads files correctly
18. **`test_dataset_data_source_synthetic`** — Synthetic data source generates data correctly

### Implementation approach:
- Create minimal synthetic input data for unit testing
- Mock file I/O where needed
- Test loss mask logic with explicit token arrays
- Test sliding window behavior with controlled input sequences

---

## Phase 3: Slug dedup refactor in `launch.py`

**File:** `m2r/bench/runners/launch.py`

The slug-building logic is duplicated between `build_train_args()` (lines 104-151) and `run_experiment()` (lines 343-390). This duplication is a maintenance risk — if one changes and the other doesn't, metrics harvesting will break.

### Changes:

1. **Extract `build_run_slug(experiment)` function** — Shared helper that takes an experiment dict and returns the run slug string
2. **Replace inline slug building in `build_train_args()`** — Call `build_run_slug()` and use result for `--wandb-run-name`
3. **Replace inline slug building in `run_experiment()`** — Call `build_run_slug()` for metrics file lookup
4. **Add `test_build_run_slug()`** — Test the shared function with various experiment configs

### Implementation approach:
- Extract the slug-building logic into a pure function: `def build_run_slug(experiment: dict) -> str`
- Keep the existing behavior exactly the same (same sweep_keys, same flag handling)
- Add a unit test with a sample experiment dict and verify slug matches expected format

---

## Phase 4: Metrics helper in `train.py`

**File:** `m2r/train.py`

The metrics JSON block at the end of `train()` is ~60 lines of inline code. Should be extracted to a `write_metrics()` helper function for readability and testability.

### Changes:

1. **Extract `write_metrics()` function** — Takes config, args, loss, step, tokens_seen, etc. and writes JSON
2. **Replace inline metrics block** — Call `write_metrics()` at end of `train()`
3. **Add `test_write_metrics()`** — Test the helper function

### Implementation approach:
- Create `def write_metrics(metrics_dir, run_slug, status, throughput_tok_s, loss, params, trainable, l3_mb, efficiency_ratio, duration_s, tokens_seen, steps, best_val_loss, config, args) -> Path`
- Returns the path written for verification in tests
- Test by calling with mock data and verifying JSON content

---

## Phase 5: `test_model_core.py` — Core model building blocks

**Files:** `model/core.py`, `model/linear_attention.py`, `model/lin_attn.py`, `model/rope.py`, `model/mixin.py`, `model/mlp.py`, `model/sliding_window_cache.py`

These are the fundamental building blocks used by all model variants. No dedicated tests exist.

### Tests to write (abbreviated — full list TBD):

1. **`test_linear_attention_forward`** — Linear attention forward pass produces correct output shape
2. **`test_linear_attention_chunk_size`** — Chunk size computation works for various sequence lengths
3. **`test_rope_embeddings`** — RoPE produces correct sinusoidal patterns
4. **`test_sliding_window_cache`** — Cache correctly manages sliding window state
5. **`test_mlp_forward`** — MLP forward pass shape and value correctness
6. **`test_mixin_injection`** — Mixins correctly modify model behavior

### Implementation approach:
- Use small model configs for fast tests
- Test forward pass shapes and basic correctness
- Mock or stub heavy dependencies (e.g., full tokenizer)

---

## Files to create/modify

| Phase | New file | Modified files |
|-------|----------|----------------|
| 1 | `tests/test_select_fastest.py` | — |
| 2 | `tests/test_dataset.py` | — |
| 3 | `tests/test_build_run_slug.py` | `bench/runners/launch.py` |
| 4 | `tests/test_write_metrics.py` | `train.py` |
| 5 | `tests/test_model_core.py` | — |

## Dependencies

- All phases use `pytest` (already configured)
- Phase 2 may need `tmp_path` fixture (built-in pytest)
- Phase 1 needs `yaml` module (already installed)
- No new dependencies required

## Verification

1. `pytest tests/test_select_fastest.py` — 16 tests pass
2. `pytest tests/test_dataset.py` — 18 tests pass
3. `pytest tests/test_build_run_slug.py` — tests pass, slug matches
4. `pytest tests/test_write_metrics.py` — JSON content verified
5. `pytest tests/test_model_core.py` — model blocks pass
6. `pytest tests/` — all 682+ tests still pass (no regressions)

## Trade-offs

- **Unit vs integration tests:** Phase 1-4 focus on unit tests (fast, isolated). Phase 5 could be integration tests (slower, tests real model forward passes).
- **Test scope for dataset.py:** Could cover all 18 tests at once, or start with the 8 most critical (loss mask + sliding window). Loss mask bugs have cost us multiple re-runs.
- **Refactor vs new tests:** Slug dedup (Phase 3) is a pure refactor — no behavior change. Metrics helper (Phase 4) is also a refactor. These are safe to do early since they don't add risk.
- **Prioritization:** Phase 1 (new code) and Phase 2 (bug-prone core) are the highest value. Phase 3-4 are quick wins that improve maintainability. Phase 5 is valuable but lower priority since existing integration tests cover most model behavior.
