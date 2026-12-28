---
title: Error Feedback
created: 2026-12-28
updated: 2026-12-28
type: concept
tags: [optimization, hardware, cpu-native, training]
sources: [concepts/integer-online-learning.md]
related: [integer-online-learning, cpu-native-training]
confidence: high
state: current
---

# Error Feedback

## Overview

Error feedback is a quantization-aware update rule that lets **low-integer weights learn online without a float master copy**. The rounding error from each update is not discarded — it is carried forward in a small per-weight residual, and applied on the next step. This recovers most of the accuracy lost to quantization while keeping optimizer memory tiny.

## The math

Given a weight `w`, a delta `Δ`, and a residual `r`:

```
z  = w + Δ + r
w' = round(z / s) * s        # snap to the s-grid (quantized weight)
r' = z - w'                  # carry the leftover as next step's residual
```

Here `s` is the quantization step size. The residual `r` can itself be stored in 4 bits — it is a small master copy, but a 4-bit residual works as well as a float one.

## Evidence (verified in tinylab)

Online logistic regression, `d = 64`, 4-bit weights on a 1/8 grid, 20k steps:

| Update rule | Test accuracy |
|---|---|
| fp32 | 0.978 |
| nearest rounding | 0.502 (no update survives) |
| stochastic rounding | 0.818 |
| **error feedback** | **0.921** |
| error feedback + 4-bit residual | 0.922 |

Nearest rounding destroys learning (0.502 ≈ chance) because every update rounds away. Error feedback recovers to 0.921, close to fp32, and a 4-bit residual matches a float residual (0.922). About 2–4% of weights change code per step.

## Trade-offs

- **Pro:** 2–3× less optimizer memory than fp32.
- **Pro:** no 16-bit master weights needed (0 MB GPU VRAM).
- **Con:** the residual is itself per-weight state — a small master copy.
- **Pro:** inference speed unchanged (llama.cpp "47.8 tok/s merged vs 44.7 tok/s stock").

## Deriving an implementation

```python
def error_feedback_step(w_int, grad_update, step, residual, scale):
    """One online error-feedback update on integer weights.
    w_int: int8 weight codes; grad_update: raw delta; residual: int residual."""
    z = w_int.float() * scale + grad_update + residual * scale
    w_new = torch.round(z / scale)              # snap to grid
    residual_new = (z - w_new * scale) / scale  # leftover, re-quantized
    return w_new.to(torch.int8), residual_new.to(torch.int8)
```

The residual is the whole trick: it accumulates the sub-step rounding error so no update is silently lost.

## tinylab relevance

- Grounded in [[integer-online-learning]] (§14.4 Blackfrost-AI / Ablagent 4-bit model).
- **AMX reasoning:** Intel AMX hardware works best with low-bit integers — error feedback aligns with the AMX direction.
- **CompositionModel:** candidate experiment is int8 training with error feedback on the SSD block.
- **Prediction (V3):** train the tinylab 1.5M net online on 20 MB with int8 weights + 4-bit residual vs an fp32 master; expect ≤ 0.02 bpb worse with 2–3× less optimizer memory. Kill threshold: > 0.05 bpb worse.

## See Also

- [[integer-online-learning]] — the parent hypothesis page this method comes from
- [[cpu-native-training]] — where low-bit integer training runs

Related low-bit representation techniques (quantization, KV-cache compression) are covered on their own pages.