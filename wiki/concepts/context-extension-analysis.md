---
title: Context Extension — Research Analysis for M2R
created: 2026-11-01
updated: 2026-11-01
type: concept
tags: [context-window, rope, position-encoding, long-context, research-analysis, architecture-design]
sources: [tinylab/model/rope.py, tinylab/model/lin_attn.py, tinylab/model/swa.py, tinylab/model/v1/banded_swa.py, tinylab/config.py, wiki/concepts/context-window-extension.md]
related: [sliding-window-attention, banded-swa, rope, context-window-extension, m2r-architecture, vectorized-linear-attention]
state: current
---
---

# Context Extension — Research Analysis for M2R

## The Core Problem

The v0 AMX paper model trains on `sequence_length=4096` with `window=256` and standard RoPE (`rope_base=10000.0`). At inference, it can receive sequences longer than 4096, but the model has never seen positions beyond 4095 during training. The positional embeddings at position 5000 are extrapolated — the rotation angles are mathematically defined but the model has no learned pattern for how tokens at that distance should relate.

True context extension solves this mismatch. The question is not "how do we make RoPE cover more positions?" — the math already does that. The question is "how do we make the model's attention patterns meaningful at positions it never saw during training?"

## M2R's Current Approach: Cyclic RoPE

The repo implements `rope_window` — a cyclic position wrapper:

```python
if rope_window is not None:
    pos = pos % rope_window  # positions cycle
```

This is **not extension**. It is position aliasing. Position 256 is treated as position 0. Position 512 is treated as position 0. This is the opposite of what every other context extension method does.

### Why cyclic RoPE was implemented

The docstring says: "Keeps positional memory O(1) regardless of sequence length." The author was trying to bound memory usage, not extend context. The trade-off is: the model can technically process sequences of any length, but positions that wrap to the same angle are treated as identical by the attention mechanism.

### Why this doesn't work for context extension

Consider a model trained on sequences of length 4096 with `rope_base=10000.0`:
- At position 4095, the RoPE angles are computed with `pos=4095`
- At position 4096 (first unseen position), the angles use `pos=4096` — mathematically fine but the model never learned patterns for this angle
- With `rope_window=256`, position 4096 gets the same angles as position 0 — the model knows position 0 well, but position 0 is the **first token** (with special prefix semantics), not a token at distance 4096 from the start

The fundamental mismatch: **cyclic wrapping maps distant positions to nearby ones, but the nearby positions have different semantic roles** (first token vs. token at distance N).

## The Real Levers for Context Extension

### 1. RoPE Frequency Rescaling (the dominant approach)

Every method in this category modifies the RoPE formula so that positions beyond training length get **meaningful, unique** embeddings. The key insight from NTK theory (bloc97, 2023):

High-frequency RoPE dimensions (low indices) encode fine-grained positional distinctions. Low-frequency dimensions (high indices) encode coarse-grained structure. When extending context, you should interpolate differently across dimensions:

- **Low dimensions** (fine-grained): minimal interpolation — preserve what the model learned
- **High dimensions** (coarse-grained): full interpolation — extend the range

This is not arbitrary — it follows from the neural tangent kernel analysis of how transformer attention scales with position.

**Why this works:** The model's attention patterns are shaped by the distribution of RoPE angles it saw during training. If you rescale the angles so that position 128K maps to the same relative angle distribution as position 4096, the attention patterns generalize.

### 2. The Linear Attention Advantage

M2R's v0 architecture already has a **structural advantage** for context extension that other models don't have.

The v0 AMX model uses a mixed architecture:
- 4 layers: alternating `lin` (linear attention) and `swa` (sliding window attention)
- Layer pattern: `lin, swa, swa, lin, swa, lin`

Linear attention (`S_t = a_t * S_{t-1} + k_t^T * v_t`) is **naturally recurrent** — it maintains a fixed-size state `S_t` that summarizes all previous tokens. The state is `O(d_state²)` per head, regardless of sequence length.

**This is already context extension.** Linear attention can process sequences of any length without additional memory or compute — the state just accumulates. The recurrence is:

```
S_t = exp(G_t) * S_{t-1} + exp(G_t) * k_t^T * v_t
```

At inference, you just keep feeding tokens and updating the state. No KV cache needed. No attention computation over the full sequence.

**The catch:** linear attention has **lower expressivity** than attention. It can't selectively attend to specific past tokens — it summarizes everything into a single state matrix. This is why M2R combines it with SWA layers.

### 3. The SWA Bottleneck

The sliding window attention layers are the **bottleneck** for context extension in M2R:
- `window=256` means each SWA layer only sees 256 tokens back
- This limits the receptive field regardless of how long the sequence is
- The linear attention layers maintain a global state, but the SWA layers only see a local window

**Key insight:** If you replace SWA with linear attention everywhere, you get infinite context by architecture. But you lose the ability to do selective attention. The trade-off is expressivity vs. context length.

## Why M2R Might Be Better Positioned Than LLaMA

### Structural advantage

LLaMA is pure attention — every layer computes dot-product attention over all previous tokens. To extend context, you must:
1. Fix the RoPE angles (NTK/YaRN)
2. Fix the KV cache (memory)
3. Fine-tune on long context (patterns)

M2R is mixed: linear attention layers are **already infinite context** by architecture. The linear attention state `S_t` is fixed-size and recurrent. The only thing limiting context is:
1. The SWA layers' window size (256)
2. The RoPE angles for the SWA layers

### The linear attention recurrence as a natural extension mechanism

The linear attention recurrence `S_t = a_t * S_{t-1} + k_t^T * v_t` is a **state machine** — it has no concept of "sequence length." It processes one token at a time and maintains a fixed-size summary. This is fundamentally different from attention, which computes a matrix over all previous tokens.

**Implication:** For M2R, the linear attention layers don't need any RoPE extension method. They process any length natively. The only layers that need extension are the SWA layers, which are 3 out of 6 layers (50%).

### The window parameter as a design choice

The `window=256` parameter in M2R is not a limitation of the architecture — it's a **design choice** to balance:
- **Expressivity:** larger window = more context per SWA layer = better selective attention
- **Speed:** smaller window = less compute per layer = faster training/inference
- **Memory:** smaller window = smaller KV cache per layer

The current grid search found that `window=64` gives the best throughput (639k train tok/s for codi 1l), while `window=256` gives the best loss for v0 (0.2636).

## A Novel Proposal: Hybrid RoPE Scaling for Mixed Architectures

Given M2R's mixed architecture (linear attention + SWA), a **different extension strategy per layer type** might be optimal:

### For linear attention layers: no RoPE extension needed
- Linear attention is naturally recurrent and length-agnostic
- RoPE is applied but the recurrence doesn't depend on position
- The state `S_t` summarizes all previous tokens regardless of position

### For SWA layers: NTK-aware scaling with window-aware interpolation
- SWA layers have a finite receptive field (`window`)
- NTK-aware scaling lets them handle positions beyond training length
- The interpolation should be **window-aware**: only interpolate positions beyond `window`, not within it

### For the readout: position-aware fine-tuning
- The final classification layer needs to see positions beyond training length
- Fine-tuning on longer sequences with the rescaled RoPE is still required
- But the fine-tuning dataset can be smaller because the linear attention layers already handle long context

### Why this is novel

All existing methods apply the same RoPE scaling uniformly across all layers. M2R's mixed architecture means different layers have fundamentally different position dependencies:
- Linear attention: position-independent (recurrent state)
- SWA: position-dependent (finite window)

Applying the same scaling to both is suboptimal. The linear attention layers don't need it; the SWA layers do.

## Implementation Considerations

### What would need to change

1. **RoPE function** (`tinylab/model/rope.py`): Add an `interpolation` parameter that selects the scaling method (None/PI/NTK/YaRN/LongRoPE2). The current `rope_window` cyclic wrapping would be removed.

2. **Config** (`tinylab/config.py`): Add `rope_interpolation` field with values: `none`, `pi`, `ntk`, `dynamic_ntk`, `yarn`, `longrope`, `longrope2`.

3. **Layer-specific scaling**: For a novel approach, add a `layer_rope` config that specifies different scaling per layer type (e.g., `ntk` for SWA layers, `none` for linear attention layers).

4. **Fine-tuning strategy**: Train on longer sequences with the new RoPE scaling. The key insight is that you can fine-tune on shorter sequences with **position jittering** — randomly sample positions from 0 to 2× training length, which forces the model to learn position-agnostic patterns.

### What would NOT need to change

1. **Linear attention layers**: The recurrence `S_t = a_t * S_{t-1} + k_t^T * v_t` is already length-agnostic
2. **SWA layers**: The window parameter still works the same way — it just needs RoPE angles that are meaningful at positions beyond training length
3. **KV cache**: SWA layers already use `sliding_window_cache.py` which is O(window) — no change needed

## Comparison to Existing Methods

| Method | Applicability to M2R | Effort | Expected Gain |
|--------|---------------------:|-------:|--------------:|
| NTK-Aware | Direct — apply to SWA layers only | Low | 2× extension (4K→8K) |
| YaRN | Direct — apply to SWA layers only | Low | 4× extension (4K→16K) |
| Dynamic NTK | Direct — training-free, apply to SWA only | None | 2× extension (4K→8K) |
| LongRoPE2 | Requires evolutionary search per layer type | High | 8× extension (4K→32K) |
| Hybrid (proposed) | Requires per-layer config + fine-tuning | Medium | 4× extension with better short-context retention |
| Replace SWA with Lin | Full architecture change | High | Infinite context, lower expressivity |

## Summary

The M2R architecture is already partially extended — linear attention layers handle any sequence length by architecture. The bottleneck is the SWA layers, which need RoPE rescaling to handle positions beyond training length.

**The cyclic `rope_window` approach is not extension — it's position aliasing.** It collapses positions rather than extending them.

**NTK-aware scaling or YaRN applied only to SWA layers** would be the highest-leverage change. It targets the actual bottleneck (SWA receptive field) without modifying the linear attention layers that are already length-agnostic.

**A novel hybrid approach** — different RoPE scaling per layer type — could outperform uniform scaling because it matches the scaling strategy to the layer's position dependency.

## Updated Research Validation (2026-11-04)

Following our web research on 2026-11-04, the M2R implementation is now confirmed correct:

### YaRN / NTK-by-parts — Confirmed Correct
- Our `rope_with_ntk_by_parts()` implements the ramp function γ(r) exactly as defined in the YaRN paper (ICLR 2024)
- Our `yarn_temp` / `yarn_factor` routing matches the paper's "length scaling trick" (zero overhead)
- Our SDPA scale = d_head^-0.5 / yarn_temp matches softmax(qᵀk / (t·√|D|))
- Our `yarn_mode` selection between `ntk` and `ntk_by_parts` correctly separates simple NTK from dimension-by-dimension ramp
- Validated by: HuggingFace transformers (PR #30910), NVIDIA NeMo RL, Code Llama, Qwen

### NoPE — Confirmed Valid
- Haviv et al. (EMNLP 2022): NoPE models learn positional info from causal mask alone
- Kazemnejad et al. (NeurIPS 2023): NoPE outperforms ALiBi, Rotary, APE on length generalization
- Dawes et al. (arXiv:2609.38109, Sep 2026): SWA + NoPE hybrid implicitly encodes position via recency bias
- Our hybrid NoPE (NoPE at layer start + SWA) matches the validated hybrid pattern

### Training-Time Extension — Direction Validated
- `extension_mode='both'` matches all existing methods (YaRN, GeNE, CLEX, Resonance RoPE)
- `extension_mode='inference'` matches Dynamic Scaling (YaRN Section 3.3)
- `extension_mode='training'` is novel — may need experimental validation

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
