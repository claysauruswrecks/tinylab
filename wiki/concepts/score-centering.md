---
title: Score Centering
created: 2026-09-22
updated: 2026-09-22
type: concept
tags: [rl, training, tim, correction, off-policy]
sources: [raw/articles/score-centering-stabilizes-off-policy-rl.md]
confidence: medium
state: draft
---

# Score Centering

Score centering is an additive correction term that stabilizes RL training under training-inference mismatch (TIM) by canceling drift — a persistent bias between training and inference engines that accumulates with every step.[^1]

[^1]: [^1]: Marek & Ryabinin, "Score Centering Stabilizes Off-policy Reinforcement Learning" (Together AI, Sept 2026). https://arxiv.org/abs/2609.20807

## Why It Matters

RL is sensitive to TIM because the policy gradient update has a drift term equal to 0 if and only if training and sampling policies match. Most existing correction methods (TIS, CISPO, MIS, PPO, DAPO, GSPO, TOPR, DPPO) are all based on importance sampling — they clip or mask the importance ratio, which introduces bias. Score centering avoids this entirely: **no importance ratios, no masking, no clipping**.

## How It Works

The correction is **additive**, so it can be combined with importance sampling for further gains (they are orthogonal). Tested on models from 0.6B to 30B parameters, score centering alone matches or outperforms importance-sampling methods under heavy quantization, with the gap widening as mismatch severity increases.

## Key Properties

- **Additive** — composes with importance sampling
- **Unbiased** — no clipping/masking bias
- **Proven** — tested at 0.6B, 1.7B, and 30B scale
- **Hardware-agnostic** — works under quantization, staleness, and kernel mismatch

## Where It Fits

Score centering is relevant to any RL post-training recipe for LLMs. It appears in:
- KLPO's design philosophy (critic-free, single-rollout — score centering replaces group mean/std for reward centering)[^2]
- [[critic-free-single-rollout-rl]] — table mentions "Terminal R + score centering"
- [[klpo]] — the KLPO entity page references score centering in its constraint table

[^2]: [^2]: Note: KLPO predates this paper; the reference to "score centering" in KLPO's table likely refers to a similar additive correction concept or was added retroactively. Verify with KLPO authors.

## See Also

- [[training-inference-mismatch]] — the problem this solves
-  — critic-free RL method
- [[critic-free-single-rollout-rl]] — why single-rollout fits 6M
- [[grpo-training]] — what KLPO replaces
- [[mc-kl]] — Monte Carlo KL estimator used in KLPO
- [[think-prune-train]] — TPT loop, no RL required
- [[elicitation-methods]] — RL as an elicitation family
- [[data-curation-as-distillation]] — curation is the lever before RL
