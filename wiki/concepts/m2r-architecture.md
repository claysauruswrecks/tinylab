---
title: M2R Architecture
created: 2026-09-07
updated: 2026-09-24
type: concept
tags: [architecture, transformer, linear-attention, moe, cpu-native, v0, v1, v2]
sources: [tinylab/model/core.py, tinylab/model/v1/core.py, tinylab/model/sandwich_model.py, tinylab/config.py]
state: [CURRENT]
---

# M2R Architecture

A family of tiny causal language models designed for one-core AMX training. Not Hugging Face Transformers-native. The name refers to the model code in the `tinylab/` directory.

## Model Variants

### V0 Model — Dense + MoE (Baseline)

The original architecture used in `amx-reasoning-v1-instruct`:
- 6 layers: mixed `[lin, swa, swa, lin, swa, lin]`
- `d_model=256`, `d_ff=640` (or reduced via `d_ff_override`)
- Sliding-window attention (window=256) + log-decay linear attention (`d_state=32`)
- No MoE in instruct checkpoint: `n_experts=0`, ~3.3M active params
- MoE variant: 128 experts, block-routed, `route_block=1024`, ~3.65M active params
- ReLU² activation, tied embeddings, GQA (2:1 kv:q heads)
- `doc_isolation` — critical for packed multi-doc sequences

### V1 Model — Six Improvements on V0

Six architectural improvements for AMX-optimized training:
1. **BandedSWA** — single SDPA call with banded causal mask, O(L·W) memory
2. **VectorizedLIN** — full-sequence vectorized linear attention, no Python loop
3. **BottleneckFFN** — ~4.2x parameter reduction (d_latent = d_model/2)
4. **QKNorm** — query/key normalization before SDPA
5. **CastedLinear** — bf16 weights for forward, fp32 master for optimizer
6. **SpectralNorm** — weight normalization for training stability

Default layer config: `(banded_swa, vectorized_lin) × 3 = 6 layers`. d_model=256, vocab_size=16384.

- [[v1-improvements|V1 Improvements]]

### V2 Model — Pure Linear Attention

All layers are LinearAttentionBlock. O(T) forward and backward — eliminates quadratic attention on CPU.
- No MoE, no SWA, no RoPE (learned positional encodings)
- Tied embeddings only, optional logit bias
- Sampled softmax supported (same pool-based loss as V0)
- Best ROI: eliminates quadratic bottleneck, stays in transformer framework

- [[v2-model|V2Model]]

### HybridModel — 3 SWA + 3 LinearAttention

Combines V0's SWA learning capacity with V1's LinearAttention throughput:
- Layers 0-2: Block with banded attention (proven learning capacity)
- Layers 3-5: LinearAttentionBlock (O(T) throughput)
- SWA layers support MoE; LinearAttentionBlock does not
- Aims to combine V0's convergence rate with V2's speed

- [[hybrid-model|HybridModel]]

### SandwichModel — LoopBlock with Prelude/Core/Coda

Implements recurrent-depth architecture via LoopBlock:
- Prelude: linear layer to project input
- Core: LoopBlock wrapping SWA layer, R repetitions with re-injection
- Coda: linear layer to project back to d_model
- DeepLoop scaling: alpha = sqrt(2N), beta = 1/sqrt(8N) for shared weights
- Re-injection: s_i = inner_block(boundary(e, s_{i-1}), mask, doc) + alpha·e

## Design Philosophy

The architecture is a **compiler/roofline paper wearing an LM costume**. Choices are justified in microseconds of GEMM dispatch and L2 residency, not in "we tried GQA because Llama did."

### Key Design Decisions

1. **Few layers (6)** — reduces dispatch overhead per sequence
2. **Hybrid linear/SWA attention** — avoids full softmax quadratic cost at 4k context
3. **ReLU² activation** — cheaper, AMX-friendly, no gate projection (vs SwiGLU)
4. **Tied embeddings** — reduces param count
5. **GQA-ish (2:1)** — balances attention quality with memory bandwidth
6. **doc_isolation** — critical for packed multi-doc sequences (SWA leaks otherwise)

### Why Linear + SWA at This Size?

Full softmax attention at 4k with d=256 is a dispatch/bandwidth loser on one core. This is the same pressure that produced Mamba, Griffin, Hymba, Nemotron-H — but here the constraint is one TMUL, not an H100.

## Shared Components

- **RoPE:** half-split rotary position embedding, optional cyclic window (`rope_window`)
- **RMSNorm:** per-channel gains; ScalarRMSNorm (single gain) for MoE to prevent expert collapse
- **Sampled Softmax:** pool-based loss for large vocabularies
- **Compiled Loss:** torch.compile wrapper for forward+loss path
- **Gradient Checkpointing:** `torch.utils.checkpoint` wrapping each block

## Related

-  — six improvements on V0
-  — pure linear attention
-  — 3 SWA + 3 LinearAttention
- [[sandwich-looping|SandwichModel]] — LoopBlock with prelude/core/coda (documented in sandwich-looping)
- [[banded-swa|Banded Sliding Window Attention]]
- [[linear-attention-block|LinearAttentionBlock]]
- [[linear-attention|Linear Attention]] — FWP equivalence and delta-rule family
- [[fast-weight-programmers-and-linear-transformers]] — outer-product memory implementation guide
- [[cpu-native-training|CPU-Native Training]] — where this architecture is trained
- [[amx-reasoning-v1-instruct|AMX Reasoning V1 Instruct]] — trained model using this architecture
