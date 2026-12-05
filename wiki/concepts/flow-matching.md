---
title: Flow Matching for Generative Modeling
created: 2026-10-13
updated: 2026-10-13
type: concept
tags: [flow-matching, generative-modeling, velocity-field, lipman-2023, continuous-ot]
sources: [raw/articles/lift-loop-flow-transformers.md]
related: [diffusion-transformer, rectified-flow, stochastic-interpolants, lift-loop-flow-transformer, latent-diffusion, consistency-models, mean-flow]
state: current
---
---

# Flow Matching for Generative Modeling

## Definition

A generative modeling framework that learns a vector field v_θ(x, t) directing probability mass from a simple prior (typically Gaussian) to the data distribution. Published by Lipman et al. (ICLR 2023, arXiv:2210.02747).

## Core formulation

Independent draws x₀ ~ N(0,I), x₁ ~ p_data, t ~ U(0,1):

x_t = (1-t)x₀ + t x₁,  u* = x₁ - x₀

Standard objective (mean over batch and dimension d):

L_FM(θ) = E[ (1/d) || v_θ(x_t, t) - u* ||₂² ]

Euler integration uses T calls to the velocity network. The learned field defines an ODE dx/dt = v_θ(x, t) that generates samples from x₀.

## Relation to diffusion

Flow matching is closely related to score-based diffusion models but operates in velocity space rather than score space. The straight-path interpolation x_t = (1-t)x₀ + t x₁ is the simplest continuous optimal transport plan between the prior and data.

## Variants

- **Rectified flow** (Liu et al., arXiv:2209.03003): iterative re-estimation of the transport plan to straighten trajectories further.
- **Stochastic interpolants** (Albergo & Vanden-Eijnden, arXiv:2303.08797): generalizes the straight path to arbitrary interpolants.
- **Consistency models**: distill the ODE solver into a single-step or few-step network.
- **Mean flow**: final-only loss at s=1, contrasted with LiFT's trajectory supervision at intermediate s_k.

## One-sentence summary

Flow matching learns a velocity field v_θ(x, t) by regressing against the straight-path transport target u* = x₁ - x₀, providing an ODE-based generative model that serves as the backbone for LiFT's looped architecture.

## See Also

- [[architecture-search-methodology]]
- [[diffusion-transformer]]
- [[flow-matching]]
