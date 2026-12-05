---
---
title: Fixed-Point Reasoning Model (FPRM)
created: 2026-09-24
updated: 2026-09-24
type: concept
tags: [architecture, fixed-point, looped-transformer, recursive-reasoning, halting]
sources: [vendor/fprm/README.md, vendor/fprm/models/README.md]
confidence: high
state: draft
---

# Fixed-Point Reasoning Model (FPRM)

## Overview

Fixed-Point Reasoning Model (Movahedi et al., June 2026, arXiv:2606.18206). A non-hierarchical looped Transformer that repeatedly applies a single recurrent block toward a fixed point and halts adaptively once the iteration converges.

## How it works

1. Initialize hidden state `h_0` from input.
2. Repeat `h_{t+1} = f(h_t)` until convergence or `max_iter`.
3. Halting is adaptive: `fp_thresh` + `stepsize` + `stepsize_decay` + `decay_patience` determine when to stop.
4. Backpropagation goes through `n_backwards_L` with-grad fixed-point steps (activation memory ∝ this).
5. Training can sample iteration counts via `max_iter_dist` (det/gamma/expon distributions).

## Key parameters

| Parameter | Role |
|-----------|------|
| `max_iter` | Training fixed-point budget (det = fixed max_iter; gamma/expon sample per step) |
| `n_backwards_L` | With-grad fixed-point steps backpropagated (activation memory ∝ this) |
| `fp_thresh`, `stepsize`, `stepsize_decay`, `decay_patience` | Fixed-point solver — convergence threshold + adaptive step size for halting |
| `init_std` | Std of the fixed-point iterate's initialization |
| `residual_scale`, `alpha_1_init`, `alpha_2_init` | Pre-norm + residual scaling to keep gradients flowing across many iterations |

## Model variants

| Variant | Description |
|---------|-------------|
| `fprm` | FixedPointReasoningModel_ACTV1 — the paper's model — fixed-point looped Transformer |
| `trm` | TinyRecursiveReasoningModel_ACTV1 — TRM baseline |
| `trm_singlez` | TinyRecursiveReasoningModel_ACTV1 — TRM variant, single latent state |
| `trm_hier6` | TinyRecursiveReasoningModel_ACTV1 — TRM variant, 6-level latent hierarchy |
| `hrm` | HierarchicalReasoningModel_ACTV1 — full hierarchy baseline |

## Why it matters

- Non-hierarchical but scales better with compute than hierarchical baselines (TRM, HRM) on puzzle tasks.
- Halts at the right point via fixed-points — does not overcompute.
- `max_iter_dist` allows training to sample iteration counts (gamma/expon), making the model robust to different halting depths at eval.
- Signal propagation via pre-norm + residual scaling keeps gradients flowing across many iterations. Without this, deep loops collapse.
- Training modes: `det` (fixed max_iter every step), `gamma` (sample from Gamma), `expon` (sample from Exponential).

## Comparison: fixed-point vs hierarchical

| Dimension | FPRM (fixed-point) | TRM/HRM (hierarchical) |
|-----------|-------------------|----------------------|
| Hierarchy | None | Multi-level latent state |
| Halting | Adaptive via fixed-point convergence | Fixed depth or step count |
| Compute scaling | Scales better with compute | More params per useful iteration |
| Memory | Activation memory ∝ n_backwards_L | Deeper backprop through hierarchy |

## Code

https://github.com/nilskiKonjIzDunava/fprm

## See Also

- [[fixed-point-looped-transformer]] — the FPRM method
- [[trm]] — Tiny Recursive Model baseline
- [[hrm]] — Hierarchical Reasoning Model baseline
- [[recursive-reasoning]] — broader concept
- [[input-reinjection]] — re-injection is mandatory in looped models
- [[deeploop]] — residual scaling for shared weights
