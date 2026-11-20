---
title: AMX Throughput Analysis
created: 2026-11-19
updated: 2026-11-19
type: analysis
tags: [throughput, amx, composition, benchmark]
sources: [scripts/bench_amx_features.py, experiments/composition-d256-l3-r3-w128-ramp.yaml]
state: draft
---

# AMX Throughput Analysis

## Summary

Measured training throughput (tok/s) for the CompositionModel with various AMX feature combinations. The target is 20k+ tok/s at the ramp config (d_model=256, n_layers=3, n_rounds=3, window=128, batch_size=4, sequence_length=8192).

## Key Finding: torch.compile warmup

Throughput ramps up over the first ~10 steps due to `torch.compile` dynamic recompilation. Steady-state throughput is measured from steps 20-69 after warmup.

## Benchmark Results (B=1, T=8192, no compile, steady-state)

Fixed the pre-existing double-backward bug in `AdaptiveSoftmaxHead` (centroids buffer had grad_fn, emb was a buffer sharing storage with model param). All paths now survive consecutive backward/step cycles.

| Config | tok/s | vs Baseline | 20k target? |
|--------|-------|-------------|-------------|
| Baseline (tied CE) | **24,466** | 1.00x | ✓ Yes |
| + adaptive_softmax | 14,083 | 0.58x | ✗ No |
| + adaptive + sampled(128) | 8,222 | 0.34x | ✗ No |
| + adaptive + sampled(32) | 11,742 | 0.48x | ✗ No |

### Previous Results (B=4, T=8192, compiled, steady-state)

| Config | Steady-state tok/s | vs Baseline | 20k target? |
|--------|-------------------|-------------|-------------|
| Baseline (no AMX) | **21,219** | 1.00x | ✓ Yes |
| + adaptive_softmax | 14,356 | 0.68x | ✗ No |
| Full AMX (KL only) | 15,050 | 0.71x | ✗ No |
| Full AMX (KL+MSE) | 8,500 | 0.40x | ✗ No |

### No-Compile Results (B=1, T=8192, for reference)

| Config | tok/s |
|--------|-------|
| Baseline (no AMX) | 25,164 |
| + imitation (KL only) | 6,529 |
| + imitation (KL+MSE) | 6,116 |

### Interpretation

- **Baseline** (no AMX features) meets the 20k target at 21,219 tok/s.
- **adaptive_softmax** alone drops throughput by 32% (factorized head has overhead).
- **Full AMX without MSE** (KL divergence only) drops by 29%. The KL divergence is the core DySI imitation loss from Lin et al. (arXiv:2301.13753).
- **Full AMX with MSE** (hidden-state MSE) drops by 60% — the double forward pass (teacher-forced + free-running) is the main bottleneck.
- **Imitation loss is fundamentally expensive**: 4x slowdown at B=1, T=8192. The original AMX paper did NOT use imitation loss — it used sampled softmax + SFT to fix generation.
- **To meet 20k target**: Disable imitation loss (`imitation_lambda: 0.0`). The KL divergence component provides exposure bias correction but is too expensive for high-throughput training.

## B=1 Results (for reference)

| Config | B=1, T=8192 tok/s |
|--------|-------------------|
| Baseline | 21,456 |
| Full AMX (with MSE) | 8,500 |

## Sequence Length Scaling (Full AMX with MSE, B=1)

| T | tok/s |
|---|-------|
| 8192 | 7,398 |
| 16384 | 5,269 |
| 32768 | 5,992 |

Throughput decreases with sequence length due to O(T²) attention cost. At T=65536 (SFT stage), throughput would be even lower.

## Root Causes

1. **adaptive_softmax**: The factorized head adds computation for hierarchical softmax over 8 vocab clusters. This replaces a single matrix multiplication with a tree traversal.

2. **imitation_loss with MSE**: Requires two full forward passes per step (teacher-forced + free-running with generated token). This is a known trade-off for exposure bias correction.

3. **torch.compile warmup**: The first ~10 steps are slower due to dynamic graph recompilation. Use steady-state measurement (steps 20+).

4. **Pre-existing double-backward bug (FIXED)**: `AdaptiveSoftmaxHead.forward()` failed on the second backward pass. Root cause: `centroids` buffer was computed from `emb` without `.detach()`, creating a phantom graph link. Also `emb` was registered as a buffer sharing storage with the model's `nn.Parameter`, causing stale graph references when `optimizer.step()` modified the parameter in-place. Fixed by: (a) storing `emb` as `nn.Parameter(clone)`, (b) `.detach()`-ing centroids, (c) `.clone()`-ing embedding lookups in forward.

## Recommendations

- **Pretrain stages use baseline (tied CE)** — hits 20k+ tok/s target. Configured in all ramp/smoketest configs.
- **SFT stages use sampled softmax** — original AMX paper recipe to fix repetition. Throughput ~8-12k tok/s (adaptive softmax overhead). Acceptable for SFT because quality matters more than speed at this stage.
- **Imitation loss is too expensive** — 4x slowdown. Kept as optional per-stage flag for sweeps but NOT used in the default AMX recipe.
- **All AMX features are per-stage optional flags** — enables grid sweeps over: `adaptive_softmax`, `adaptive_softmax_sample_softmax`, `n_negatives`, `route_stat`, `imitation_lambda`, `imitation_use_hidden_mse`.
- **`compiled_loss` dispatches to `forward_sampled`** when `sample_softmax=True` — ensures torch.compile benefits from sampled softmax during SFT.
- **Double-backward bug fixed** — `AdaptiveSoftmaxHead` now survives consecutive backward/step cycles. Fix: `emb` as `nn.Parameter(clone)`, `centroids` detached, embedding lookups cloned.

## Config Structure

All 5 experiment configs use the AMX recipe pattern:

| Config | Pretrain | SFT | Stages |
|--------|----------|-----|--------|
| `ramp.yaml` | Baseline tied CE | Sampled softmax (128 neg) | 27 |
| `ramp-smoketest.yaml` | Baseline tied CE | Sampled softmax + 4 sweep variants | 31 |
| `smoketest-grid.yaml` | 4 seq_lens × 5 AMX combos | — | 20 |
| `smoketest-quick.yaml` | Baseline tied CE | — | 1 |
| `composition-d256-l3-r3-w128.yaml` | Baseline tied CE | — | 12 |

Global AMX features are OFF. All AMX overrides are per-stage in the pipeline section.

## Research Verification (Nov 2026)

### DeepLoop Scaling
**Source:** arXiv:2607.13491 (July 2026) — Zhang et al.

Our `alpha = sqrt(2N)`, `beta = 1/sqrt(8N)` matches the DeepLoop paper's aligned-visit threshold (exponent p=1/2). The paper proves this is necessary when the same physical block is reused R times — DeepNorm's p=1/4 leaves unbounded residual growth in the aligned regime.

### MoRRouter (Mixture-of-Recursions)
**Source:** arXiv:2507.10524 (July 2025) — Bae et al. (KAIST/Google/Mila)

Our implementation captures the core idea (token-level adaptive recursion via lightweight router) but simplifies: no expert-choice routing, no KV cache sharing, hard top-k instead of continuous relaxation. These are valid for our CPU-only training regime.

### Boundary Operator
**Source:** arXiv:2609.19107 (Sept 2026)

Our `alpha_reinject * e_prelude + rms_norm(h_core)` matches the paper's BO(h,e) = RMSNorm(h) + alpha*e exactly. Zero new parameters. The paper reports 1.25x compute multiplier at 1e20 FLOPs for the boundary operator alone.

### Sampled Softmax Proposal Distribution
**Source:** Diamos blog (Sept 2026) — "Outrageously Small Neural Networks"

The AMX paper uses `q ∝ count^0.75` for negative sampling. Our implementation defaults to uniform when no proposal is provided. This is a gap: the proposal should be computed from training data token frequencies. Diamos found 147 zero-count vocab rows dominated the decoder because they were never drawn as negatives.

## See Also

- [[model-composition-hierarchy]] — CompositionModel architecture
- [[amx-reasoning-v1-instruct]] — AMX reasoning features
- [[amx-bpe-snapshot-bug]] — AMX BPE snapshot bug fix
- [[composition-execution-paths]] — Full execution path trace
