---
---
title: KLPO
created: 2026-09-21
updated: 2026-09-21
type: entity
tags: [method, rl, critic-free, tiny-lm]
sources: [raw/articles/klpo-littlecurriculum-6m-reasoning.md]
confidence: high
state: draft
---

# KLPO

KL-Regularized Policy Optimization (Zhang et al., September 2026). Critic-free, single-rollout, off-policy RL for LLM fine-tuning.

## Core design

- **No value net** — avoids the parameter/budget cost of a critic, critical at 6M scale.
- **Single rollout per prompt** — one complete response, not 8–16 sibling completions like GRPO.
- **Off-policy** — uses historical sampler *q* as first-class citizen, not same-prompt groups.
- **Token regression + Monte Carlo KL (MC-KL)** — default loss route. Token draws at visited prefixes estimate the sampler-conditioned score mean.

## Loss formula

*h_u = R - \beta \ell_u, \qquad \ell_u = \log p(a_u)-\log q(a_u)*

*- \sum_u h_u [\nabla\log p(a_u)-\frac{1}{M}\sum_{j=1}^{M}\nabla\log p(v_{u,j})]*

*M* = token draws per prefix (not full rollouts). Token MC-KL works at *M*=1; sequence regression needs *M* >= 2. Default *\beta* = 0.1.

## Why KLPO for 6M

| Constraint at 6M | GRPO pain | KLPO fit |
|---|---|---|
| Inference is the budget | 8–16 siblings per prompt | 1 rollout + cheap token samples |
| No spare params for a critic | Value net is noisy and expensive | No critic |
| Short traces, terminal answers | Group std is high on sparse rewards | Terminal *R* + [[score-centering|score centering]] |

## 6M defaults (medium confidence)

- route = token, estimator = mc, *M* = 8–16 (not 128)
- *\beta* = 0.1
- snapshot *q* every 50–200 steps

## Caveat

GPU paper-scale benchmarks not validated. Fixed-record reuse is a surrogate. Treat hyperparameters as starting points.

## References

- https://yifanzhang-pro.github.io/KLPO/
- https://yifanzhang-pro.github.io/KLPO/KLPO.pdf
- https://github.com/yifanzhang-pro/KLPO
- https://github.com/yifanzhang-pro/labs-molt/tree/feat/klpo-all-kl

## Related

- [[elicitation-playbook]] — the 4-stage pipeline KLPO is Stage 3
- [[think-prune-train]] — the TPT loop KLPO comes after
- [[grpo-training]] — what KLPO replaces at tiny scale
- [[likely-path-worked-math-then-tpt]] — Phase A on FineMath-4+ before TPT
- [[klpo-littlecurriculum-6m-reasoning]] — 6M recipe: pretrain → SFT → KLPO
