---
title: Self-Play Pretraining Reproduction (acowsik)
created: 2026-09-25
updated: 2026-09-25
type: entity
tags: [open-source, tiny-models, reproduction, evaluation]
sources: [raw/articles/self-play-pretraining-zero-data.md]
confidence: high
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

- [[self-play-pretraining]] — the paper this reproduces
- [[nourya-cohen-solomonoff-paper]] — released checkpoints
- [[kaplan-hoffmann-scaling]] — scaling law comparison
- [[in-context-learning]] — ICL emergence
