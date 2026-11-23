# Chunk 3: bench_amx_features.py + bench_composition_compile.py

## File 1: scripts/bench_amx_features.py

**What it does:** Benchmarks AMX feature overhead for the CompositionModel on CPU. Measures throughput (tok/s) for each combination of:
1. `adaptive_softmax` (factorized head)
2. `route_stat` (prefix vs windowed routing statistics)
3. `imitation_lambda` (DYSI-style imitation loss with KL divergence)
4. `imitation_use_hidden_mse` (hidden-state MSE for exposure bias correction)

Tests two batch/seq configurations:
- B=2, T=256 (compiled, 20 steps)
- B=4, T=8192 (compiled, 20-step warmup + 50-step steady-state)

Also mentions a "SWA masking bug fix: T+1 padding in imitation_loss" in the docstring.

**What's already in the codebase:**
- `CompositionModel.imitation_loss()` in `tinylab/model/composition_model.py` line 515-622 — exact same method with KL divergence + optional hidden MSE.
- `CompositionModel.full_loss()` — standard cross-entropy loss.
- `CompositionModel.enable_compile()` — torch.compile integration.
- `AdaptiveSoftmaxHead` — factorized head implementation (mentioned in wiki as having a double-backward bug that was fixed).
- `tinylab/bench/suites/bench_speed.py` — forward/backward speed comparison for v0 vs v1 (different scope, doesn't cover AMX features).
- `tinylab/bench/suites/bench_layers.py` — component latency benchmarks (22 components including MoRRouter, AdaptiveSoftmax, etc.).

**What's already in the wiki:**
- `wiki/concepts/amx-throughput-analysis.md` — **This is the key wiki page.** It documents ALL the same AMX features being benchmarked: adaptive_softmax, route_stat, imitation_lambda, imitation_use_hidden_mse. It contains the exact benchmark results (tok/s for each config), root cause analysis (adaptive_softmax adds 32% overhead, imitation loss with MSE adds 60% slowdown), and recommendations (pretrain with baseline tied CE, SFT with sampled softmax, disable imitation for high-throughput training).
- `wiki/concepts/composition-throughput-history.md` — Full throughput history including AMX frontier sweep results. Documents the 20k tok/s target and how full AMX achieves 15,987 tok/s (+71.8% over baseline).
- `wiki/concepts/composition-execution-paths.md` — Full execution path trace for CompositionModel.

**What can be integrated for reproduction:**
- **BENCHMARK METHODOLOGY**: The multi-config throughput comparison with warmup + steady-state measurement is a reusable pattern. **Action**: Move this to `tinylab/bench/suites/bench_amx_features.py` with configurable params (B, T, feature flags) so others can reproduce the AMX feature sweep results.
- **MODEL CONFIGS**: The exact ModelConfig params for the 5 AMX feature combinations need YAML config files. **Action needed**: Create `bench/yaml_configs/composition-amx-features.yaml` with all 5 configs.
- **SWA MASKING BUG FIX**: The docstring mentions "T+1 padding in imitation_loss" — this is a specific bug fix. The wiki (`amx-throughput-analysis.md`) documents the double-backward bug fix but not the T+1 padding. **Action needed**: Verify the T+1 padding fix is still in the code and document it in the wiki.
- **REPRODUCTION PACKAGE**: The wiki has results but not the exact reproduction recipe. **Action**: Create a `bench/yaml_configs/composition-amx-reproduction.yaml` that captures all 5 configs + B/T params + compile mode so others can reproduce the exact tok/s numbers.

**Verdict:** Partial integration needed. Move the benchmark methodology to `tinylab/bench/` with configurable params. Create YAML config files for all 5 AMX feature combos. Document the T+1 padding fix in the wiki.

---

## File 2: scripts/bench_composition_compile.py

**What it does:** Benchmarks compiled vs non-compiled loss paths for CompositionModel. Tests 9 configurations:
1. Non-compiled loss (no mask)
2. Non-compiled loss (with loss_mask)
3-8. Compiled loss with 3 torch.compile modes (default, reduce-overhead, max-autotune), each with/without loss_mask
9. Imitation loss (with hidden MSE, with loss_mask)

Uses `train-composition-ramp` config params (d_model=256, n_layers=3, n_rounds=3, adaptive_softmax=True, T=255).

**What's already in the codebase:**
- `CompositionModel.full_loss()` — exact same method.
- `CompositionModel.imitation_loss()` — exact same method.
- `CompositionModel.enable_compile(mode)` — supports all 3 modes (default, reduce-overhead, max-autotune).
- `CompositionModel._compiled_loss_fn` — compiled loss function.
- `tinylab/bench/suites/bench_layers.py` — component latency benchmarks with torch.compiler.reset() between tests.

**What's already in the wiki:**
- `wiki/concepts/composition-throughput-history.md` — Documents bench_composition_compile.py as a historical script (line 119-123). Notes it outputs to `bench/bench_compile_results.csv`.
- `wiki/concepts/amx-throughput-analysis.md` — Documents torch.compile warmup behavior (first ~10 steps are slower), steady-state measurement methodology (steps 20+), and the relationship between compile modes and throughput.

**What can be integrated for reproduction:**
- **BENCHMARK METHODOLOGY**: The 9-configuration test matrix (NC vs compiled × with/without loss_mask × 3 compile modes) is a useful template. **Action**: Move to `tinylab/bench/suites/bench_compile_comparison.py` with configurable params.
- **MODEL CONFIGS**: The `train-composition-ramp` config params need a YAML file. **Action needed**: Add `bench/yaml_configs/composition-compile-comparison.yaml` with d_model=256, n_layers=3, n_rounds=3, adaptive_softmax=True, T=255.
- **bench() HELPER**: The median-of-N runs pattern (3 warmup + N measurements, returns median) is a useful utility. **Action**: Add to `tinylab/bench/utils/timing.py` as a reusable `bench_timing(fn, warmup=3, iters=10)` function.
- **REPRODUCTION PACKAGE**: The wiki has results but not the exact recipe. **Action**: Create a YAML config that captures all 9 test configs so others can reproduce the compiled vs non-compiled comparison.

**Verdict:** Partial integration needed. Move the bench() helper to `tinylab/bench/utils/timing.py`. Create YAML config for the 9-configuration test matrix.

---

## Summary for Chunk 3

| File | New Code to Integrate | Reproduction Actions |
|------|----------------------|---------------------|
| `bench_amx_features.py` | Benchmark → `tinylab/bench/suites/bench_amx_features.py` | YAML configs for 5 AMX feature combos, doc T+1 padding fix |
| `bench_composition_compile.py` | `bench()` → `tinylab/bench/utils/timing.py`; bench → `bench_compile_comparison.py` | YAML config for 9-configuration test matrix |

**Action:** Move both files to `archive/` with this note as `archive/chunk-003.md`.

**Research Notes:**
- The `amx-throughput-analysis.md` wiki page is the canonical source for all AMX benchmark data. It documents:
  - Full AMX stack achieves 15,987 tok/s (+71.8% over baseline)
  - Imitation loss is 4x slower than baseline — too expensive for high-throughput training
  - adaptive_softmax adds 32% overhead
  - torch.compile warmup: first ~10 steps are slower due to dynamic recompilation
  - Recommendation: pretrain with baseline tied CE (20k+ tok/s), SFT with sampled softmax
- The AdaptiveSoftmaxHead double-backward bug was fixed (centroids buffer detach, emb as nn.Parameter clone).
- The composition model has 5 AMX feature flags that are per-stage optional: adaptive_softmax, route_stat, imitation_lambda, imitation_use_hidden_mse, adaptive_softmax_sample_softmax.
