---
type: concept
name: snapping-activation
created: 2026-12-26
source: frontier_physics_tinylab_llm_mechanisms.md §7.1
title: Snapping Activation Function
updated: 2026-12-26
tags: [correction, stability]
---

# Snapping Activation Function

## Summary
A piecewise activation τ(z) = ReLU(z) − ReLU(z − 1) that erases errors below 0.5 every loop iteration. Weights are set so that z ≥ 1.5 for "1" and z ≤ −0.5 for "0". This provides stability in deeply looped transformers without LayerNorm.

## How It Works
- For "1": z ≥ 1.5 → τ(z) = z − (z − 1) = 1
- For "0": z ≤ −0.5 → τ(z) = 0 − 0 = 0
- For errors in [−0.5, 1.5]: τ(z) clamps to [0, 1]
- Every loop contracts errors below 0.5 back to the exact state

## Results
- Answer is stable at R, 2R, and 4R loops
- Trained looped models without snapping lose accuracy with more loops
- Consistent with K-extrapolation numbers getting worse (§8.2)

## (ω, γ) Mapping
Snapping plays the role of γ (damping toward an attractor). Every loop contracts errors.

## Prior Art
- Built-in bounds replace normalization (cirnosad's §5.3 claim)
- Related to quantization-aware training and error correction
