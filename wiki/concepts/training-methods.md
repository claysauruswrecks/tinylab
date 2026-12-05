---
---
title: Training Methods — Suite 5
created: 2026-09-29
updated: 2026-09-29
type: concept
tags: [bench, training]
sources: [raw/articles/grid.py]
state: draft
---

# Training Methods — Suite 5

## Summary

Suite 5 tests five training methods from `tinylab/training/`: STaR, TPT (Think-Prune-Train), Quiet-STaR, GRPO, and CriticFree RL. Each is a different approach to improving reasoning capability.

## Methods

### StarTrainer (STaR)
Self-Teaching: generate traces from the model itself, then retrain on them.
- API: `star.generate_traces(problems, answers)` then `star.train_iteration()`

### TPTTrainer (Think-Prune-Train)
Generate traces, prune low-quality ones, then train on the pruned set.
- API: `tpt.generate_traces()` → `tpt.prune_traces()` → `tpt.train_iteration()`

### QuietStarTrainer (Quiet-STaR)
Generate traces only for uncertain predictions (low confidence). Reserves `<|think|>` tokens.
- API: `quiet.generate_traces_uncertain()` → `quiet.train_iteration()`

### GRPOTrainer
Group Relative Policy Optimization: generate multiple traces per problem, compute group-relative rewards.
- API: `grpo.train_step(problems, answers, steps, lr, device)`

### CriticFreeRLTrainer
REINFORCE without a critic model. Uses ScoreCenter for reward standardization.
- API: `sc = ScoreCenter()` → `cf.train_step()` with score_center=sc

## Running

Suite 5 runs automatically with `python -m tinylab.bench.grid`. Each method is tested in isolation — failures in one do not affect others.

## See Also

- [[grid-bench-overview]] — Suite 5 context within the full benchmark
- [[think-prune-train|Think–Prune–Train]] — TPT loop: sample, prune by gold match, SFT; no RL required
- [[quiet-star|Quiet-STaR]] — Learnable thought tokens; REINFORCE on thoughts that help next-token prediction
- [[grpo-training|GRPO Training]] — Large in-scope K-5 lift
- [[critic-free-single-rollout-rl|Critic-free Single-Rollout RL]] — Why 6M cannot afford GRPO groups
- [[klpo|KLPO]] — Critic-free, single-rollout RL for tiny models; token regression + MC-KL
