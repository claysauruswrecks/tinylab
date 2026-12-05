---
---
title: Recursive Reasoning Models
created: 2026-09-22
updated: 2026-09-22
type: concept
tags: [architecture, recursive-reasoning, puzzle-tasks, looped-transformer]
sources: [vendor/fprm/README.md, vendor/fprm/models/README.md]
confidence: high
state: draft
---

# Recursive Reasoning Models

Architectures designed to model computation that requires reasoning through state transitions, backtracking, or iterative refinement. Implemented in the FPRM codebase.

## Models in the FPRM repo

| Model | Type | Best for |
|---|---|---|
| [[fprm]] | Fixed-point looped Transformer (non-hierarchical) | Sudoku-Extreme, Maze, state-tracking |
| [[trm]] | Tiny Recursive Model (hierarchical) | Puzzle tasks — hierarchical baseline |
| [[hrm]] | Hierarchical Reasoning Model (hierarchical) | Puzzle tasks — fully hierarchical baseline |

## Task categories

| Task | Description | Why it matters |
|---|---|---|
| Sudoku | 9×9 grid puzzle with augmentation (1000×) | Tests backtracking and state maintenance |
| Maze | 30×30 pathfinding (hard variant) | Tests path inference and dead-end avoidance |
| State-tracking | Permutation group membership (A5, S5) | Tests group operation composition and inverse |

## Comparison: fixed-point vs hierarchical

| Dimension | FPRM (fixed-point) | TRM/HRM (hierarchical) |
|---|---|---|
| Hierarchy | None | Multi-level latent state |
| Halting | Adaptive via fixed-point convergence | Fixed depth or step count |
| Compute scaling | Scales better with compute | More params per useful iteration |
| Memory | Activation memory ∝ n_backwards_L | Deeper backprop through hierarchy |

## Paper

**Fixed-Point Reasoners: Stable and Adaptive Deep Looped Transformers**  
Movahedi et al., June 2026  
https://arxiv.org/abs/2606.18206  
Code: https://github.com/nilskiKonjIzDunava/fprm

## See Also

- [[cpu-native-training]] — AMX alternative to GPU-based FPRM training
- [[tiny-models-emergence]] — emergence at small scale
