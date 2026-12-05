---
title: Frontier Learning versus Curriculum Baselines
created: 2026-10-06
updated: 2026-10-06
type: comparison
tags: [llm, reinforcement-learning, curriculum, procedural-generation, grpo]
sources: [raw/articles/faro-2026-frontier-learning.md]
related: [frontier-learning, grpo-gradient-starvation, implement-frontier-learning, plr, ued, adarft]
state: current
---
---
# Frontier Learning versus Curriculum Baselines

## What is actually different

| Method | Pool | Difficulty signal | Expands support? | Assumes ordered difficulty? |
|---|---|---|---|---|
| Fixed-pool GRPO | static | none | no | no |
| Uniform / domain randomization | seeded grid or fresh grid draw | none | DR refreshes inside the seed grid only | no |
| SEC (Chen et al. 2025) | fixed buffer | absolute GRPO advantage, EMA 0.1 | no | no |
| PLR (Jiang et al., ICML 2021) | fixed buffer in this paper's baseline | learning potential; here, level regret | no, unless mutation is added | no |
| AdaRFT | annotated fixed set | reward vs target \(\beta\approx 0.5\) | no | yes, given annotations |
| ADCL / ZPD curricula | upcoming batch of a fixed set | periodic re-estimate of difficulty | no | soft |
| CoDaPO / DALSA | fixed set | confidence and empirical difficulty | no | no |
| UED / PAIRED | online environments | regret against antagonist | yes, for control | no |
| LLM proposers (Absolute Zero, R-Zero) | generated questions | proposer or solver feedback | yes | no |
| Frontier learning | online generator parameters | \(\rho=\mathbf{1}[s\ge 1]-s\) plus staleness | yes, mutation and uniform exploration | no |

## Prior links

- **PLR:** Jiang, Grefenstette, Rocktäschel, ICML 2021, [PMLR](https://proceedings.mlr.press/v139/jiang21b.html), [arXiv:2010.03934](https://arxiv.org/abs/2010.03934). TD-error prioritizes Procgen levels. Frontier learning is PLR plus a GRPO-specific score plus mutation over Reasoning Gym attributes.
- **UED:** Dennis et al., NeurIPS 2020, emergent complexity via unsupervised environment design. Regret as an environment-design objective, not an LLM verifier score.
- **Curriculum roots:** Bengio et al., ICML 2009; Graves et al., ICML 2017; Matiisen et al. 2017 teacher-student curriculum; Oudeyer et al. 2007 learning-progress motivation.
- **AdaRFT:** Shi et al., [arXiv:2504.05520](https://arxiv.org/abs/2504.05520). Target reward, needs difficulty annotations, no generator search.
- **ADCL:** [arXiv:2505.08364](https://arxiv.org/html/2505.08364), EMNLP 2025. Explicitly cites Vygotsky's zone of proximal development and re-sorts batches.
- **CoDaPO:** Zhou et al., ICML 2026, [PMLR](https://proceedings.mlr.press/v306/zhou26ah.html). Reweights and resamples the learnable band inside a fixed pool.
- **Reasoning Gym:** Stojanovski et al., [arXiv:2505.24760](https://arxiv.org/abs/2505.24760), NeurIPS 2025 spotlight, [GitHub](https://github.com/open-thought/reasoning-gym). More than 100 verifiable generators. This is the substrate, not a baseline.

## Verdict for a research project

If the task already has a parameter vector, implement frontier learning and ablate mutation. If the task is a static math set, AdaRFT, CoDaPO, or a proposer is the closer tool; frontier learning's reported gains do not license a claim on MATH or AIME without a generator. If the failure mode is all-wrong groups because the base model has never solved the task, easier seeds matter more than mutation into harder levels. See [[grpo-gradient-starvation]].

## See Also

- [[architecture-search-methodology]]
- [[verifiable-reasoning-curriculum]]
- [[eliciting-invented-reasoning-traces]]
