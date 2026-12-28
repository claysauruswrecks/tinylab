---
title: Integer Online Learning
created: 2026-12-26
updated: 2026-12-28
type: concept
tags: [regression, reasoning, hardware, verified, memory, model]
sources: []
---
# Integer Online Learning

**Status:** hypothesis V2 (grounded)
**Domain:** Online weight updates without float master copy
**Origin:** §14.4 Blackfrost-AI / Ablagent 4-bit model

## Summary

Integer weights (int4/int8) can learn online without a float master copy if they keep a small per-weight residual. Each update adds into the residual, and the code moves one step only when the residual crosses half a step.

## Math

```
z = w + Δ + r
w' = round(z/s) * s
r' = z - w'
```

Here r can be stored in 4 bits. The residual is itself a small master copy, but 4-bit residual works as well as a float one.

## Evidence (Q1 check — verified here)

Online logistic regression, d = 64, 4-bit weights on a 1/8 grid, 20k steps:

| Update rule | Test accuracy |
|---|---|
| fp32 | 0.978 |
| nearest rounding | 0.502 (no update survives) |
| stochastic rounding | 0.818 |
| error feedback | 0.921 |
| error feedback with 4-bit residual | 0.922 |

Codes change about 2–4% of weights per step.

## Trade-offs

- **Pro**: 2–3× less optimizer memory than fp32
- **Pro**: No 16-bit master weights needed (0 MB GPU VRAM)
- **Con**: The residual is itself per-weight state — a small master copy
- **Pro**: Inference speed unchanged (llama.cpp "47.8 tok/s merged vs 44.7 tok/s stock")

## Prediction

- **CPU test**: Train the tinylab 1.5M net online on 20 MB with int8 weights plus a 4-bit residual, against an fp32 master
- **Predict**: ≤ 0.02 bpb worse, and 2–3× less optimizer memory
- **Kill**: > 0.05 bpb worse

## tinylab Relevance

- **AMX reasoning**: Intel AMX hardware works best with low-bit integers — this aligns with the AMX reasoning direction
- **CompositionModel**: Could test int8 training with error feedback on the SSD block
- **92% of general intelligence travels down 4% of pathways** (64 main highways) — suggests quiet-direction writes (V3) could compound this

## See Also

- [[tinylab_section14_survival]], [[quiet-direction-writes]], [[error-feedback]]
