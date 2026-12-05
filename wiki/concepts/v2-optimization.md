---
---
title: V2 Optimization — Linear Attention Architecture
created: 2026-09-23
updated: 2026-09-24
type: concept
tags: [architecture, optimization, baseline, v1, v2, gradient-checkpointing, mixed-precision, linear-attention]
sources: [tinylab/model/core.py, tinylab/config.py]
state: current
---

# V2 Optimization — Linear Attention Architecture

## V1 Benchmark Results (Seq 16384, bf16, local dataset)

### V1 vs V0 Throughput

| Variant | tok/s | Time | Params | Gain vs V1 Baseline |
|---------|-------|------|--------|---------------------|
| **V0 baseline** (d_ff=640) | 1194 | 123s | 7,492,448 | — |
| **V1 baseline** | 263 | 561s | 5,134,976 | — |
| **V1 + torch.compile** | 284 | 519s | 5,134,976 | +7.9% |
| **V1 + d_ff=256** | 283 | 520s | 5,722,976 | +7.6% |
| **V1 + both** | 284 | 519s | 5,722,976 | +8.0% |
| **V0 + d_ff=256** | 1227 | 120s | 5,722,976 | +2.7% |
| **V0 + both** | 1239 | 119s | 5,722,976 | +3.6% |

### Key Findings

- V1 is **4.5x slower** than V0. The architecture trades compute density for expressiveness, but on CPU that is the wrong trade-off.
- torch.compile gives +8% on V1 (same as V0) — CPU Inductor cannot fuse BLAS kernels that MKL already dispatches efficiently.
- d_ff=256 gives no extra gain on V1 (BottleneckFFN already has reduced capacity by design).
- Combined optimizations are fully redundant on V1 — the bottleneck is attention backward, not MLP size.

### Root Cause: Attention Backward at Seq=16K

- BandedSWA backward pass is O(T²) per band × 6 bands × 3 layers = 18 backward passes per step
- Each pass produces quadratic intermediate tensors (attention weights, gradients)
- On CPU, memory bandwidth (not compute) is the constraint — large intermediates stall the pipeline
- V1's backward is ~10x slower than V0 because VectorizedLinAttn has even heavier gradient computation
- gradient checkpointing tested separately: 2.3x SLOWER (doubles forward compute, useless on CPU)
- seq_len=4096 tested separately: 9x SLOWER (data loading/network overhead dominates)

### V1 Verdict: DEAD END

No V1 optimization moves the needle meaningfully. The architecture's fundamental problem — quadratic attention backward on CPU — cannot be patched. V2 must use a different architecture.

## V2 Implementation — Linear Attention Everywhere

**V2Model** implements Option 1 from the investigation: replace all attention with linear attention (O(T) instead of O(T²)).

### Architecture

- All layers: LinearAttentionBlock (no SWA, no MoE)
- O(T) forward and backward — eliminates quadratic attention on CPU
- Learned positional encodings (no RoPE)
- No masking needed for linear attention
- Tied embeddings, optional unigram logit bias
- Sampled softmax (same pool-based loss as V0)

### Why This Works

Linear attention computes S_t = a_t * S_{t-1} + k_t^T * v_t, o_t = q_t * S_t — no Q@K^T matrix, no quadratic intermediates. Both forward and backward are O(T), which is the key difference from SWA.

## V2 Alternative Approaches (Not Yet Implemented)

### Option 2: Mamba-2 / State Space Models (SSMs)

Replace attention with selective SSMs. O(T) forward and backward. Highly optimized kernels available. Trade-off: different inductive bias than transformers.

### Option 3: Griffin (Gated GConv + Linear Attention)

Hybrid: depthwise convolutions for local structure + linear attention for global. GConv is cheap on CPU (local windows only). More complex than pure linear attention.

### Option 4: RoPE-Looped Fixed-Point Transformer

Keep transformer but optimize RoPE computation with looping. Moderate improvement (~10-20%). Does not fix quadratic attention.

### Recommendation

**Option 1 (Linear Attention Everywhere)** — implemented as V2Model. Eliminates the quadratic bottleneck, stays within the existing transformer framework, and is the smallest architectural change.

## V2 Implementation Plan (Completed)

1. V2Model created with LinearAttentionBlock for all layers
2. GradedGranule optimization added for loss computation
3. CompiledLoss support via torch.compile for forward+loss path
4. LogitBias (unigram mode) supported via ModelConfig

## Related Concepts

- [[v2-model|V2Model]] — V2Model architecture details
- [[hybrid-model|HybridModel]] — 3 SWA + 3 LinearAttention alternative
- [[roofline|Roofline Analysis]] — GEMM fusion advice, memory vs compute bound analysis
- [[cpu-native-training|CPU-Native Training]] — Training on CPU, threading setup
- [[l3-cache-optimization|L3-Cache Optimization for CPU Training]] — d_ff reduction rationale, activation tiling
- [[linear-attention|Linear Attention]] — Linear attention math and implementation
- [[block-routed-moe|Block-Routed Mixture of Experts]] — MoE dispatch optimization (future)
- [[sampled-softmax|Sampled Softmax]] — Vocab size implications for performance
- [[vocab-surgery|Vocab Surgery]] — Tokenizer/vocab optimization strategies
- [[liquid-ai|Liquid AI / Liquid Neural Nets]] — Continuous-time SSM architecture
- [[structure-over-scale|Structure Over Scale]] — Design philosophy for CPU-native models
