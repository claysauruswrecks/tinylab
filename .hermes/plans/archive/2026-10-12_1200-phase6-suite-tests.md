---
title: "Phase 6 — Suite runner & suite module tests"
author: couchetard
created: "2026-10-12"
status: draft
---

# Phase 6: Suite runner & suite module tests

## Goal

Add unit tests for the benchmark suite infrastructure and suite modules. This covers:

1. **test_suite_discovery.py** — test suite discovery functions
2. **test_four_axis_component.py** — test Suite 16 `run()` (415 lines, zero tests)
3. **test_bench_layers.py** — test individual benchmark functions

## Phase 6.1: test_suite_discovery.py

**File:** `m2r/tests/test_suite_discovery.py`
**Tests: 8**

1. `test_discover_suites_returns_all` — all SUITES modules load without error
2. `test_discover_runner_suites_subset` — runner_suites() returns correct subset
3. `test_discover_cli_suites_subset` — cli_suites() returns correct subset
4. `test_runner_and_cli_disjoint` — no module appears in both
5. `test_suite_protocol_name` — every discovered suite has `name` attr
6. `test_suite_protocol_description` — every discovered suite has `description` attr
7. `test_suite_protocol_run` — every discovered suite has callable `run()`
8. `test_load_nonexistent_raises` — loading invalid module name raises ImportError

## Phase 6.2: test_four_axis_component.py

**File:** `m2r/tests/test_four_axis_component.py`
**Tests: 25**

Suite 16 (`four_axis_component.py`) benchmarks 11 components across 4 axes.
Each component runs 50 iterations with random input.

1. `test_run_returns_dict` — `run()` returns a dict
2. `test_run_returns_status_pass` — `status == "pass"` on success
3. `test_run_has_all_11_components` — all 11 component keys present
4. `test_run_has_axis_tok_s` — `axis_tok_s` dict present
5. `test_run_has_axis_loss_step` — `axis_loss_step` dict present
6. `test_run_has_axis_l3_cache_mb` — `axis_l3_cache_mb` dict present
7. `test_run_has_axis_tps_lps` — `axis_tps_lps` dict present
8. `test_tok_s_values_positive` — throughput values > 0 for successful components
9. `test_loss_values_positive` — loss values > 0 for successful components
10. `test_l3_values_positive` — L3 cache values > 0 for successful components
11. `test_tps_lps_values_positive` — TPS/LPS ratio > 0 for successful components
12. `test_bottleneck_ffn_forward_ms_present` — specific component timing
13. `test_qk_norm_forward_ms_present` — specific component timing
14. `test_casted_linear_forward_ms_present` — specific component timing
15. `test_vectorized_linear_attn_forward_ms_present` — specific component timing
16. `test_banded_swa_forward_ms_present` — specific component timing
17. `test_scalar_rmsnorm_forward_ms_present` — specific component timing
18. `test_pool_attention_forward_ms_present` — specific component timing
19. `test_mor_router_forward_ms_present` — specific component timing
20. `test_loop_block_forward_ms_present` — specific component timing
21. `test_adaptive_softmax_head_forward_ms_present` — specific component timing
22. `test_run_with_custom_config` — passing config dict doesn't break
23. `test_run_with_none_config` — `run(None)` works same as `run()`
24. `test_run_deterministic_seed` — same random seed → same forward_ms values
25. `test_axis_keys_match_components` — all 11 components appear in each axis dict

## Phase 6.3: test_bench_layers.py

**File:** `m2r/tests/test_bench_layers.py`
**Tests: 15**

`bench_layers.py` has 6 benchmark functions that measure forward/backward latency.

1. `test_benchmark_swa_output_shape` — returns dict with expected keys
2. `test_benchmark_swa_seq_len_aligned` — seq_len rounded up to window multiple
3. `test_benchmark_lin_attn_output_shape` — returns dict with expected keys
4. `test_benchmark_lin_attn_seq_len_aligned` — seq_len rounded up to 64 multiple
5. `test_benchmark_mlp_output_shape` — returns dict with expected keys
6. `test_benchmark_rmsnorm_output_shape` — returns dict with expected keys
7. `test_benchmark_full_model_output_shape` — returns dict with expected keys
8. `test_benchmark_full_model_backward_mean` — backward timing present
9. `test_benchmark_param_count_output` — returns dict with param counts
10. `test_benchmark_param_count_bf16_size` — bf16_size = params * 2
11. `test_benchmark_param_count_fp32_size` — fp32_size = params * 4
12. `test_run_benchmarks_creates_csv` — output CSV file created
13. `test_run_benchmarks_csv_has_header` — CSV header matches expected columns
14. `test_run_benchmarks_csv_has_rows` — CSV has one row per benchmark
15. `test_run_benchmarks_default_seq_lens` — defaults to [64, 128, 256, 512]

## Total

**50 new tests** across 3 files.

## Dependencies

- None — pure unit tests, no live training needed
- Suite 16 `run()` takes ~5-10s on CPU (50 iterations per component), so add `--timeout 30` to pytest
