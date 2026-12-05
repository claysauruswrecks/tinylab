---
---
title: KLPO on LittleCurriculum for 6M reasoning
created: 2026-09-21
updated: 2026-09-21
type: entity
tags: [klpo, critic-free-rl, littlecurriculum, littlelearner, mathcamps, tiny-lm, k5-boundary, elicitation-not-acquisition]
sources: [raw/articles/klpo-littlecurriculum-6m-reasoning.md]
confidence: medium
state: draft
---

# KLPO on LittleCurriculum for 6M reasoning

**Status:** implementable recipe, not a paper result

## Core claim

KLPO can *elicit* short, checkable K–5 reasoning in a ~6M model if pretraining, SFT traces, and terminal rewards stay inside the same pedagogical boundary. It will not teach Grade-6+ skills the corpus never contained.

## 6M architecture

- vocab: 8k–16k BPE (trained on the 6M pretrain slice)
- *d_model* = 256, *n_layer* = 8, *n_head* = 8, FFN = 1024, context 512
- param budget: embeddings + 8 blocks ~ 5–8M

## Data plan

1. **Pretrain** on short K–2-heavy LittleCurriculum slice (0.5–2B tokens seen)
2. **SFT** on LittleCurriculum-Chat math + MathCAMPS-K traces
3. **KLPO** on verifiable K–2 pool, *M*=8, *\beta*=0.1
4. Add Grade 3–5; ablate *M* in {1,8,32}

## Reward

*R = 1[answer match] + 0.2 · 1[format ok] - 0.1 · 1[too long]*

## See Also

- [[klpo]] — the method
- [[littlecurriculum]] — the pretrain corpus
- [[mathcamps]] — the eval/reward dataset
- [[think-prune-train]] — the stage before RL
- [[critic-free-single-rollout-rl]] — why KLPO fits 6M
