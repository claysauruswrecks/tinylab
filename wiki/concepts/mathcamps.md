---
title: MathCAMPS Eval Suite
created: 2026-09-07
updated: 2026-09-07
type: concept
tags: [benchmark, cpu-native, tiny-models]
sources: [raw/articles/littlelearner-bounded-pretrain-wiki-brief.md]
confidence: high
---

# MathCAMPS Eval Suite

## Overview
Synthetic word problems from 44 Common Core standards, grades K-8. Created by Poesia et al. This is why the [[littlelearner-project]] paper can say "grade 8" instead of "hard math" — coverage is grade-stratified by Common Core standards.

## Usage
- Pass@k matters: curves flatten before 1024, so the Grade-8 miss is a **support problem**, not a decoding-budget problem
- RL cannot reinforce a trajectory the base never samples
- Non-monotonic internals: better at some 2-digit division than 1-digit; framing effects
- Human grade labels ≠ model learning order

## Limitation
Coverage is only ~19% of K-8 CC standards — another limitation to remember.

## See Also
- [[littlelearner-project]] — where this is the primary eval
- [[bounded-pretraining]] — why grade-stratified eval matters
- [[grpo-training]] — where Pass@k is the RL admission test
