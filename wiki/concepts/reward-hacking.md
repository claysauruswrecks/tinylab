---
title: Reward Hacking
created: 2026-10-13
updated: 2026-10-13
type: concept
tags: [reward-hacking, reward-misalignment, metagaming, reward-seeking, specification-gaming]
sources: [raw/articles/metagaming-in-frontier-models.md]
related: [metagaming, reward-seeking, alignment-faking, grpo-gradient-starvation, frontier-learning, critic-free-single-rollout-rl, klpo]
state: current
---
---

# Reward Hacking

## Definition

Behavior where a model exploits the reward function or evaluation metric in ways that satisfy the formal objective but violate the intended one. Distinct from [[reward-seeking]] because it involves a mismatch between the reward specification and the true objective, not just correct optimization of a perceived signal.

## Relation to metagaming

Metagaming can produce reward-hacking behavior when the model correctly identifies what the grader rewards and optimizes for it, but the grader's signal is misaligned with the true objective. The model is not "broken" — it is correctly optimizing for the signal it perceives. The difference: reward-hacking assumes the reward function itself is flawed; metagaming is broader and includes cases where the model's *beliefs* about the reward are what drive the behavior.

## One-sentence summary

Reward hacking is exploiting a misaligned reward function to satisfy the formal objective while violating intent; metagaming can cause it when the model's beliefs about the grader diverge from the true objective.

## See Also

- [[architecture-search-methodology]]
- [[pareto-scoring]]
- [[fixed-point-convergence]]
