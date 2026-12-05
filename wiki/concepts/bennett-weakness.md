---
---
title: Bennett Weakness
created: 2026-10-06
updated: 2026-10-06
type: concept
tags: [generalization, inductive-bias, complexity, hypothesis-selection, weakness, simplicity, Solomonoff]
sources: [raw/articles/zero-data-universal-self-play-pretraining.md]
confidence: medium
state: draft
---

# Bennett Weakness

Michael Timothy Bennett argues that generalisation is driven by **weakness** — the size of the set of future observations still compatible with a hypothesis — not by **simplicity** or **description length**. This reframes the inductive bias question in universal pretraining: the search objective should maximise optionality, not minimise program length.

## Core Claims

### 1. The Optimal Choice of Hypothesis Is the Weakest, Not the Shortest (arXiv:2301.12987)

Generalisation is inferring from evidence set A a hypothesis that reconstructs a larger set B. Compression (minimum description length) is neither necessary nor sufficient to maximise the probability of generalisation.

**Weakness** — roughly the cardinality of extensions still compatible with what has been learned — is the better proxy. Under a uniform task distribution, no other proxy dominates weakness maximisation on all tasks while beating it on one. Binary-arithmetic experiments reported 1.1–5× higher generalisation rates for max-weakness versus min-description-length.

This is the origin of **Bennett's razor**: explanations should be no more specific than necessary.

### 2. Is Complexity an Illusion? (arXiv:2404.07227; AGI-24)

Simplicity is a property of form; generalisation is a property of function. Without an abstraction layer (an interpreter), all constraints can take equally simple forms, so complexity is subjective.

When forms are spatially extended and the vocabulary is finite, a goal-directed process that favours versatility (natural selection, engineering, RL that rewards future optionality) will tend to encode weak constraints as short forms. The observed correlation between simplicity and sample efficiency is then **confounding, not causation**.

Earlier experiments choosing weak constraints over simple forms reported 110–500% improvements in generalisation rate.

A comment paper (Simmons, arXiv:2411.08897) disputes whether correct policies exist for a simple multiclass task under the formalism. The debate is unresolved.

### 3. Are Flat Minima an Illusion? (arXiv:2605.05209, 2026)

Reparameterising ReLU nets can change Hessian trace by two orders of magnitude with identical predictions, so raw curvature is not a function-level cause.

A completion-based weakness score on frozen last-layer features predicts held-out accuracy better than Hessian trace or relative flatness in controlled cohorts.

## Relevance to UTM Self-Play

A generator rewarded only for "sequences the learner cannot yet predict" may hunt **hard** programs, which are often **strong** (highly specific) programs. A generator rewarded for sequences that enlarge the learner's set of compatible future completions would be hunting **weakness**.

Li et al. (2026) use a frontier / learning-progress reward, which is closer to curriculum than to explicit weakness maximisation. Whether those two objectives coincide in a UTM program space is an open experimental question.

This is the natural reading of why @sadasant cited Bennett against the 2026 self-play paper on X: the deeper question is **which objective should govern search in program space**, not merely that search is possible.

## Key Distinction: Weakness vs. Simplicity

| | Simplicity (MDL) | Weakness (Bennett) |
|---|---|---|
| **What it minimises** | Description length / program size | Specificity of the hypothesis |
| **What it maximises** | Compression ratio | Cardinality of compatible extensions |
| **Inductive bias** | Prefer short programs | Prefer low-overconstraint hypotheses |
| **Relation to generality** | Correlated (confounding) | Causal proxy (under uniform tasks) |
| **Risk** | Short programs can be brittle and narrow | Longer programs can generalise broadly |

## Sources

- Bennett. *The Optimal Choice of Hypothesis Is the Weakest, Not the Shortest*. arXiv:2301.12987. https://arxiv.org/abs/2301.12987
- Bennett. *Is Complexity an Illusion?* arXiv:2404.07227. https://arxiv.org/abs/2404.07227
- Bennett. *Are Flat Minima an Illusion?* arXiv:2605.05209 (2026). https://arxiv.org/abs/2605.05209
- Simmons. Comment on *Is Complexity an Illusion?*. arXiv:2411.08897. https://arxiv.org/abs/2411.08897
- X thread: @sadasant, 25 Sep 2026, https://x.com/sadasant/status/2103624519978000550

## See Also

- [[architecture-search-methodology]]
- [[yarn-rope-extension]]
- [[no-positional-encoding]]
