---
title: GRPO Training
created: 2026-09-07
updated: 2026-09-07
type: concept
tags: [cpu-native, training, tiny-models]
sources: [raw/articles/littlelearner-bounded-pretrain-wiki-brief.md]
confidence: high
state: draft
---

# GRPO Training

## Overview
Group Relative Policy Optimization — the post-training RL method tested on [[littlelearner-project]]. Used on out-of-scope math to see if it could bridge the K-5 boundary.

## Result on LittleLearner
- Large in-scope K-5 lift
- No Beyond-K-5 recovery, even when GRPO includes out-of-scope problems
- Gap **widens**: post-training amplifies the side that already had the primitives

## Post-Train Token Budget
~46M SFT tokens (108k math CoT + 526k reading-comp, K-5-filtered) then GRPO on grade-stratified synthetic problems + filtered GSM8K. That is the standard 2025-26 recipe, not an exotic one.

## Implication
If someone claims "RL can create the primitive," they need a different recipe, not a rerun of this one. The standard suite was exhausted and failed to cross the boundary.

## See Also
- [[elicitation-vs-acquisition]] — the central finding
- [[in-context-learning]] — the other failed post-training intervention
- [[littlelearner-project]] — where this was tested
- [[talkie-1930]] — where RL/SFT *did* work (different setup)
