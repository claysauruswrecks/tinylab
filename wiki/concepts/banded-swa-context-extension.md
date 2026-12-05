---
title: Banded SWA and Context Extension — Implementation Analysis
created: 2026-11-01
updated: 2026-11-01
type: concept
tags: [banded-swa, context-window, rope, position-encoding, architecture-design, v1-model]
sources: [tinylab/model/v1/banded_swa.py, tinylab/model/swa.py, tinylab/train/models.py, tinylab/model/v1/block.py]
related: [sliding-window-attention, banded-swa, rope, context-window-extension, context-extension-analysis, m2r-architecture, v1-model]
state: current
---
---

# Banded SWA and Context Extension — Implementation Analysis

## Does Banded SWA Make Context Extension Easier?

**Short answer: No, but it makes the bottleneck more visible.**

### What banded SWA actually does

Banded SWA (`tinylab/model/v1/banded_swa.py`) replaces the v0 chunked SDPA with a **single SDPA call** using a banded causal mask:

```python
banded_mask = (i[:, None] >= j[None, :]) & (i[:, None] - j[None, :] < W)
o = F.scaled_dot_product_attention(q, k, v, attn_mask=banded_mask, ...)
```

This is a **kernel optimization**, not an architectural change. It:
- Eliminates chunk boundary overhead
- Uses one SDPA call instead of multiple
- Computes `W = min(c.window, T)` — the window is still capped by `c.window`
- Still applies RoPE to Q and K at lines 82-85

### The RoPE application is identical to v0

Banded SWA applies RoPE the same way as v0 SWA:

```python
pos = torch.arange(T, device=dev)
if c.rope_window is not None:
    pos = pos % c.rope_window
q = rope(q, pos, c.rope_base)
k = rope(k, pos, c.rope_base)
```

Same cyclic wrapping, same `rope_base`, same position tensor. The only difference is the attention mask computation (banded vs. chunked), which doesn't affect RoPE.

### Why banded SWA doesn't help with context extension

The context extension problem is about **positional embeddings at positions beyond training length**, not about how efficiently you compute attention. Banded SWA:

1. **Still uses the same `window` parameter** — `W = min(c.window, T)` still caps at 256 (or 64)
2. **Still applies the same RoPE** — cyclic or standard, unchanged
3. **Still needs RoPE rescaling** — positions beyond training length still get meaningless angles

The only "help" banded SWA provides is **memory efficiency**: it avoids materializing intermediate chunk states. But the fundamental limitation — the model's attention patterns are shaped by RoPE angles it learned during training — is unchanged.

### What banded SWA does make easier

It makes the **SWA bottleneck more visible**. With v0's chunked SDPA, the overhead of chunk boundary handling partially masked the attention computation cost. With banded SWA's single SDPA call, the attention computation is the dominant cost, making the window size more directly proportional to throughput.

This means:
- **Banded SWA + NTK-aware RoPE** would be a clean combination: the kernel is optimized, and the positional embeddings are meaningful
- The throughput gains from banded SWA are additive with RoPE extension — they don't conflict

## Banded SWA vs Standard SWA in the Grid

Of the 222 runs in `m2r-train-all-1m`, **zero use banded SWA**. All 222 use standard SWA (`swa` layer type).

Banded SWA is only used in:
1. **V1 model** — `train/models.py` line 96 converts `swa` → `banded_swa` and `lin` → `vectorized_lin`
2. **V1 tests** — `test_rope_looping.py`, `test_v1_model.py`, `test_gradient_checkpointing.py`
3. **Benchmarks** — `bench/suites/four_axis_component.py`, `bench/runners/suite4_smoke.py`
4. **Bench suite** — `bench/suites/bench_all_families.py`

The nemotron top list models (codi, simcot, composition, v0) all use standard SWA, not banded SWA.

## Extension Methods for the Nemotron Top List Models

The top list models use these architectures:

| Model | Layers | Attention Type | SWA Layers | Lin Layers |
|-------|--------|---------------|-----------:|-----------:|
| codi | 1, 3 | 100% SWA | 1 or 3 | 0 |
| simcot | 3 | 100% SWA + GRU memory | 3 | 0 |
| composition | 6, 12 | 100% SWA + MoR + DeepLoop | 6 or 12 | 0 |
| v0 | 1 | 50% SWA / 50% Linear | 3 of 6 | 3 of 6 |

### Extension strategy per model

**Codi (1l, 3l) — 100% SWA**

Codi has **no linear attention layers** — every layer is SWA. This means:
- **Every layer needs RoPE rescaling** for context extension
- The bottleneck is uniform across all layers
- NTK-aware scaling applied globally is the simplest approach
- YaRN would give 4× extension (4K→16K) with moderate fine-tuning

**SimCoT (3l) — 100% SWA + GRU memory**

SimCoT also has **100% SWA**, but adds GRU memory (a recurrent state similar to linear attention):
- The GRU state `S_t` provides a global summary (like linear attention)
- SWA layers still need RoPE rescaling
- The GRU memory partially compensates for the SWA window limitation
- **Hybrid approach:** NTK scaling for SWA layers, no scaling for GRU (GRU state is position-agnostic)

**Composition (6l, 12l) — 100% SWA + MoR + DeepLoop**

Composition has **100% SWA** but uses:
- **MoR (Mixture of Receptors):** routes tokens to different attention heads
- **DeepLoop:** a recurrent loop within each layer
- The DeepLoop provides a global state within each layer (similar to GRU in SimCoT)
- **Hybrid approach:** NTK scaling for SWA, no scaling for DeepLoop state

**V0 (1l) — 50% SWA / 50% Linear**

V0 is the **best positioned for context extension** by architecture:
- 3 of 6 layers are linear attention — already length-agnostic
- Only 3 of 6 layers need RoPE rescaling
- The linear attention state provides global context regardless of sequence length
- **Simplest approach:** Apply NTK-aware scaling only to SWA layers, leave linear layers unchanged

### Recommended extension method: NTK-Aware + Per-Layer Selective

For all models in the top list, **NTK-aware scaling applied selectively to SWA layers** is the highest-leverage approach:

| Model | Layers needing scaling | Method | Expected extension | Effort |
|-------|----------------------:|--------|-------------------:|-------:|
| codi 1l | All 1 layer (SWA) | NTK-Aware | 2× (4K→8K) | Low |
| codi 3l | All 3 layers (SWA) | NTK-Aware | 2× (4K→8K) | Low |
| simcot 3l | 3 SWA layers | NTK-Aware (SWA only) | 2× (4K→8K) | Low |
| composition 6l | 6 SWA layers | NTK-Aware (SWA only) | 2× (4K→8K) | Low |
| composition 12l | 12 SWA layers | NTK-Aware (SWA only) | 2× (4K→8K) | Low |
| v0 1l | 3 SWA layers | NTK-Aware (SWA only) | 2× (4K→8K) | Low |

**Why NTK-Aware over YaRN:** YaRN requires a temperature factor adjustment on attention logits, which adds complexity. NTK-Aware is simpler and gives 2× extension, which covers the most common use case (8K context). If you need more, YaRN is the next step.

**Why per-layer selective:** The linear attention layers (v0) and recurrent states (SimCoT GRU, Composition DeepLoop) are already length-agnostic. Applying RoPE rescaling to them is unnecessary and could hurt short-context performance.

### The Banded SWA upgrade path

For future runs, **switching from standard SWA to banded SWA** would give:
- ~15-20% throughput improvement (eliminates chunk overhead)
- Better memory efficiency for long sequences
- Same context extension compatibility (NTK/YaRN apply identically)

The upgrade path for the nemotron pipeline:
1. **Phase 1:** Apply NTK-aware RoPE scaling to SWA layers (works with current standard SWA)
2. **Phase 2:** Switch to banded SWA for throughput gains
3. **Phase 3:** Consider YaRN for 4× extension if needed

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
