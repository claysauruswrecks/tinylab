---
title: KLPO vs GRPO vs FlashREINFORCE
ingested: 2026-09-30
status: concept
state: current
sources: []
---
---
# KLPO vs GRPO vs FlashREINFORCE

A comparison of three critic-free, single-rollout RL methods for tiny models, where GRPO groups are too expensive and KLPO's token-level approach is more suitable.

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

## See Also

- [[architecture-search-methodology]]
- [[klpo-littlecurriculum-6m-reasoning]]
- [[littlecurriculum-chat]]
