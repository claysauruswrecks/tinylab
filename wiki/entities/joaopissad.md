---
type: entity
name: joaopissad
created: 2026-12-26
source: frontier_physics_tinylab_llm_mechanisms.md §9.2
title: joaopissad
updated: 2026-12-26
tags: []
---

# joaopissad

## Summary
X user who published "CarbonVision v3" claiming 86.84% accuracy on CIFAR-10 with 472,114 parameters (0.47 MiB INT8). Named after cirnosad's "Carbon" agent.

## Key Claim
- 86.84% CIFAR-10 at 472,114 params
- Zero BatchNorm, zero LayerNorm, zero ReLU/GELU
- 23.7× smaller than ResNet-18 (11.17M params)

## Calibration
ResNet-20 (2015) has 0.27M params and reaches 91.25% on CIFAR-10. CarbonVision v3 uses 1.7× more params for 4.4 points less accuracy. The notable feature is the absence of normalisation and standard activations.

## Label
Screenshot table. No code or checkpoint released.
