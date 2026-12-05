---
---
title: L3-Cache Optimization for CPU Training
created: 2026-09-23
updated: 2026-12-04
type: concept
tags: [l3-cache, optimization, cpu-training, memory, gradient-checkpointing, mixed-precision, fp16, bf16, numerical-stability, activation-clipping, rmsnorm, amp]
sources: [raw/articles/outrageously-small-amx-lm-wiki-brief.md]
state: [CURRENT]
---

# L3-Cache Optimization for CPU Training

## Overview

Strategies for reducing memory pressure during single-core CPU training to fit within L3 cache limits (~16-32MB on Emerald Rapids). When active tensors exceed L3, the CPU must fetch from main memory, reducing effective throughput from the roofline peak of 2,231 GF/s bf16 matmul to memory-bandwidth-bound performance.

## Why L3 Cache Matters for CPU Training

- **L2-resident inference** ([[l2-resident]]) works because bf16 weights fit in ~15MB L2 cache at 14,572 tok/s
- **Training is different**: the optimizer state (Adam, fp32 params + 2x momentum) + activations + gradients dwarf the weights
- At seq=16384, total training memory reaches ~2033MB — 60-125x L3 cache
- The bottleneck is **gradient checkpointing** (recompute activations) and **activation storage** during backward pass

## Memory Breakdown (seq=16384, V1Model, 5.1M params)

| Component | Memory (MB) | % of Total | Notes |
|-----------|-------------|------------|-------|
| MLP intermediates | 1258.3 | 62% | Dominant: d_ff=640, forward+backward activations |
| Hidden states | 302.0 | 15% | Per-layer embeddings during forward/backward |
| Attention intermediates | 352.3 | 17% | SWA (window=256) + linear attention state |
| Weights | 30.0 | 1.5% | bf16 weights, cache-resident |
| Adam optimizer state | 59.9 | 2.9% | fp32 params + 2x momentum, not gradient-checkpointable |
| **TOTAL** | **~2033** | **100%** | |

## Strategy 1: Gradient Checkpointing (Activation Checkpointing)

**What it does:** Store only the input to each layer during forward pass. Recompute activations during backward pass instead of storing them.

**Trade-off:** ~6x reduction in activation memory (from 2033MB to ~340MB), but 2x compute overhead (recompute forward pass during backward).

**Implementation pattern:**
```python
# Wrap layer inputs in a checkpoint hook
from torch.utils.checkpoint import checkpoint

def forward_with_checkpointing(self, hidden_states):
    for layer in self.layers:
        hidden_states = checkpoint(layer, hidden_states)
    return hidden_states
```

**Cost analysis:**
- Saves ~1693MB activation memory
- Adds ~50% extra FLOPs (recompute forward during backward)
- On AMX: recomputed GEMMs may be faster than memory fetch from main RAM

**Priority: HIGH.** This is the single largest memory savings with acceptable compute cost.

## Strategy 2: Reduce d_ff (MLP Hidden Dimension)

**What it does:** Reduce `d_ff` from 640 to match or approach `d_model` (256).

**Trade-off:** MLP memory scales with `d_ff`. Reducing 640→256 cuts MLP intermediates from 1258MB to ~490MB (61% reduction).

**Cost analysis:**
- Saves ~768MB activation memory (no compute overhead)
- Reduces model expressivity (smaller intermediate expansion)
- May hurt downstream task performance — measure with ablation

**Priority: MEDIUM.** No compute cost, but architectural impact. Good to test in parallel with gradient checkpointing.

## Strategy 3: Mixed Precision (bf16 Weights + fp32 Optimizer)

**What it does:** Store weights in bf16, cast to fp32 for forward pass. Keep Adam optimizer in fp32.

**Trade-off:** Weights drop from 28.6MB (fp32) to 14.3MB (bf16) — a 50% reduction. Optimizer state stays fp32 (required for convergence).

**Precision scan results (V0, seq=4096, 20 steps):**
- **bf16:** loss 5.53, 1.015 steps/s — learns well
- **fp32:** loss 7.13, 1.538 steps/s — slower convergence
- **fp16:** NaN loss — unstable gradient underflow
- **fp64:** loss 6.97, 0.345 steps/s — 4.5x slower, no benefit

### fp16 vs bf16: Why fp16 Fails in Our Models

fp16 has a 10-bit mantissa but only a 5-bit exponent (max value ~65,504). bf16 has a 7-bit exponent (max value ~3.4×10³⁸, same as fp32) but only a 7-bit mantissa.

**Root cause:** During forward pass with CompositionModel (SSD + LoGo attention), activation values grow to ~75K, exceeding fp16's maximum representable value. This causes:
1. **Overflow in attention logits** — attention masks with `-1e9` overflow to `-inf` in fp16 (max negative is -65,504). Fixed by using dtype-aware mask values: `-65504` for fp16, `-32768` for bf16.
2. **Large activations overflow** — when activations exceed 65,504, they become `inf`, and `inf × weight = nan`. This happens consistently at step 8 in AdamW fp16 training.
3. **AdamW eps underflow** — default `eps=1e-8` becomes 0.0 in fp16, causing division by zero in the adaptive denominator. Fixed by using `eps=1e-3` for fp16.
4. **Muon NS instability** — Newton-Schulz iteration produces spurious negative eigenvalues in the Gram matrix `X @ X.T` in fp16. Fixed by Gram NS with fp32 normalization and restart at iteration 2.

bf16 avoids all four issues because its 7-bit exponent gives it fp32-range (values up to ~3.4×10³⁸), while its 7-bit mantissa is sufficient for convergence (loss curves match fp32).

#### Solutions for fp16 Large Activation Overflow

If fp16 training is required (e.g., for memory savings on constrained hardware), the community uses these techniques:

1. **RMSNorm fp32 accumulation** (the standard fix): The most common overflow point in fp16 is the RMSNorm `sum(x²)` reduction. When any `|x| > 256`, its square overflows fp16 (256² = 65,536 > 65,504). Production kernels always upcast to fp32 for the sum-of-squares, then cast back. Llama `LlamaRMSNorm` does this: `hidden_states.to(torch.float32)` before `pow(2).mean()`. PyTorch PR #134106 confirmed that fused RMSNorm kernels that skip this upcast produce wrong answers in fp16.

2. **Attention fp32 accumulation** (HuggingFace standard): Cast attention weights to fp32 before softmax, then cast back. The pattern from PR #17437 / #10956: `nn.functional.softmax(attn_weights, dim=-1, dtype=torch.float32).to(torch.float16)`. This prevents `inf` in the softmax from large QK dot products.

3. **Activation clipping** (HuggingFace Pegasus PR #7243): Clamp activations near the fp16 boundary before they become `inf`. The pattern:
   ```python
   max_dtype = torch.finfo(hidden_states.dtype).max  # 65504
   clamp_value = torch.where(torch.isinf(hidden_states).any(), max_dtype - 1000, max_dtype)
   hidden_states = torch.clamp(hidden_states, min=-clamp_value, max=clamp_value)
   ```
   Applied at the output of each encoder/decoder layer. Improves ROUGE by 0.1 in fp16. Works for all models inheriting from Bart.

4. **Loss scaling with GradScaler** (AMP pattern): Scale the loss by a factor S (default 2¹⁶) before backward, unscale gradients before the optimizer step. This handles gradient underflow but does NOT prevent activation overflow in the forward pass.

5. **Switch to bf16** (the simplest fix): bf16 has fp32 exponent range, so values up to ~3.4×10³⁸ never overflow. The only trade-off is reduced mantissa precision (7 bits vs 10 bits for fp16), which affects convergence granularity but not stability.

**Our convention:** Use `dtype: bf16` for all CompositionModel training. fp16 is viable only with the fp16 stability fixes (dtype-aware masks, AdamW eps=1e-3, Gram NS), but bf16 is simpler and more robust.

**Implementation pattern (PyTorch native AMP):**
```python
from torch.cuda.amp import autocast  # works on CPU too for dtype casting
# or manual: cast weights to bf16, accumulate in fp32
```

**Priority: HIGH.** Already validated as optimal. Adopt as default for training.

## Strategy 4: RoPE Looping (Cyclic Positional Encoding)

**What it does:** Instead of allocating position embeddings for the full sequence length, cycle through a fixed window of positions. Position index = `position % window_size`.

**Trade-off:** O(1) positional memory regardless of context length. Periodic artifacts at multiples of the window size (tokens may confuse position k with position k + window).

**Cost analysis:**
- Saves all position embedding memory for the sequence dimension
- No compute overhead — just mod operation in RoPE index
- May hurt long-range dependency learning — test with ablation

**Priority: LOW-MEDIUM.** Easy to implement, low risk, but untested on this architecture. Good candidate for follow-up experiments.

## Strategy 5: Document Chunking with Isolation

**What it does:** Break long documents into chunks that fit in sequence length. Maintain document boundaries — no linear attention state or SWA carries across document boundaries.

**Trade-off:** More documents per training step, but shorter effective context. Prevents attention leakage between unrelated documents.

**Already partially implemented** in `[[doc-isolation]]`. Can be combined with gradient checkpointing for best results.

**Priority: MEDIUM.** Complements other strategies, not a standalone fix.

## Strategy 6: Sliding Window Attention + Periodic Full Attention

**What it does:** Use SWA (window=256) for most layers, but insert full attention at periodic intervals (e.g., every 16 layers) to capture long-range dependencies.

**Trade-off:** Keeps memory at O(window) for most layers, while still capturing global context periodically.

**Priority: LOW.** Requires architectural changes. Keep for future exploration.

## Recommended Implementation Order

1. **Mixed precision bf16** (already validated) — immediate win, no architectural changes
2. **Gradient checkpointing** — largest memory savings, 2x compute cost acceptable
3. **Reduce d_ff** — easy parameter change, no code changes, test as ablation
4. **RoPE looping** — simple implementation, test as separate experiment
5. **Document chunking** — already partially implemented, refine with checkpointing

## Related

- [[cpu-native-training]] — methodology for deriving architecture from AMX roofline
-  — L2 cache residency strategy for inference
- [[roofline]] — AMX core performance analysis
- [[sliding-window-attention]] — SWA layer technique
-  — document boundary isolation
- [[m2r-architecture]] — current model architecture specifications
- [[fixed-point-looped-transformer]] — pre-norm and residual scaling patterns
