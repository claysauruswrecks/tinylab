---
---
title: FPRM — Fixed-Point Reasoning Model
created: 2026-09-22
updated: 2026-09-22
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
