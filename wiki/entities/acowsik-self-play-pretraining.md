---
title: Self-Play Pretraining Reproduction (acowsik)
created: 2026-09-25
updated: 2026-12-27
type: entity
tags: [open-source, tiny-models, reproduction, evaluation]
sources: [raw/articles/self-play-pretraining-zero-data.md]
confidence: high
state: draft
---

# Self-Play Pretraining Reproduction (acowsik)

**Repo:** https://github.com/acowsik/self_play_pretraining (cloned at 2026-09-25)

Figure/table reproduction code for the [[self-play-pretraining]] paper. Designed to run offline without GPU, enabling verification of the paper's scaling claims.

## Repository Structure

| Directory | Purpose |
|---|---|
| `figures/figure1/` | Main scaling results — power-law fits, Pareto frontiers |
| `figures/figure2/` | Multi-modality comparison (self-play vs uniform prior vs PCFG) |
| `figures/figure4/` | ICL comparison — self-play vs baselines on ICL tasks |
| `figures/figure5/` | SUM task behavior analysis (5-category classification, entropy) |
| `figures/figure8/` | DCLM text microscope |
| `figures/figure9/` | CIFAR-10 HWC microscope |
| `figures/figure10/` | Beethoven fifth microscope |
| `tables/table1/` | Prior analysis — Poisson CI for sequence discovery |
| `tables/table2/` | Table generation and scaling analysis |
| `tables/table5/` | Additional table data |
| `datasets/` | Evaluation corpus baking infrastructure |

## Key Implementation Details

- **Scaling analysis**: `scaling_analysis.py` — shared module for power-law fits (2-parameter `loss = A × C^(-alpha)` and 3-parameter `loss = floor + A × C^(-alpha)`), Pareto envelope construction, Huber + Nelder-Mead robust fitting
- **Sequence detection**: `detect.py` — mod-256 classifier for arithmetic, quadratic, cubic, Fibonacci, geometric sequences (KMP period detection, min period ≥30)
- **ICL harness**: `figures/figure5/README.md` — 12 task families, 7 runner scripts, results in `icl_all_data.json`
- **SUM behavior**: `make_sum_behavior.py` — 1024 trials × 12 context lengths, seed 23, 4-seed probability ensemble at round 2816
- **Evaluation corpus baking**: 20+ prepare scripts, context-stamped output, atomic writes with validation

## Model Specs (from codebase)

- 6 architecture rungs: 99k → 24M parameters
- 4096-token context, 1536 program pool per round
- 1024 programs/round (self-play), uniform prior comparison
- Checkpoints every 256 rounds at self-play round 2816

## See Also

-  — the paper this reproduces
- nourya-cohen-solomonoff-paper — released checkpoints
- [[kaplan-hoffmann-scaling]] — scaling law comparison
- [[in-context-learning]] — ICL emergence

<!-- merged from concepts/acowsik-self-play-pretraining.md (archived 2026-12-27) -->

## What It Is

Two randomly initialized transformers (generator + learner) co-evolve through an iterative loop:

1. **Generator** proposes short programs in a Brainfuck-like language
2. **Learner** trains by standard next-token prediction on the resulting byte strings
3. **Generator** is updated with RL using a "gradient-overlap" reward that prefers programs pushing the learner along its current learning trajectory
4. Training proceeds in interleaved rounds: sample → execute → update learner → compute rewards → update generator

## Key Innovation

The generator is **adaptive and learner-aware**, unlike prior work that used fixed random programs. The reward function is the absolute value of the AdamW-preconditioned inner product between the gradient of the learner's loss and the learner's recent parameter movement. A KL penalty toward a uniform (Solomonoff-like) prior keeps the generator from collapsing.

## Resources

- Paper: https://arxiv.org/abs/2609.30063
- Code: https://github.com/acowsik/self_play_pretraining
- Checkpoints: https://huggingface.co/nourya-cohen/solomonoff-paper

## Related Concepts

- [Self-Play Pretraining](self-play-pretraining.md) — the broader concept
- [Nourya Cohen Solomonoff Paper](nourya-cohen-solomonoff-paper.md) — the paper entity
- [In-Context Learning](in-context-learning.md) — emergent capability
