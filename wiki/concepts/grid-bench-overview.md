---
---
title: Grid Benchmark Overview
created: 2026-09-29
updated: 2026-11-06
type: concept
tags: [bench, grid]
sources: [raw/articles/grid.py]
state: draft
---

# Grid Benchmark Overview

## Summary

The M2R grid benchmark (`tinylab/bench/runners/grid.py`) is a unified runner with 19 runner suites and 7 CLI suites that test model architectures, components, training methods, and optimization features. Each suite runs in sequence with a configurable wall-time cap (default 10s).

## Runner Suites

| Suite | Name | What it tests |
|-------|------|---------------|
| 1 | Grid Bench | v0 vs v1 across seq_len × batch_size |
| 2 | _(removed)_ | Certification — was tokenizer comparison, no module |
| 3 | Model Architecture | All 16 models, component metadata |
| 4 | Training Methods | TPT, STaR, Quiet-STaR, GRPO, CriticFree (currently blocked) |
| 5 | Optimization Features | Gradient checkpointing, rope loop, bf16, depth sampling |
| 6 | Loss Functions | Cross-entropy vs adaptive softmax |
| 7 | Elicitation | tracer → filter → retrain pipeline |
| 8 | MoE Routing | MoEMLP and MoRRouter load balance |
| 9 | LoopBlock | Depth sweep (1, 2, 4) |
| 10 | V2 + Hybrid | Pure linear attention vs hybrid SWA+linear |
| 11 | Precision Scan | fp32 vs bf16 vs fp16 |
| 12 | Speed Benchmark | V1Model forward/backward by layer count |
| 13 | _(removed)_ | Component Benchmarks — was redundant with 15 and 16 |
| 14 | Data Pipeline | ByteTokenizer, ClosedVocabBuilder, window cache |
| 15 | Component (4-Axis) | 18 components, pareto scoring (throughput, loss, L3, TPS/LPS) |
| 16 | Composed Models | BestBlock, ChainPool, SpecRouter, Ultra |
| 17 | MoE Routing Quality | Balance, entropy, latency |
| 18 | Seq Len Scaling | Throughput vs input length (256-4096) |
| 19 | Context Window Extension | YaRN RoPE, NoPEAttention, rope_window |
| 20 | LoopBlock Scaling | Depth, throughput, memory |
| 21 | Speed Scaling | Speed across model sizes |
| 22 | All Components | Full latency sweep via bench_layers.py (20 components) |

## CLI Suites (standalone)

- **CLI layers:** v0 component latency
- **CLI speed:** v0 vs v1 training-step timing
- **CLI v1:** v1 component latency and v0 float match
- **CLI v1 model:** V1Model vs v0 full forward/backward
- **CLI tokenizers:** checkpoint compare BPE vs unicode
- **CLI model bench:** composed model end-to-end pass
- **CLI variants:** serial CPU compare v0 vs v1 blocks

## Running

```bash
# Dry-run (fast, no W&B)
python -m tinylab.bench.runners.grid --dry-run --wall-time 60

# Full run with wandb
python -m tinylab.bench.runners.grid --wandb-project m2r-bench --wall-time 60

# Custom wall-time cap (per suite)
python -m tinylab.bench.runners.grid --dry-run --wall-time 30.0
```

## See Also

- [[model-composition-hierarchy]] — how models relate via shared components
- [[factory-pattern]] — _min_cfg() unified factory
- [[training-methods]] — STaR, TPT, Quiet-STaR, GRPO, CriticFree
- [[grid-bench-suites]] — full suite registry with status
- [[m2r-benchmark-production-reasoning]] — production reasoning tiers (131k global mixing, multi-length, baseline)
