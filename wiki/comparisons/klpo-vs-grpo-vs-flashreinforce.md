---
title: KLPO vs GRPO vs FlashREINFORCE
created: 2026-09-21
updated: 2026-12-27
type: comparison
tags: [rl, comparison, klpo, grpo, flashreinforce]
sources:
  - raw/notes/message3.txt
state: draft
---

# KLPO vs GRPO vs FlashREINFORCE

| | GRPO (LittleLearner) | FlashREINFORCE | KLPO default |
|---|---|---|---|
| Rollouts/prompt | 8-16 group | 1 | 1 |
| Critic | no | no | no |
| Baseline | group mean/std | batch mean | score centering + MC-KL |
| Off-policy | weak | IS + trust region | historical q, no IS multiplier |
| Extra compute | sibling completions | none | M token draws/prefix |
| 6M v1 | no | ablation | yes |

**Refs:**
- https://yifanzhang-pro.github.io/FlashREINFORCE
- https://github.com/yifanzhang-pro/FlashREINFORCE

---

## See Also

- [[klpo]] — KLPO: critic-free RL with KL penalties for stable training
- [[critic-free-single-rollout-rl]] — Critic-free single-rollout RL methods

<!-- merged from concepts/klpo-vs-grpo-vs-flashreinforce.md (archived 2026-12-27) -->

## Comparison Table

| Aspect | GRPO | KLPO | FlashREINFORCE |
|---|---|---|---|
| Rollouts per prompt | 8–16 | 1 | 1 |
| Critic | Optional (noisy) | None | None |
| Baseline | Group mean | MC-KL token draws | Batch-mean |
| Compute cost | High (16x decode) | Low (1 rollout + M token samples) | Low |
| Off-policy | No (groups co-sampled) | Yes (historical sampler q) | No |
| Best for | Larger models with inference budget | Tiny models (6M–100M) | Simple baselines |

## Why KLPO Wins for 6M

- **Inference is the budget:** GRPO needs 8–16 siblings per prompt; KLPO needs 1 rollout + cheap token samples
- **No spare params for a critic:** Value nets are noisy and expensive at tiny scale
- **Short traces, terminal answers:** Group std is high on sparse 0/1 rewards; KLPO uses terminal R + score centering
- **Off-policy reuse:** GRPO groups must be co-sampled; KLPO treats historical sampler q as first-class

## Key Insight

At 6M parameters, spending FLOPs on **more distinct prompts** (KLPO) beats spending them on **more samples per prompt** (GRPO). The weak policy needs exposure to diverse problems, not redundant samples on the same ones.

## Resources

- KLPO: https://yifanzhang-pro.github.io/KLPO/
- FlashREINFORCE: https://yifanzhang-pro.github.io/FlashREINFORCE
- Related: [Critic-Free Single-Rollout RL](critic-free-single-rollout-rl.md)
