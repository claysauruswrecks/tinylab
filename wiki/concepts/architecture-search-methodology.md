---
title: Architecture Search Methodology
created: 2026-09-28
updated: 2026-09-28
type: concept
tags: [benchmark, optimization, architecture, roofline, cpu-native-training, throughput, latency]
sources: []
confidence: medium
state: draft
sources: [raw/research/arch-search.md]---
---
# Architecture Search Methodology

> Two-tier bench→compose workflow: single-core pinned component bench → multi-core model bench → select best combinations by 4-axis metrics.

## Overview

Architecture search follows a disciplined bench→compose cycle. Rather than guessing which components work best, we measure each in isolation, then compose the fastest and most capable combinations.

## Two Tiers

### Tier 1: Single-Core Pinned Component Benchmarks

Each component is bench'd in isolation on a pinned single core. This gives clean throughput and latency numbers without interference from OS scheduling or other cores.

**Purpose:** Identify which components are fast enough to include in a model.

**Process:**
1. Pin to one CPU core (`taskset -c N` or `pthread_setaffinity_np`)
2. Run forward-only pass to measure **tok/s** (tokens per second throughput)
3. Run backward pass to measure **loss/step** (gradient quality per step)
4. Record **L3 cache size** used (model weights + activations in L3)
5. Record **tps/lps** (training steps per second / language model perplexity)

**Components bench'd in isolation:**
- BottleneckFFN — replace dense GLU-MLP
- QKNorm — query/key normalization
- CastedLinear — bf16 forward, fp32 optimizer master
- LinearAttentionBlock — O(T) attention
- BandedSWA — sliding window attention
- MoERouter — expert routing
- LoopBlock — recurrent depth

### Tier 2: Multi-Core Model Benchmarks

Compose selected components into full models. Bench on all cores to measure real training throughput.

**Purpose:** Verify that fast components compose without unexpected slowdown.

**Process:**
1. Select top-performing components from Tier 1
2. Assemble model (e.g., `V1Model` with `[lin, swa, swa, lin, swa, lin]`)
3. Bench forward+backward on all cores
4. Measure **tok/s** across full training run
5. Measure **loss/step** across full training run
6. Compare against Tier 1 predictions (expect ~core_count speedup, minus communication overhead)

## Decision Criteria (4-Axis Metrics)

Each component/model is scored on four axes:

| Axis | Metric | Target | What it measures |
|------|--------|--------|------------------|
| 1. Throughput | tok/s | ≥6,000 (single core), ≥50,000 (multi-core) | Raw speed of training |
| 2. Loss quality | loss/step | Lower is better | Gradient signal strength |
| 3. Memory footprint | L3 cache size (MB) | Fit active params in L3 | Cache-resident inference potential |
| 4. Efficiency | tps/lps | Higher is better | Steps per perplexity unit |

**Selection rule:** A component passes if it ranks in top half on at least 3 of 4 axes. It fails if it is bottom half on 3 or more axes.

## Bench Suite Registry

Bench suites execute the Tier 1 + Tier 2 workflow systematically:

- **Suite 1:** Grid Benchmark — V0 vs V1 baseline comparison
- **Suite 2:** Certification Benchmark — tokenizer comparison (BPE vs Unicode)
- **Suite 3:** Transformer Baseline — skipped (requires `transformers` package)
- **Suite 4:** Model Architecture — 4 model variants (V0, V1, V2, Hybrid)
- **Suite 5:** Training Methods — 6 methods (SFT, TPT, GRPO, KLPO, STaR, Quiet-STaR)
- **Suite 6:** Optimization Features — 6 features (checkpointing, mixed precision, RoPE, d_ff override, seq_len cap, gradient clipping)
- **Suite 7:** Loss Functions — cross-entropy vs adaptive softmax
- **Suite 8:** Elicitation Playbook — tracer → filter → retrain
- **Suite 9:** MoE Benchmark — expert routing, capacity factor
- **Suite 10:** LoopBlock — recurrent depth variants
- **Suite 11:** V2 + Hybrid — pure linear vs hybrid SWA+linear
- **Suite 12:** Precision Scan — fp32, bf16, fp16 comparison
- **Suite 13:** Speed Benchmark — V1Model with banded_swa layers
- **Suite 14:** Component Benchmarks — SWA, Linear forward pass
- **Suite 15:** Data Pipeline — tokenizer, corpus, sampling
- **Suite 16:** 4-Axis Component Benchmarks — BottleneckFFN, QKNorm, CastedLinear, LinearAttentionBlock

See [[grid-bench-suites]] for full suite definitions.

## Known Issues

- **Suite 3:** Skipped (no `transformers` package in sandbox)
- **Suite 9:** Fails (Python.h missing — requires `python3-dev` in container)
- All other suites pass on dry-run (14/17 suites, 2 skipped/deferred)

## References

- [[cpu-native-training]] — AMX training throughput baseline
- [[roofline]] — GF/s matrix multiply sustain target
- [[l2-resident]] — L2 cache inference at 14,572 tok/s
- [[l3-cache-optimization]] — Strategies for fitting training in L3
- [[v1-improvements]] — V1 component list (BandedSWA, BottleneckFFN, QKNorm, etc.)
- [[v2-model]] — Pure linear attention architecture
- [[hybrid-model]] — SWA + LinearAttentionBlock combination
- [[looped-transformer]] — Depth-looping methodology
- [[m2r-architecture]] — M2R architecture variants
