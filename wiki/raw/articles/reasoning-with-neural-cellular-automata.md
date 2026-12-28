---
source_url: https://arxiv.org/abs/2609.36126
ingested: 2026-10-06
sha256: placeholder
sha256: 5f207166355dd6eb9ffa08f463394e01eac1d59a91671aaf5246e762d4e5fe14
---
# Reasoning with Neural Cellular Automata

**Primary source:** Etcheverry et al., "Reasoning with Neural Cellular Automata." arXiv:2609.36126, 28 Sep 2026.  
HTML: https://arxiv.org/html/2609.36126  
PDF: https://arxiv.org/pdf/2609.36126  
Announcement thread: https://x.com/mayalen_etc/status/2105701039148323258  

## Core claim

Complex multi-step visual reasoning can emerge from a grid of recurrent cells that communicate only inside a 3×3 neighborhood and update asynchronously. A single shared local rule produces visible "chain-of-thought" dynamics (parallel exploration, backtracking, object transport) on mazes, Sudoku, and ARC-AGI-1, and can be scaled at test time in space, time, or number of stochastic trials without changing weights.

The paper contrasts this with global attention / synchronized architectures and treats biological decentralized computation (slime-mold pathfinding, morphogenesis) as the motivating analogy.

## Architecture

State is a grid \(X \in \mathbb{R}^{H \times W \times C}\). Channels are partitioned into:

- \(C_{\text{in}}\): immutable task input (embedded tokens or pixels)
- \(C_{\text{out}}\): readable predictions
- \(C_{\text{hid}}\): latent reasoning state
- \(C_{\text{task}}\): optional task embedding (used for multi-task ARC)

**Perception.** Each cell sees its Moore 3×3 neighborhood.

- Maze and Visual Sudoku: learned multi-head 3×3 convolutions (fixed Sobel + identity kernels appear in the pixel-space variant).
- Sudoku and ARC: fixed, position-dependent attention weights over the neighborhood. Dynamic self-attention was tried and collapsed to near-static patterns, so the authors replaced it with static kernels.

**Update.** Shared residual rule, applied asynchronously:

\[
x_{i,j}^{(t+1)} = x_{i,j}^{(t)} + m_{i,j}^{(t)} \cdot \Delta x_{i,j}^{(t)}, \quad m_{i,j} \sim \text{Bernoulli}(p_{\text{fire}})
\]

\(\Delta x\) is produced by a small shared MLP (SwiGLU on ARC). Alive/empty gating and residual form follow the Growing NCA lineage.

**Normalization.** On Sudoku and ARC, channels are split into groups and locally group-normalized to unit L2 norm (treated as oscillators). This stabilizes long rollouts.

**Readout.**

- Maze: L2 similarity of output channels to class embeddings
- Sudoku: cosine similarity
- ARC: small MLP over output channels
- Confidence: max logit / similarity per cell; board confidence is an aggregate used for trial selection

**Typical channel widths:**

| Task | Grid | C | Vocabulary | Sensing |
|---|---|---|---|---|
| Maze-OOD | train 9×9, test to 201×201 | 16 | 4 | conv |
| Maze-Hard | 30×30 | 32 | 5 | conv |
| Sudoku-OOD | 9×9 | 128 | 10 | fixed attn |
| Sudoku-Extreme | 9×9 | 256 | 10 | fixed attn |
| ARC-AGI-1 | 32×32 padded | 512 | 12 | fixed attn + task emb |
| Visual Sudoku | 256×256 | 256 | pixel | conv (Sobel+ID) |

Parameter counts: ~10k for smallest maze model, ~3.5M for ARC model.

## Training recipe (critical regularizers)

Three classical NCA ingredients are load-bearing for out-of-distribution generalization:

1. **Sample replay (pool).** Maintain a buffer of intermediate states. Each batch mixes fresh seeds and replayed states (ratio \(r_{\text{seed}}\)). Unroll \(N\) steps, backprop through a chunk \(N_{\text{chunk}}\), write the post-rollout state back. Same pool trick as Growing NCA; required for stable long-horizon behavior.
2. **Asynchronous updates.** \(p_{\text{fire}} < 1\) (commonly 0.8). On Maze-OOD the authors also lower \(p_{\text{fire}}\) when a cell is already confident (adaptive compute).
3. **Stochastic perturbations during training.** Gaussian noise on state, random damage (zero masks), and occasional target swaps. Stochasticity remains useful at test time (diverse rollouts).

**Losses.**

- Maze, Sudoku, Visual Sudoku: MSE against target token embeddings, either all steps or last step
- ARC: cross-entropy, typically on a final window, after a pretrain + per-task test-time training stage

Optimizer: AdamW with cosine decay. Step budgets roughly: Maze-OOD 5k, Maze-Hard 20k, Sudoku-OOD 150k, Sudoku-Extreme 200k, ARC pretrain 650k + 10k TTT per task, Visual Sudoku 93k.

ARC additionally uses a learned step embedding added to hidden state; at test time this becomes a local per-cell clock that increments only when the cell fires.

## Test-time scaling (the main systems contribution)

Three orthogonal axes, no weight change required for the first two:

- **Space.** Tile a larger grid. A model trained on 9×9 mazes solves 201×201 (and is reported to handle grids ~500× larger in area).
- **Time.** Increase rollout depth \(D\) (e.g. 13 000 steps for 201×201 mazes).
- **Parallel trials.** \(K\) stochastic rollouts. Select by max board confidence (maze/Sudoku) or majority vote (ARC, Pass@M).

**Niche-capped diversity pruning.** At checkpoints, cluster trajectories by their current predicted board ("niches"). Cap each niche (reported \(n_{\text{cap}}=3\)), keep highest-confidence members, and drop the rest. This cuts redundant search and improves the accuracy–compute Pareto front; secondary coverage cites Sudoku-Extreme wall-clock dropping from ~18.4 h to ~4.6 h on H100s with no accuracy loss. Noise is applied mainly in the first 25% of the rollout.

**Self-repair / adaptive compute.** Because updates are local and residual, damaged or noisy regions can be rewritten by neighbors. Firing only low-confidence cells reduces total updates by roughly half in damage-recovery experiments.

## Reported results (use as regression targets)

- Maze-OOD: 100% at 201×201 (D=13 000, K=1) vs a 74% DeepThink baseline; model is much smaller.
- Maze-Hard: 94.7% valid paths under BFS check; 89.2% conf@128.
- Sudoku-OOD: 98.5% conf@2048.
- Sudoku-Extreme: 92.7% conf@512.
- ARC-AGI-1: 60.3% Pass@64 (K=3264); 63.0% with a 3-model ensemble.
- Visual Sudoku (end-to-end pixels → solved board): 87.8% easy (in-distribution), 18.9% hard (OOD).

These numbers come from the paper's experimental appendix as summarized from the HTML; reimplementations should treat them as targets, not guarantees.

## Prior and related work

**Foundational NCA**

- Mordvintsev, Randazzo, Niklasson, Levin. Growing Neural Cellular Automata. Distill, 2020. https://distill.pub/2020/growing-ca/  
  Interactive article + Colab. Perception = fixed Sobel/identity filters; update = small MLP; pool + damage for regeneration. Niklasson is a co-author of the 2026 reasoning paper.
- Official-style code lineage: https://github.com/google-research/self-organising-systems
- Community PyTorch reproduction: https://github.com/chenmingxiang110/Growing-Neural-Cellular-Automata
- Niklasson, Mordvintsev, Randazzo. Self-Organising Textures, 2021 (same repo family).
- Randazzo, Mordvintsev et al. Growing Steerable Neural Cellular Automata, 2023. https://arxiv.org/abs/2302.10197

**Pathfinding**

- Earle, Yildiz, Togelius, Hegde. Pathfinding Neural Cellular Automata, 2023. https://arxiv.org/abs/2301.06820  
  Hand-coded and learned BFS/DFS-style NCAs; adversarial maze mutation for length generalization. Direct precursor cited by Etcheverry et al.

**ARC with NCAs**

- Guichard, Reimers, Kvalsund, Lepperød, Nichele. ARC-NCA: Towards Developmental Solutions to the Abstraction and Reasoning Corpus, 2025. https://arxiv.org/abs/2505.08778  
  Code: https://github.com/etimush/ARC_NCA  
  One NCA per task; ~12.9% on a 262-task fixed-size subset. EngramNCA adds a hidden memory / regulation split. The 2026 paper cites this as the prior ARC result and moves to a shared multi-task NCA plus test-time scaling.
- Xu, Miikkulainen. Neural Cellular Automata for ARC-AGI, 2025. https://arxiv.org/abs/2506.15746

**Surveys and indexes**

- Awesome NCA list: https://github.com/MECLabTUDA/awesome-nca
- Spitzner et al. A New Kind of Network? Review and Reference Implementation of Neural Cellular Automata (NCAtorch). https://arxiv.org/abs/2604.24990 — https://github.com/mspitzna/NCAtorch
- Lemke et al. Applications of Neural Cellular Automata: State of the Art…, 2026. https://arxiv.org/abs/2609.24595 (mostly medical imaging; useful for architecture variants)

**Baselines the paper compares against (not NCA)**

- Schwarzschild et al. 2021 recurrent nets for easy-to-hard maze generalization
- Bansal et al. DeepThink (recurrent algorithm synthesis)
- Miyato et al. 2024 AKOrN (oscillatory neurons on Sudoku)
- Wang / Jolicoeur-Martineau hierarchical and tiny recursive models (HRM, TRM) on Sudoku and ARC
- Chollet. On the Measure of Intelligence, 2019. https://arxiv.org/abs/1911.01547 (ARC definition)

**Biological / ALife framing**

- Nakagaki et al. slime-mold maze solving (cited as the wave-and-backtrack analogy)
- Levin morphogenesis program (co-author of Growing NCA)
- Etcheverry thesis and Reinke, Etcheverry, Oudeyer 2019 on intrinsically motivated discovery of self-organized patterns (author continuity; diversity search is flagged as future work)

## Implementation checklist for a frontier prototype

1. Start from a Growing NCA cell (state channels, 3×3 perception, residual MLP, stochastic fire mask, sample-replay pool). The Distill Colabs and `self-organising-systems` repo are the shortest path.
2. Replace RGB growth loss with token-embedding MSE or CE. Keep input channels frozen.
3. Add group normalization on hidden channels before attempting Sudoku or ARC; long rollouts diverge without it.
4. Train on small grids only. Verify spatial generalization by tiling before investing in larger models.
5. Log per-cell confidence and firing rate. Adaptive \(p_{\text{fire}}\) and damage recovery are free once confidence exists.
6. Implement K stochastic rollouts + niche pruning before scaling model size. Diversity pruning is where most of the inference efficiency comes from.
7. For ARC, condition on a task embedding and run a short per-task adaptation (TTT) stage; the paper's 60% Pass@64 uses both pretraining and TTT.
8. Pixel-space variant: encode the image with fixed Sobel + identity, keep a large hidden state, decode by reading output channels. Expect a large ID/OOD gap (87.8% vs 18.9% in the paper).

## Open extensions explicitly suggested or left open

- Replace random multi-trial search with curiosity-driven or quality-diversity exploration of NCA attractors (Etcheverry 2023; Reinke et al. 2019).
- Active rather than Bernoulli firing policies.
- Hybrid local NCA + sparse long-range links when pure locality saturates.
- Transfer of the same cell rule across maze, Sudoku, and ARC without task-specific channel layouts.
- Stronger pixel-space OOD reasoning (the Visual Sudoku hard split is still weak).

## Minimal citation block

```
@article{etcheverry2026reasoning,
  title={Reasoning with Neural Cellular Automata},
  author={Etcheverry, Mayalen and Miotti, Pietro and Sirbu, Aidan and Schürholt, Konstantin and Drozdova, Mariia and Ghosh, Arna and Agüera y Arcas, Blaise and Manyika, James and Richards, Blake and Niklasson, Eyvind},
  journal={arXiv:2609.36126},
  year={2026},
  url={https://arxiv.org/abs/2609.36126}
}
```

Related anchors: Mordvintsev et al. 2020 (https://distill.pub/2020/growing-ca/), Earle et al. 2023 (https://arxiv.org/abs/2301.06820), Guichard et al. 2025 (https://arxiv.org/abs/2505.08778, https://github.com/etimush/ARC_NCA).

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
