---
title: M2R Architecture (SUPERSEDED)
created: 2026-09-07
updated: 2026-12-04
type: concept
tags: [architecture, transformer, linear-attention, moe, cpu-native, v0, v1, v2]
sources: [tinylab/model/core.py, tinylab/model/v1/core.py, tinylab/model/sandwich_model.py, tinylab/config.py]
state: [CURRENT]
superseded_by: [tinylab-model-families, v0-model, amx-paper]
---

# M2R Architecture (SUPERSEDED)

> **Deprecated 2026-12-04.** This page is superseded by three clearer pages:
> - [[amx-paper]] — the original AMX paper/repo (source of truth)
> - [[v0-model]] — our replication of the AMX paper
> - [[tinylab-model-families]] — all 33 tinylab model families
>
> The term "M2R" conflated the AMX paper with our work. See the new pages for the correct boundary.

This page is preserved for backward-compatibility. All cross-references have been updated.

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
3. **GELU activation** (tinylab switched from ReLU² on 2026-12-07 for gradient flow in looped blocks)
4. **Tied embeddings** — reduces param count
5. **GQA-ish (2:1)** — balances attention quality with memory bandwidth
6. **doc_isolation** — critical for packed multi-doc sequences (SWA leaks otherwise)

### Why Linear + SWA at This Size?

Full softmax attention at 4k with d=256 is a dispatch/bandwidth loser on one core. This is the same pressure that produced Mamba, Griffin, Hymba, Nemotron-H — but here the constraint is one TMUL, not an H100.

## Verification Status (Nov 2026)

### RMSNorm — Verified arXiv:1910.07467
**Source:** Zhang & Sennrich, NeurIPS 2019

Our `RMSNorm` matches the paper exactly: `x / RMS(x) * weight`, where `RMS(x) = sqrt(mean(x^2))`. We remove the mean-centering step that LayerNorm uses. The paper proves RMSNorm is invariant to input/weight rescaling, which stabilizes training. Our implementation uses PyTorch's `F.rms_norm` for efficiency. The paper reports 7-64% speedup over LayerNorm at comparable quality.

**ScalarRMSNorm:** Our per-channel collapse prevention is an innovation not in the original paper. Expert collapse to rank-1 was an empirical finding in our MoE runs.

### RoPE — Verified arXiv:2104.09864
**Source:** Su et al., RoFormer (2021)

Our `rope()` function matches the paper exactly: split d into d/2 pairs, rotate each pair by angle `m * theta_i` where `theta_i = 10000^(-2i/d)`. The inner product `q_m^T k_n` depends only on relative offset `n-m`, which is the key property that enables extrapolation.

**YaRN / NTK-by-parts:** Our `rope_with_ntk_by_parts()` implements the full YaRN method (ICLR 2024) matching the GPT-OSS / PyTorch Torchtitan reference implementations:

- Dimension-wise ramp blending uses **correction dimensions** computed from context length:
  - `low = d_half * log(context_len / (beta_slow * 2π)) / log(base)` — below this, fully rescaled
  - `high = d_half * log(context_len / (beta_fast * 2π)) / log(base)` — above this, preserved
  - Linear interpolation between `low` and `high`
- Uses `beta_slow=1.0, beta_fast=32.0` (GPT-OSS defaults, tuned for Llama; our defaults)
- Works in **log-space** for numerical stability: `new_log_freq = (1-ramp) * rescaled + ramp * original`
- Rescaled frequencies: `log(freq'_d) = log(freq_d) - log(s)`
- High-frequency dimensions preserved for short-range accuracy; low-frequency fully rescaled for stable extrapolation

**NTK-aware scaling:** Our `rope_with_ntk()` implements simple base-frequency scaling (`base' = base / s`). Fast, widely used, but not optimal for long-context extrapolation. Use `rope_with_ntk_by_parts()` for production long-context training.

**Gaps:** YaRN temperature scaling (`sqrt(1/t) = 0.1 * ln(s) + 1`) and dynamic scaling (adaptive s based on current sequence length) are not yet implemented. These are optional extensions for long-context training.

### SwiGLU vs ReLU² — Verified arXiv:2002.05202
**Source:** Shazeer, GLU Variants Improve Transformer (2020)

Our Block uses `silu(h1) * h2` (SiLU-gated linear unit), which is the gated-MLP variant from Shazeer's paper. The paper found:
- **SwiGLU** (Swish-based gate): best perplexity at 1.944 (vs ReLU at 2.011)
- **GEGLU** (GELU-based gate): 1.942, essentially tied with SwiGLU
- **ReGLU** (ReLU-based gate): 1.953
- All variants use 3 weight matrices; d_ff reduced by 2/3 to match parameter count

**Our MoE uses ReLU²** (not SiLU) because:
- `relu(a)^2 * b` costs the same as `a * b` (both at memory floor)
- `silu(a) * b` is 2.7x slower (SiLU requires sigmoid + multiply)
- On CPU, memory bandwidth is the bottleneck, not compute

**Trade-off:** SwiGLU/GEGLU would give better perplexity at the same parameter count, but ReLU² gives better throughput on CPU. For our >20k tok/s target, ReLU² is the right choice in the MoE path.

### Linear Attention — Verified
**Source:** FWP equivalence and delta-rule family (multiple papers)

Our `LinearAttentionBlock` uses chunked prefix-scan for O(T) attention. This is consistent with the linear attention literature. We use:
- Learnable per-head decay via sigmoid gate
- Document boundary reset (DOC_RESET constant)
- Learned positional embedding (replacing RoPE, which competes with decay)

This is a valid approach. Linear attention does not need RoPE because the decay signal serves as position encoding.

### SwA (Banded) — Verified
**Source:** Banded attention, AMX paper (Diamos 2026)

Our banded SWA uses a single SDPA call with banded causal mask. O(L·W) memory. GQA (2:1 kv:q heads). QKNorm before SDPA. Full-sequence RoPE (not chunk-local). Document isolation via `doc_ids()`. All verified correct.

## Shared Components

- **RoPE:** half-split rotary position embedding, optional cyclic window (`rope_window`). Verified against arXiv:2104.09864. YaRN/NTK-by-parts implemented (arXiv:2306.15595). Temperature scaling and dynamic scaling not yet implemented.
- **RMSNorm:** per-channel gains; ScalarRMSNorm (single gain) for MoE to prevent expert collapse. Verified against arXiv:1910.07467.
- **Gated MLP:** SiLU-gated linear unit (SwiGLU variant) in Block, ReLU² in MoE for CPU throughput. Verified against arXiv:2002.05202.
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
