---
title: FPRM — Fixed-Point Reasoning Model
created: 2026-09-22
updated: 2026-12-27
type: entity
tags: [architecture, fixed-point, looped-transformer, recursive-reasoning, puzzle-tasks]
sources: [vendor/fprm/README.md, vendor/fprm/models/README.md]
confidence: high
state: draft
---

# FPRM — Fixed-Point Reasoning Model

Fixed-Point Reasoning Model (Movahedi et al., June 2026). A non-hierarchical looped Transformer that repeatedly applies a single recurrent block toward a fixed point and halts adaptively once the iteration converges.

## Paper

**Fixed-Point Reasoners: Stable and Adaptive Deep Looped Transformers**  
https://arxiv.org/abs/2606.18206

## Architecture

Single recurrent block applied repeatedly. Pre-norm + residual scaling for improved signal propagation. The block is wrapped by `ACTLossHead` (loss + halting logic) in `losses.py`.

### Key config options

| Field | Meaning |
|---|---|
| `max_iter`, `max_iter_dist` | training fixed-point budget (det = fixed max_iter; gamma/expon sample per step) |
| `max_iter_eval` | iteration cap at eval / test-time scaling |
| `n_backwards_L` | with-grad fixed-point steps backpropagated (activation memory ∝ this) |
| `fp_thresh`, `stepsize`, `stepsize_decay`, `decay_patience` | fixed-point solver — convergence threshold + adaptive step size for halting |
| `init_std` | std of the fixed-point iterate's initialization |
| `residual_scale`, `alpha_1_init`, `alpha_2_init` | residual scaling (signal propagation) |
| `norm_type`, `norm_placement` | normalization scheme (e.g. pre-norm) |
| `conv_type`, `conv_kernel_size` | optional conv over the grid (conv2d for Sudoku, conv1d for Maze) |

## Models in the repo

| arch | Class | Notes |
|---|---|---|
| `fprm` | `FixedPointReasoningModel_ACTV1` | The paper's model — fixed-point looped Transformer |
| `trm` | `TinyRecursiveReasoningModel_ACTV1` | TRM baseline |
| `trm_singlez` | `TinyRecursiveReasoningModel_ACTV1` | TRM variant — single latent state |
| `trm_hier6` | `TinyRecursiveReasoningModel_ACTV1` | TRM variant — 6-level latent hierarchy |
| `hrm` | `HierarchicalReasoningModel_ACTV1` | HRM baseline |
| `transformers_baseline` | `Model_ACTV2` | non-recursive transformer ablation (H/L recursion removed, ACT kept) |

## Datasets

| Task | Dataset | Source |
|---|---|---|
| Sudoku-Extreme | 1000 puzzles × 1000 augmentations | Hugging Face Hub |
| Maze-Hard 30×30 | 1K (8× augmented collapses to ~5%) | Hugging Face Hub |
| State-tracking | A5 and S5 permutation groups (2M sequences each) | Generated locally |

## Evaluation

FPRM scales better with compute than TRM on Sudoku-Extreme and halts at the right point via fixed-points, despite being non-hierarchical.

## License

MIT (Samsung Electronics + authors). Code and weights available at https://github.com/nilskiKonjIzDunava/fprm.

## See Also

- [[fixed-point-looped-transformer]] — the method
- [[trm]] — the Tiny Recursive Model baseline
- [[hrm]] — the Hierarchical Reasoning Model baseline
- [[cpu-native-training]] — AMX alternative to GPU-based FPRM training
- [[tiny-models-emergence]] — emergence at small scale

<!-- merged from concepts/fprm.md (archived 2026-12-27) -->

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
