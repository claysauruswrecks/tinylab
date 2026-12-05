---
title: Depth Generalization in Recurrent Networks
created: 2026-10-13
updated: 2026-10-13
type: concept
tags: [depth-generalization, recurrent-networks, weight-sharing, algorithmic-tasks, universal-transformer]
sources: [raw/articles/lift-loop-flow-transformers.md]
related: [universal-transformer, looped-transformer, recurrent-depth, depth-generalization, training-for-longer-rollouts, lift-loop-flow-transformer]
state: current
---
---

# Depth Generalization in Recurrent Networks

## Definition

The ability of weight-shared recurrent networks to generalize to execution depths (rollout lengths) that exceed the depth seen during training. A key challenge for looped architectures.

## Key findings

- **Schwarzschild et al. (arXiv:2106.04537):** Demonstrated depth generalization on algorithmic tasks. Weight-shared networks can solve tasks requiring more computation steps than seen during training.
- **Bansal et al. (2022):** Training for longer rollouts improves extrapolation. Models trained with a distribution over rollout lengths generalize better.

## Relation to LiFT

LiFT directly addresses depth generalization: the model is trained at K_train=2 loops but generalizes to K_inf=16 at inference. The trajectory supervision (fractional targets along a chord) is the key mechanism enabling this extrapolation, as opposed to naive deep supervision which degrades past training depth.

## One-sentence summary

Depth generalization is the ability of weight-shared recurrent networks to solve tasks requiring more computation steps than seen during training; LiFT achieves this on image generation via trajectory supervision on fractional path targets.

## See Also

- [[architecture-search-methodology]]
- [[cpu-training-throughput-optimization]]
- [[training-nan-debugging]]
