---
---
title: 4-Axis Bench/Compose Maxxing
created: 2026-09-29
updated: 2026-09-29
type: concept
tags: [benchmark, four-axis, grid, composition, l3-cache, architecture-search, throughput, loss-optimization]
confidence: high
sources: [raw/articles/4-axis-bench-compose-maxxing.md]
state: draft
---

# 4-Axis Bench/Compose Maxxing

Two-tier benchmark workflow for architecture search: single-core pinned component bench (Suite 16) followed by multi-core composed model bench (Suite 17). Select best architecture by 4-axis metrics.

## 4 Axes

1. **Throughput (tok/s)** — forward pass speed on single core. Measured in Suite 16 axis 1.
2. **Loss per step** — how fast loss decreases during training. Measured in Suite 16 axis 2.
3. **L3 cache pressure (MB)** — model memory footprint in fp32 (params × 4 / 1024²). Smaller is better for L3 residency. Measured in Suite 16 axis 3 and Suite 17.
4. **Efficiency ratio (tok/s ÷ loss/step)** — throughput per unit loss reduction. Higher is better. Measured in Suite 16 axis 4.

## Suite 16: Component Benchmarks

Tests individual components on single core pinned:
- BottleneckFFN, QKNorm, CastedLinear, VectorizedLinearAttention, BandedSWA
- SpectralNormedLinear, ScalarRMSNorm, PoolAttention, MoRRouter, LoopBlock
- AdaptiveSoftmaxHead

Each component gets 4-axis measurements: tok/s, loss/step, L3 MB, efficiency ratio.

## Suite 17: Composed Models

Tests full composed models on full cores:
- **BestBlockModel** — residual attention + MoE gating + spectral norm. 2 layers, 2 experts.
- **ChainPoolModel** — chain attention + linear attention pool + sliding window. 2 layers, 4 latent tokens, window=32.
- **SpecRouterModel** — spectral routing + residual attention + MoE. 2 layers, 2 experts.
- **UltraModel** — best-of-all: SWA+Linear hybrid, MoE with bottleneck FFN, spectral norm QKV. 2 layers, 2 experts.

Suite 17 reports: param count, forward time, loss, L3 MB estimate.

## Suite 4: Model Architecture Comparison

Tests all model types (v0, v1, sandwich, composition, rlt, coconut, lotus, codi, simcot, fprm, best_block, chain_pool, spec_router, ultra) on single core. Measures avg loss per model type.

## Execution Strategy

1. **Phase 1: Component bench (single core pinned)** — run Suite 16 to identify best components by 4-axis metrics.
2. **Phase 2: Model bench (full cores)** — run Suite 4 and Suite 17 to test composed models.
3. **Phase 3: Select best** — pick architecture with best L3 fit + efficiency ratio.
4. **Phase 4: Train** — train selected architecture on full cores with best data mix.

## L3 Cache Target

Target: all model weights + optimizer state + activations fit inside CPU L3 cache. Intel Emerald Rapids has ~192 MB L3. At fp32, 1M params = 4 MB. So max ~48M params for L3 residency (fp32). At bf16, double that to ~96M params.

## Grid Integration

All suites run via `python -m tinylab.bench.grid` with `--dry-run` for quick validation. Full suites run without `--dry-run` for final results.

## References

- [[architecture-search-methodology|Architecture Search Methodology]]
- [[grid-bench-suites|Grid Bench Suites Registry]]
- [[l3-cache-optimization|L3-Cache Optimization for CPU Training]]
- [[bottleneck-ffn|Bottleneck FFN]]
- [[v1-improvements|V1 Improvements]]
