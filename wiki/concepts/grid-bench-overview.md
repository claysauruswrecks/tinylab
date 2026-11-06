---
title: Grid Benchmark Overview
created: 2026-09-29
updated: 2026-09-29
type: concept
tags: [bench, grid]
sources: [raw/articles/grid.py]
state: draft
---

# Grid Benchmark Overview

## Summary

The M2R grid benchmark (`tinylab/bench/grid.py`) is a unified runner with 18 suites that test model architectures, components, training methods, and optimization features. Each suite runs in sequence with a ≤10 second wall-time cap.

## Suites

| Suite | Name | What it tests |
|-------|------|---------------|
| 1 | Grid Bench | v0 vs v1 across seq_len × batch_size |
| 2 | Certification Bench | Tokenizer-agnostic training |
| 3 | BPE Vulnerability Analysis | Tokenizer BPE attacks |
| 4 | Model Architecture Comparison | All 16 models, component metadata |
| 5 | Training Methods | TPT, STaR, Quiet-STaR, GRPO, CriticFree |
| 6 | Optimization Features | Learning rate, momentum, decay |
| 7 | Loss Functions | Cross-entropy, focal, label-smoothed |
| 8 | Elicitation | Chain-of-thought prompting |
| 9 | MoE Routing | MoEMLP routing patterns |
| 10 | Loop Block | LoopBlock depth utilization |
| 11 | V2 Model | V2Model specific tests |
| 12 | Hybrid Model | HybridModel swa+lin layers |
| 13 | Precision Scan | FP32/FP16/BF16 comparison |
| 14 | Component Benchmarks | SWA, LinearAttention, GLU-MLP, RMSNorm |
| 15 | Data Pipeline | ByteTokenizer, ClosedVocabBuilder, SlidingWindowCache |
| 16 | 4-Axis Component Benchmarks | BottleneckFFN, QKNorm, CastedLinear, VectorizedLinearAttn, BandedSlidingWindowAttn |
| 17 | Compose Bench | All 16 models in composed form |
| 18 | 20m-Token Training Grid | Long training sweep per model variant |

## Running

```bash
# Dry-run (first 4 models only, fast)
python -m tinylab.bench.grid --dry-run

# Full run with wandb
python -m tinylab.bench.grid --wandb-project m2r-bench

# Custom wall-time cap
python -m tinylab.bench.grid --dry-run --wall-time 5.0
```

## See Also

- [[model-composition-hierarchy]] — how models relate via shared components
- [[factory-pattern]] — _min_cfg() unified factory
- [[training-methods]] — STaR, TPT, Quiet-STaR, GRPO, CriticFree
