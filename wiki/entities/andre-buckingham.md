---
type: entity
name: andre-buckingham
created: 2026-12-26
source: frontier_physics_tinylab_llm_mechanisms.md §9.9
title: Andre Buckingham
updated: 2026-12-26
tags: [memory, hybrid, model]
---

# Andre Buckingham

## Summary
X user who published CerebroCortex (JEPA-based omni-modal AI memory) and ported NVIDIA's Dory2.0-4B to an AMD NPU. Names his agents "neon", "carbon" and "helium".

## Key Projects
- **CerebroCortex**: Five JEPA cortical columns (text, vision, audio, soma, motus) with Stiefel matrix bridges
- **Dory2.0-4B-NPU2**: Port of NVIDIA's looped hybrid model to AMD Ryzen AI XDNA 2 NPU
- Published weights on HuggingFace: buckmazzta/cerebro-models

## CerebroCortex Architecture
| Column | Model | Size |
|--------|-------|------|
| Text/Code | Good-View JEPA | 33M or 109M |
| Vision | ViT-B/32 + V-JEPA | — |
| Audio | Audio-JEPA ViT | — |
| Soma | MTS-JEPA | — |
| Motus | Causal-JEPA | — |

## Label
Logs or benchmarks with weights. Not re-run here.
