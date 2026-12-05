---
---
title: Data Curation as Distillation
created: 2026-09-07
updated: 2026-09-07
type: concept
tags: [data, distillation, curation, synthetic-data, dataset]
sources: [raw/articles/outrageously-small-amx-lm-wiki-brief.md]
confidence: high
state: draft
---

# Data Curation as Distillation

## Overview
The principle that at tiny model scale (3M active params), capability is determined by **whether the behavior is dense in the data mix**, not by architectural capacity. Data curation via large models is the primary lever for capability.

## Diamos's Framework
"Curation is the main lever, now feasible with Claude." "Every source in our mixture is a curated artifact built with large models. Training a model this small on them is distillation."

### The Methodology
Diamos fought Claude on approach:
1. Claude: "It's too small to learn X!"
2. Greg: "Does X appear in the dataset?"
3. Claude: "Yes."
4. Greg: "What if we isolate X, does it learn?"
5. Claude: "I can't believe it did."

**Working hypothesis:** isolate the skill in the data, measure emergence vs token budget, then mix.

## QA-Stage Mix (250M tokens)
| Source | Tokens | Share |
|---|---:|--- |
| `instruction.qa` | 220M | 88.0% |
| `instruction.task_add` | 4.75M | 1.9% |
| `instruction.code_reasoning` | 4.50M | 1.8% |
| `instruction.task_induct` | 4.50M | 1.8% |
| `instruction.task_shift` | 4.50M | 1.8% |
| `instruction.github_code` | 3.75M | 1.5% |
| `instruction.tulu_sft` | 2.50M | 1.0% |
| `instruction.instruct_sft` | 2.50M | 1.0% |
| `instruction.web` | 2.00M | 0.8% |
| `instruction.math` | 1.00M | 0.4% |

**Skill probes (`task_induct`, `task_shift`, `task_add`) are first-class mixture components, not eval-only.** That is how they got 93/90/47% on those behaviors at 259M tokens.

## Implication: Ablation Discipline
- Hold the mix fixed when you change architecture
- Hold architecture fixed when you change the mix
- Otherwise you will attribute Claude's curation to AMX

## Public Data Proxies
- NVIDIA Nemotron family: CC, Pretraining-SFT, Nano-2
- Tulu SFT, Diverse QA — all teacher artifacts
- You cannot replay his exact 4.91B slice; you *can* replay the idea: high-quality, LLM-rephrased, skill-tagged mix

## Related
- [[sampled-softmax]] — training technique used with this data
- [[tiny-models-emergence]] — what this data enables
- [[nemotron-datasets]] — public proxy for the pretrain mix
- [[likely-path-worked-math-then-tpt]] — Phase A uses curation-as-distillation (FineMath-4+ → MathCAMPS TPT)
