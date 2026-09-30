---
title: KLPO vs GRPO vs FlashREINFORCE
created: 2026-09-21
updated: 2026-09-30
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
