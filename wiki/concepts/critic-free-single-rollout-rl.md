---
title: Critic-free single-rollout RL
created: 2026-09-21
updated: 2026-09-21
type: concept
tags: [rl, tiny-lm, klpo]
sources: [raw/articles/klpo-littlecurriculum-6m-reasoning.md]
confidence: high
state: draft
---

# Critic-free single-rollout RL

At 6M, a value net is noise and GRPO's 8–16 siblings waste decode budget. [[klpo]] spends FLOPs on more distinct prompts plus cheap prefix token samples.

## Why single-rollout?

| Constraint at 6M | GRPO pain | KLPO fit |
|---|---|---|
| Inference is the budget | 8–16 siblings per prompt | 1 rollout + cheap token samples |
| No spare params for a critic | Value net is noisy and expensive | No critic |
| Short traces, terminal answers | Group std is high on sparse rewards | Terminal *R* + [[score-centering|score centering]] |

## Sibling method

FlashREINFORCE (batch-mean baseline, still one rollout). See https://yifanzhang-pro.github.io/FlashREINFORCE.

## See Also

-  — the critic-free RL method
- [[mc-kl]] — the KL estimator used in KLPO
- [[think-prune-train]] — TPT comes before RL in the pipeline
- [[grpo-training]] — what 6M cannot afford
