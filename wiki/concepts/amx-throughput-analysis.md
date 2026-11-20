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

## Benchmark Results (B=4, T=8192, compiled, steady-state)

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

## Recommendations

- **To meet 20k target**: Disable `imitation_use_hidden_mse` or reduce `n_rounds` to 1.
- **If MSE is essential**: Use `batch_size=1` and accept ~8.5k tok/s, or increase hardware.
- **For production**: The KL divergence component of imitation_loss (without MSE) provides most of the exposure bias correction benefit at much lower cost.

## See Also

- [[model-composition-hierarchy]] — CompositionModel architecture
- [[amx-reasoning-v1-instruct]] — AMX reasoning features
- [[amx-bpe-snapshot-bug]] — AMX BPE snapshot bug fix
