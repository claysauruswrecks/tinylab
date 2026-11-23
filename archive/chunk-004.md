# Chunk 4: bench_imitation.py + bench_sampled_softmax.py

## File 1: scripts/bench_imitation.py

**What it does:** Benchmarks imitation_loss variants for the CompositionModel on CPU. Measures throughput (tok/s) for:
1. Baseline (no AMX) — standard cross-entropy loss
2. + imitation (KL only) — imitation loss with KL divergence (imitation_lambda=0.1)
3. + imitation (KL+MSE) — imitation loss with KL divergence + hidden-state MSE

Uses B=1 or B=custom, T=256 or T=custom. 10-step warmup + 30-step measurement.

**What's already in the codebase:**
- `CompositionModel.imitation_loss()` in `tinylab/model/composition_model.py` line 515-622 — exact same method with KL divergence + optional hidden MSE.
- `CompositionModel.loss()` — standard cross-entropy loss.
- The benchmark methodology (warmup + measurement loop with tok/s calculation) is identical to the pattern used in `bench_amx_features.py`.

**What's already in the wiki:**
- `wiki/concepts/imitation-loss.md` — Full documentation of DySI (Dynamic Scheduled Sampling with Imitation Loss). Documents:
  - Two modes: teacher-forced (TF) and operative (OP)
  - KL divergence between TF and OP distributions
  - Optional hidden-state MSE alignment
  - **Throughput impact**: baseline 25,164 tok/s → KL-only 6,529 tok/s (74% drop)
  - **Conclusion**: "Not suitable for high-throughput training"
- `wiki/concepts/amx-throughput-analysis.md` — Documents the same benchmark results:
  - Baseline (no AMX): 24,466 tok/s at B=1, T=8192
  - + imitation (KL only): 6,529 tok/s (74% drop)
  - + imitation (KL+MSE): 6,116 tok/s (additional 6% drop)
  - Recommendation: disable imitation loss for high-throughput training

**What can be integrated for reproduction:**
- **BENCHMARK METHODOLOGY**: The warmup + measurement with tok/s is a reusable pattern. **Action**: Move to `tinylab/bench/suites/bench_imitation.py` with configurable params (B, T, imitation_lambda, use_hidden_mse).
- **MODEL CONFIGS**: The exact CompositionModel config for imitation loss benchmarks needs a YAML file. **Action needed**: Create `bench/yaml_configs/composition-imitation.yaml`.
- **REPRODUCTION PACKAGE**: The wiki has throughput numbers but not the exact config + params to reproduce them. **Action**: Create a YAML config that captures B=1, T=256, window=128, imitation_lambda=0.1 so others can reproduce the 6,529 tok/s number.

**Verdict:** Partial integration needed. Move the benchmark methodology to `tinylab/bench/`. Create YAML config for reproducible re-runs.

---

## File 2: scripts/bench_sampled_softmax.py

**What it does:** Benchmarks sampled softmax vs adaptive softmax vs baseline for CompositionModel. Measures steady-state throughput (tok/s) for:
1. Baseline (tied CE) — standard cross-entropy with tied embeddings
2. + adaptive_softmax — factorized head (no sampling)
3. + adaptive + sampled(128) — adaptive softmax with 128 negative samples
4. + adaptive + sampled(32) — adaptive softmax with 32 negative samples

Uses d_model=128, n_layers=3, window=128, B=1, T=8192. Target: >20,000 tok/s.

**What's already in the codebase:**
- `CompositionModel` with `adaptive_softmax` and `sample_softmax` flags — exact same config.
- `AdaptiveSoftmaxHead` in `tinylab/model/adaptive_softmax.py` — factorized head with `forward_sampled()` method.
- `CompositionModel.full_loss()` — handles both standard CE and sampled softmax paths.
- `tinylab/bench/runners/experiment_def.py` — `sample_softmax` field in experiment definition.
- `tinylab/bench/runners/launch.py` — launches experiments with sample_softmax.
- `tinylab/train/config.py` — `adaptive_softmax_sample_softmax` flag wiring.

**What's already in the wiki:**
- `wiki/concepts/sampled-softmax.md` — Full documentation of:
  - Sampled softmax mechanism (positive + 128 negatives from unigram proposal)
  - Ghost token problem (untrained tokens at logit ~0 win argmax)
  - Ban list fix (800 IDs, lifts EM 15.3→18.2, F1 19.6→23.2)
  - Adaptive softmax vs sampled softmax comparison table
  - Proposal distribution fix (compute_neg_prob with count^0.75)
  - **Key finding**: adaptive softmax trains ALL vocab rows, no ghost tokens, no ban list needed
- `wiki/concepts/adaptive-softmax.md` — Full documentation of:
  - Factorized output head (O(k·d + log₂C·d) vs O(V·d))
  - Equal-size clusters (vs original frequency-ordered)
  - Ghost token mitigation (all tokens receive gradients)
  - AMX-friendly (2-3 GEMM dispatches vs 1 massive one)
  - Open problem: hybrid (adaptive + sampled) is untested
- `wiki/concepts/amx-throughput-analysis.md` — Documents benchmark results:
  - Baseline (tied CE): 24,466 tok/s (meets 20k target ✓)
  - + adaptive_softmax: 14,083 tok/s (58% of baseline)
  - + adaptive + sampled(128): 8,222 tok/s (34% of baseline)
  - + adaptive + sampled(32): 11,742 tok/s (48% of baseline)
  - **Conclusion**: adaptive softmax drops throughput by 32%, sampled softmax adds more overhead

**What can be integrated for reproduction:**
- **BENCHMARK METHODOLOGY**: The steady-state throughput measurement with warmup is a reusable pattern. **Action**: Move to `tinylab/bench/suites/bench_sampled_softmax.py` with configurable params (B, T, adaptive_softmax, sample_softmax, n_negatives).
- **MODEL CONFIGS**: The exact ModelConfig params for each of the 4 sampled softmax variants need YAML config files. **Action needed**: Create `bench/yaml_configs/composition-sampled-softmax.yaml` with all 4 configs (baseline, adaptive, adaptive+sampled128, adaptive+sampled32).
- **REPRODUCTION PACKAGE**: The wiki has throughput numbers but not the exact recipe. **Action**: Create a YAML config that captures d_model=128, n_layers=3, window=128, B=1, T=8192, target=20000 so others can reproduce the throughput results.
- **GHOST TOKEN RESEARCH**: The ban list (800 token IDs) and ghost token problem are documented in the wiki but the actual ban list file needs to be preserved in the repo. **Action**: Verify the ban list is in `models_configs/` and document its source in the wiki.

**Verdict:** Partial integration needed. Move the benchmark methodology to `tinylab/bench/`. Create YAML configs for all 4 sampled softmax variants. Verify ban list preservation.

---

## Summary for Chunk 4

| File | New Code to Integrate | Reproduction Actions |
|------|----------------------|---------------------|
| `bench_imitation.py` | Benchmark → `tinylab/bench/suites/bench_imitation.py` | YAML config for 3 imitation loss variants |
| `bench_sampled_softmax.py` | Benchmark → `tinylab/bench/suites/bench_sampled_softmax.py` | YAML config for 4 softmax variants, verify ban list |

**Action:** Move both files to `archive/` with this note as `archive/chunk-004.md`.

**Research Notes:**
- The AMX training recipe uses:
  - **Pretrain stages**: Baseline tied CE (20k+ tok/s target)
  - **SFT stages**: Sampled softmax with 128 negatives (8-12k tok/s, quality matters more than speed at SFT)
  - **Imitation loss**: Disabled in default recipe (4x slowdown, too expensive)
  - **adaptive_softmax_sample_softmax hybrid**: Untested (open problem in wiki)
- The ghost token problem (untrained tokens winning argmax) is the key driver for sampled/adaptive softmax adoption.
- Adaptive softmax trains ALL vocab rows → no ghost tokens → no ban list needed. But it costs 32% throughput.
- Sampled softmax is the original AMX recipe but requires a ban list workaround.
- The ban list (800 token IDs) lifts EM from 15.3% to 18.2% and F1 from 19.6% to 23.2% — described as "the single largest correctness fix in this repo."
