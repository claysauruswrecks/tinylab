---
type: concept
name: stair-self-training
created: 2026-12-26
source: frontier_physics_tinylab_llm_mechanisms.md §6.3
title: STaR-Style Self-Training (Expert Iteration)
updated: 2026-12-26
tags: [reasoning, model, math, v2]
---

# STaR-Style Self-Training (Expert Iteration)

## Summary
Self-training on checked reasoning traces: the model generates scratchpad walks, legal ones are kept, and it is trained again. Combined with a human-written curriculum of "bridge" rules.

## WalkureAlice's Math Runs
| Run | Layers | D(2..6) | INT | TAY(2..6) | ODE |
|-----|--------|---------|-----|-----------|-----|
| Exp 15B (silent alignment) | 6–7 | OOD wall | 0.0% | 34.8–47.7% | 39–57% |
| Exp 16A Silent_NoBridge | 7 | 65.0% | 100.0% | 30.8% | 95.8% |
| Exp 16A Bridged_Thinker | 8 | 79.2% | 80.2% | 87.5% | 15.6% |
| Exp 16B Bridged_Thinker_V2 | 8 | 100.0% | 51.0% | 100.0% | 100.0% |

## Key Insight
The ODE jump from 15.6% to 100% came after adding a missing "bridge" rule by hand. This is not recursive self-improvement in the strong sense — it requires human curriculum design.

## Prior Art
- STaR: Self-Tuned Reasoning (2203.14465)
- Scratchpads (Nye et al. 2112.00114)
- Expert iteration

## (ω, γ) Mapping
The math task is literally rotation by ω = π/2. d/dx on {sin, cos, −sin, −cos} is multiplication by i, and integration is multiplication by −i = i³. The model "inventing the equivalence −1 ≡ +3 (mod 4)" is the group structure of {1, i, −1, −i}.
