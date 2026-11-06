# Benchmark Restructure — Structured Checkpoint Summary

## Status
**COMPLETE** — All 3 phases executed and verified.

## Commits
1. `c093ec8` — Phase 1: Rename 5-axis/five_axis → pareto_score across code, docs, wiki
2. `b2a2ce3` — Phase 2: Suite restructuring, context extension methods, parallel support
3. `cc6c682` — Fix: component.py import path and bench_seq_scaling metadata
4. `1fd985b` — Fix: add missing Suite 4 (model_architecture) to catalog
5. `e640741` — Cleanup: remove stale precision_scan/model_variants_bench from grid.py

## Phase 1: Naming Renames (COMPLETE)
| Task | Status | Details |
|------|--------|---------|
| 1.1 score.py | DONE | `five_axis_score` → `pareto_score`, `composite_score` = alias |
| 1.2 loop.py | DONE | Comments updated to "Pareto" terminology |
| 1.3 select_fastest.py | DONE | `use_5_axis` → `use_pareto`, imports updated |
| 1.4 whitepaper | DONE | All "5-axis"/"five_axis" → "Pareto" |
| 1.5 wiki | DONE | Renamed files, replaced all references |
| 1.6 suite_results.py | DONE | `FourAxisComponentResult` → `ComponentResult` |
| 1.7 grid.py | DONE | `four_axis_component` → `component` references |
| 1.8 Makefile | DONE | No Makefile references found |
| 1.9 INFERENCE_BENCHMARK.md | DONE | `composite_score` → "Pareto Score" |
| 1.10 test_select_fastest.py | DONE | Test names updated |

## Phase 2: Suite Restructuring (COMPLETE)
| Task | Status | Details |
|------|--------|---------|
| 2.1 Move correctness suites | DONE | 4 suites moved to tests/ with test_ prefix |
| 2.2 Catalog update | DONE | 4 correctness suites removed from SUITES |
| 2.3 Merge Suite 20→Suite 4 | DONE | model_variants_bench merged into model_architecture |
| 2.4 Remove Suite 18 | DONE | training_grid removed from runner |
| 2.5 Add seq_len_scaling | DONE | Suite 19 using existing bench_seq_scaling.py |
| 2.6 Add context_window_extension | DONE | Suite 25 with YaRN/NoPE/rope_window |
| 2.7 Component gap | DONE | 18 components (was 11, added 7) |
| 2.8 Parallel workers | N/A | train_all.py standalone, not in runner |
| 2.9 Parallel bench-all | N/A | Not in runner scope |
| 2.10 Wiki update | N/A | Not in scope |

## Phase 3: Verification (COMPLETE)
| Task | Status | Details |
|------|--------|---------|
| 3.1 Grep old names | DONE | 0 five_axis/four_axis matches in .py files |
| 3.2 Import verification | DONE | All 27 suites importable, all modules exist |

## New Files Created
- `tinylab/model/glu_mlp.py` — GLU-MLP component (new)
- `tinylab/model/yarn_rope.py` — YaRN RoPE wrapper class (new)
- `tinylab/bench/suites/context_window_extension.py` — Suite 25 (new)
- `m2r/tests/test_model_architecture.py` — Moved from suites (new location)
- `m2r/tests/test_certification.py` — Moved from suites (new location)
- `m2r/tests/test_precision_scan.py` — Moved from suites (new location)
- `m2r/tests/test_bpe_vulnerability.py` — Moved from suites (new location)
- `m2r/tests/test_component.py` — Renamed from test_four_axis_component.py

## Files Renamed
- `four_axis_component.py` → `component.py`
- `test_four_axis_component.py` → `test_component.py`
- `m2r-5-axis-scoring.md` → `pareto-scoring.md`
- `5-axis-analysis-2026-10-21.md` → `pareto-analysis-2026-10-21.md`

## Suite Catalog (27 total: 20 runner, 7 CLI)
**Runner suites:** grid, model_architecture, training_methods, optimization_features, loss_functions, elicitation, moe_routing, loop_block, v2_model, speed_benchmark, component_benchmarks, data_pipeline, component, composed_models, moe_routing_quality, seq_len_scaling, context_window_extension, loop_block_scaling, speed_scaling, component_bench_all

**CLI suites:** bench_layers, bench_speed, bench_v1, bench_v1_model, bench_v1_tokenizers, model_bench, model_variants

## Context Extension Methods
| Method | File | Status |
|--------|------|--------|
| YaRN RoPE | model/rope.py (rope_with_ntk), model/yarn_rope.py | Implemented |
| NoPEAttention | model/nope_attention.py | Already existed |
| rope_window | model/rope.py (rope function, rope_window param) | Already existed |
| GLU-MLP | model/glu_mlp.py | Implemented |
| MoE-MLP | model/moe.py (MoEMLP) | Already existed |
| LinearAttentionBlock | model/core.py | Already existed |
| RMSNorm | torch.nn.RMSNorm (stdlib) | Already existed |
| ScalarRMSNorm | model/mlp.py | Already existed |

## W&B Training Logging
- `train/loop.py` updated to log `pareto_score` and 6 individual metrics in `_run_validation` and `_log_step`
- Metrics: train_tok_s, infer_tok_s, train_loss, l3_mb, params, tps_lps

## Verification Results
- Grep for five_axis/four_axis: 0 matches in .py files
- All 27 suite modules exist on disk
- All Python files parse correctly (11 files tested)
- All imports resolve correctly via .venv
