---
---
title: Four-Axis Benchmarking
created: 2026-09-29
updated: 2026-11-06
type: concept
tags: [bench, component]
sources: [raw/articles/grid.py]
state: draft
---

# Four-Axis Benchmarking

## Summary

The four-axis approach measures every model along four dimensions:

| Axis | What it measures | How |
|------|-----------------|-----|
| 1: Tokens/sec | Throughput (raw speed) | `forward_ms` measured per suite |
| 2: Loss | Final training loss | After 20m-token sweep (Suite 4) |
| 3: Params | Model size in millions | `sum(p.numel())` on each model |
| 4: L3 MB | Peak memory usage | L3 cache pressure metric |

## Component Benchmarks

Suite 15 (Component, 4-Axis) tests 18 components with pareto scoring across 6 axes (throughput, inference, loss, L3 cache, params, TPS/LPS ratio):

- BottleneckFFN, QKNorm, CastedLinear
- VectorizedLinearAttention, BandedSlidingWindowAttention
- SpectralNormedLinear, ScalarRMSNorm, PoolAttention
- MoRRouter, LoopBlock, AdaptiveSoftmaxHead
- LinearAttentionBlock, RMSNorm
- YaRN RoPE, rope_window, NoPEAttention
- GLU-MLP, MoE-MLP

Suite 16 (All Components) runs a full latency sweep via `bench_layers.py` for 20 components across seq_len [64, 128, 256].

## How to Use

To benchmark a new model:
1. Add it to the `model_names` list in Suite 4 (Model Architecture)
2. Add a case to `_make_model()`
3. Add its components to `_COMPONENTS`
4. Add any superset relationship to `_SUPERSET`
5. It will auto-appear in Suite 16 (Composed Models) and Suite 4 CSV output

## See Also

- [[grid-bench-overview]] — full suite list
- [[model-composition-hierarchy]] — which models use which components
- [[grid-bench-suites]] — suite registry with status
