---
---
title: Elicitation vs Acquisition
created: 2026-09-07
updated: 2026-09-21
type: concept
tags: [tiny-models, cpu-native, data, reasoning, emergent-behavior, elicitation, rl]
sources: [raw/articles/littlelearner-bounded-pretrain-wiki-brief.md, raw/articles/elicitation-playbook-star-tpt-quiet-star.md]
confidence: high
state: draft
---

# Elicitation vs Acquisition

## Overview
The central claim from [[littlelearner-project]]: post-training (SFT, RL, ICL) **elicits** capabilities already supported by pretrain, but cannot **acquire** genuinely missing primitives.

## Jay Hack's Slogan
> "If you pretrain only on K-5 material, then RL on high-school problems, the model fails to generalize. ICL does not bridge the gap. Underlying 'thought algorithms' need to be present in pretraining; RL just shifts mass toward them."

## What the Paper Shows
- 5B Qwen3-dense trained on 88B tokens of K-5-filtered FineWeb-Edu becomes fluent with a measurable knowledge boundary
- Scaling 0.6B → 1.3B → 5B, few-shot CoT, SFT + GRPO all raise in-scope K-5 scores
- None meaningfully raise Beyond-K-5 reasoning. Grade-8 MathCAMPS stays near floor. Factual Beyond-K-5 Jeopardy science goes to ~0%.

## What It Does NOT Show
- That K-5 curricula are "fundamentally fucked up" (thread joke, not a result)
- That *no* post-training recipe can ever implant a missing primitive (they tried a standard suite, not an exhaustive search)
- That humans work the same way

## Design Rule for Agents
1. Name the primitive (induction, positional shift, two-digit add, algebraic manipulation, proof by contradiction, ...)
2. Verify it has support in pretrain (skill-sliced counts, not vibes)
3. Only then spend RL budget amplifying it
4. If step 2 fails, change the mix or add a tool, don't "GRPO harder"

## Connection to Diamos
| | Diamos AMX tiny net | LittleLearner |
|---|---|---|
| Question | If X is **in** the mix, how fast can the net learn it? | If X is **out** of the mix, can post-training create X? |
| Answer | Yes, by ~259M tokens | No, not via scale/ICL/RL |

## See Also
-  — the experiment
- [[bounded-pretraining]] — the methodology
- [[grpo-training]] — why RL fails here
- [[in-context-learning]] — why ICL fails here
- [[tiny-models-emergence]] — Diamos's companion finding
- [[data-curation-as-distillation]] — Diamos's data philosophy
|- [[talkie-1930]] — the contrastive control
|- [[elicitation-playbook]] — staged 4-step protocol for MathCAMPS
|- [[elicitation-methods]] — STaR, TPT, Quiet-STaR, outcome-RL families
|- [[klpo]] — critic-free RL for 6M models
|- [[think-prune-train]] — TPT loop, no RL required
|- [[quiet-star]] — learnable thought tokens
|- [[neural-thickets-randopt]] — "experts already dense around pretrained weights" is the elicitation thesis at frontier scale; Asilis null-model result is the caution (doc 19)
