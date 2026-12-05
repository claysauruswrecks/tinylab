---
---
title: MC-KL
created: 2026-09-21
updated: 2026-09-21
type: concept
tags: [rl, method, klpo]
sources: [raw/articles/klpo-littlecurriculum-6m-reasoning.md]
confidence: high
state: draft
---

# MC-KL

Monte Carlo estimate of the sampler-conditioned score mean, used in KLPO as the KL estimator.

## Mechanics

Draw *v_j* ~ *q(.|prefix)* IID with replacement. Do not drop duplicate IDs. Do not reweight by *q*. Token MC-KL is unbiased in expectation even at *M*=1.

After the trainer adapts, refresh draws from the historical sampler; reusing fixed records is only a surrogate.

## Token vs. sequence route

- **Token MC-KL** — unbiased at *M*=1. Each prefix gets *M* token draws from *q*.
- **Sequence MC-KL** — needs *M* >= 2. Draws full sequences from historical sampler.

## 6M defaults (medium confidence)

- route = token
- estimator = mc
- *M* = 8–16 (not 128)
- *\beta* = 0.1
- snapshot *q* every 50–200 steps

## See Also

- [[klpo]] — where MC-KL is the default estimator
- [[critic-free-single-rollout-rl]] — why KLPO fits 6M
