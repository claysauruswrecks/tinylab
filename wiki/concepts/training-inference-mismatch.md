---
title: Training-Inference Mismatch (TIM)
created: 2026-09-22
updated: 2026-09-22
type: concept
tags: [rl, training, tim, drift]
sources: [raw/articles/score-centering-stabilizes-off-policy-rl.md]
confidence: high
contested: false
---

# Training-Inference Mismatch (TIM)

Training-inference mismatch (TIM) refers to small but cumulative differences between the training engine and the inference (sampler) engine during RL training of LLMs.[^1]

[^1]: Marek & Ryabinin, "Score Centering Stabilizes Off-policy Reinforcement Learning" (Together AI, Sept 2026). https://arxiv.org/abs/2609.20807

## The Problem

Policy gradient requires two separate forward passes:
1. **Sampler** generates rollouts (inference engine)
2. **Trainer** computes gradients on the rollouts (training engine)

In theory both represent the same model. In practice they produce different outputs. SFT is stable under severe mismatch (training on data from a completely different model, no importance sampling). RL is not.[^2]

[^2]: The difference: RL has negative advantages (group centering) and updates the sampler during training (staleness). SFT does not.

## What Causes TIM

| Source | Severity | Example |
|---|---|---|
| Different precisions | High | Trainer bf16, sampler FP8 |
| Independent codebases | High | Each with hard-to-detect bugs |
| Non-associativity of FP ops | Medium | `(0.5+0.5)+2 = 3` but `0.5+(0.5+2) = 2` in fp4 |
| Different kernel shapes | Medium | Autoregressive sampling vs. parallelized training |
| Update staleness | High | Asynchronous training → batch from different checkpoints |

## The Mechanism: Drift

The key finding: TIM instability is **caused by drift** — a persistent bias between training and inference engines that accumulates with every step — not by the mismatch itself.[^3]

[^3]: The drift term in the policy gradient update is equal to 0 if and only if training and sampling policies match.

## Solutions

| Method | Type | Biased? | Additive? |
|---|---|---|---|
| Score centering | Additive correction | No | N/A (is additive) |
| Importance sampling (TIS, MIS, PPO, DAPO, GSPO, TOPR, DPPO) | Importance ratio clipping/masking | Yes | No (multiplicative) |

Score centering composes with importance sampling (additive × multiplicative = combined gain).[^4]

[^4]: The composition outperforms pure importance sampling in staleness experiments.

## Where TIM Appears in the Wiki

TIM is referenced across 20+ wiki pages but was never defined as a standalone concept. Key pages:

- [[klpo]] — entity page
- [[grpo-training]] — GRPO training results
- [[fprm]] — Fixed-Point Reasoning Model
- [[sampled-softmax]] — training technique
- [[mc-kl]] — Monte Carlo KL estimator
- [[tiny-models-emergence]] — emergence of reasoning
- [[elicitation-vs-acquisition]] — elicitation vs. acquisition
- [[think-prune-train]] — TPT loop
- [[quiet-star]] — learnable thought tokens
- [[in-context-learning]] — ICL results
- [[talkie-1930]] — Talkie training
- [[data-curation-as-distillation]] — curation philosophy

## See Also

- [[score-centering]] — the correction method
- [[grpo-training]] — GRPO results (TIM appears in results)
- [[klpo]] — KLPO (uses score centering)
- [[elicitation-methods]] — RL as elicitation family
- [[data-curation-as-distillation]] — curation before RL
- [[critic-free-single-rollout-rl]] — why single-rollout fits 6M
