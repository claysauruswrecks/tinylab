---
title: Neural Cellular Automata for Reasoning
created: 2026-10-06
updated: 2026-10-06
type: concept
tags: [nca, cellular-automata, multi-step-reasoning, spatial-generalization, growing-nca, arc-agi, visual-reasoning, test-time-scaling]
sources: [raw/articles/reasoning-with-neural-cellular-automata.md]
related: [growing-neural-cellular-automata, pathfinding-nca, arc-nca, looped-transformer, recurrent-depth, sandwich-looping, fixed-point-convergence, test-time-compute, synch-training]
state: current
---
---
# Neural Cellular Automata for Reasoning

Multi-step visual reasoning can emerge from a grid of recurrent cells communicating only in a 3×3 neighborhood and updating asynchronously. A single shared local rule produces visible "chain-of-thought" dynamics on mazes, Sudoku, and ARC-AGI-1, and scales at test time in space, time, or number of stochastic trials without changing weights.

## Core mechanism

State is a grid \(X \in \mathbb{R}^{H \times W \times C}\). Channels partitioned into:

- \(C_{\text{in}}\): immutable task input (embedded tokens or pixels)
- \(C_{\text{out}}\): readable predictions
- \(C_{\text{hid}}\): latent reasoning state
- \(C_{\text{task}}\): optional task embedding (multi-task ARC)

Each cell sees its Moore 3×3 neighborhood. Perception uses learned 3×3 convolutions (maze) or fixed position-dependent attention (Sudoku, ARC). Dynamic self-attention was tried and collapsed to near-static patterns. NCA share the same decentralized philosophy as [[banded-swa]] (local-only operations with emergent global behavior) and [[synth-training]] (looped, recurrent architectures with test-time compute).

**Update:** Shared residual rule, applied asynchronously:

\[
x_{i,j}^{(t+1)} = x_{i,j}^{(t)} + m_{i,j}^{(t)} \cdot \Delta x_{i,j}^{(t)}, \quad m_{i,j} \sim \text{Bernoulli}(p_{\text{fire}})
\]

\(\Delta x\) is produced by a small shared MLP (SwiGLU on ARC). Follows Growing NCA lineage.

**Normalization:** Group normalization on hidden channels to unit L2 norm (oscillators). Stabilizes long rollouts.

## Test-time scaling (no weight change)

Three orthogonal axes:

- **Space.** Tile a larger grid. 9×9-trained model solves 201×201 mazes (reported to handle grids ~500× larger in area).
- **Time.** Increase rollout depth \(D\) (13 000 steps for 201×201 mazes).
- **Parallel trials.** \(K\) stochastic rollouts. Select by max board confidence or majority vote.

**Niche-capped diversity pruning:** Cluster trajectories by predicted board ("niches"), cap each niche (\(n_{\text{cap}}=3\)), keep highest-confidence members, drop the rest. Sudoku-Extreme wall-clock drops from ~18.4h to ~4.6h on H100s with no accuracy loss.

**Self-repair:** Local residual updates let damaged/noisy regions be rewritten by neighbors. Firing only low-confidence cells reduces total updates by ~50%.

## Results

| Task | Result | Notes |
|---|---|---|
| Maze-OOD | 100% at 201×201 | D=13 000, K=1; vs 74% DeepThink |
| Maze-Hard | 94.7% valid paths | BFS check; 89.2% conf@128 |
| Sudoku-OOD | 98.5% conf@2048 | |
| Sudoku-Extreme | 92.7% conf@512 | Wall-clock 18.4h→4.6h with pruning |
| ARC-AGI-1 | 60.3% Pass@64 | K=3264; 63.0% with 3-model ensemble |
| Visual Sudoku | 87.8% easy, 18.9% hard | End-to-end pixels → solved board |

Parameter counts: ~10k (smallest maze) to ~3.5M (ARC).

## Critical training ingredients

1. **Sample replay pool.** Buffer of intermediate states; mix fresh seeds and replayed states; unroll N steps, backprop through a chunk, write post-rollout state back. Required for stable long-horizon behavior.
2. **Asynchronous updates.** \(p_{\text{fire}} < 1\) (commonly 0.8). Adaptive \(p_{\text{fire}}\) lowers when cells are confident.
3. **Stochastic perturbations.** Gaussian noise, random damage (zero masks), occasional target swaps. Useful at test time too.

## Lineage

- **Growing NCA** (Mordvintsev et al., Distill 2020): fixed Sobel/identity filters, small MLP update, pool + damage for regeneration. Eyvind Niklasson co-author on both.
- **Pathfinding NCA** (Earle et al., 2023): hand-coded and learned BFS/DFS-style NCAs; adversarial maze mutation for length generalization. Direct precursor.
- **ARC-NCA** (Guichard et al., 2025): one NCA per task; ~12.9% on 262-task subset. 2026 paper moves to shared multi-task NCA + test-time scaling.

## Limitations

- Pixel-space OOD reasoning is weak (87.8% easy vs 18.9% hard).
- Pure locality saturates; hybrid local NCA + sparse long-range links suggested.
- Diversity search could be replaced with curiosity-driven or quality-diversity exploration.
- Results are on puzzle/graph/arithmetic generators; not a general replacement for attention on natural language tasks.
