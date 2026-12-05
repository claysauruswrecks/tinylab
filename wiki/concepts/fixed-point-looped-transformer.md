---
---
title: Fixed-Point Looped Transformer
created: 2026-09-22
updated: 2026-09-22
type: concept
tags: [architecture, fixed-point, looped-transformer, recursive-reasoning, halting]
sources: [vendor/fprm/README.md, vendor/fprm/models/README.md]
confidence: high
state: draft
---

# Fixed-Point Looped Transformer

A Transformer architecture that repeatedly applies a single recurrent block toward a fixed point and halts adaptively once the iteration converges. Implemented in the FPRM codebase.

## How it works

1. Initialize a hidden state `h_0` from input.
2. Repeat `h_{t+1} = f(h_t)` until convergence or `max_iter`.
3. Halting is adaptive: `fp_thresh` + `stepsize` + `stepsize_decay` + `decay_patience` determine when to stop.
4. Backpropagation goes through `n_backwards_L` with-grad fixed-point steps (activation memory ∝ this).

## Why it matters

- Non-harchical but scales better with compute than hierarchical baselines (TRM, HRM) on puzzle tasks.
- Halts at the right point via fixed-points — does not overcompute.
- `max_iter_dist` allows training to sample iteration counts (gamma/expon), making the model robust to different halting depths at eval.

## Signal propagation

Pre-norm + residual scaling (`residual_scale`, `alpha_1_init`, `alpha_2_init`) keeps gradients flowing across many iterations. Without this, deep loops collapse.

## Config variants for training

| Training mode | Iteration schedule |
|---|---|
| `det` | Fixed `max_iter` every step |
| `gamma` | Sample from Gamma distribution per step |
| `expon` | Sample from Exponential distribution per step |

## See Also

- [[fprm]] — the Fixed-Point Reasoning Model
- [[trm]] — Tiny Recursive Model baseline
- [[hrm]] — Hierarchical Reasoning Model baseline
- [[recursive-reasoning]] — broader concept
