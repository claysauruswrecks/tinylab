---
---
title: In-Context Learning (ICL)
created: 2026-09-07
updated: 2026-09-07
type: concept
tags: [cpu-native, tiny-models, reasoning]
sources: [raw/articles/littlelearner-bounded-pretrain-wiki-brief.md]
confidence: high
state: draft
---

# In-Context Learning (ICL)

## Result on LittleLearner (5B, MathCAMPS)
- Zero-shot ~34.0% in-scope
- Natural-prose few-shot CoT ~36.8% in-scope
- Beyond-K-5: **no gain**
- "Explanations" and Q&A shots **hurt**

## Limitation
ICL is weaker at 5B than at frontier scale. A 30B+ LittleLearner is an obvious follow-up before declaring ICL dead.

## ICL Without Natural Data
[[self-play-pretraining]] (Sept 2026) shows that randomly initialized transformers, trained purely on synthetic programs from a universal Turing machine with zero natural data, spontaneously develop ICL. Evaluated at round 2816 (24M, 4-seed ensemble) across 12 context lengths (m = 0–512):

- **Solved**: reverse-string, stack, associative-recall, sum (mod 256), max, min, mean, first, last, index, shift — near-perfect accuracy at sufficient m.
- **SUM task behavior**: learners progress from outputting preferred bytes {0, 255, 1, 16} (pre-demonstration bias) → low-nibble matching → full correctness, with context-byte guessing as intermediate fallback.
- **Baselines fail**: fixed-prior and PCCG pretraining scale more slowly and do not produce reliable ICL.

This is the strongest evidence yet that ICL emerges from computable regularities alone, not from exposure to natural language.

## Connection to Elicitation vs Acquisition
ICL is the purest form of "elicitation without post-training." If ICL fails to cross the boundary, the missing primitive is not just absent from SFT/RL — it is absent from the base representation entirely.

## See Also
- [[elicitation-vs-acquisition]] — the central finding
- [[grpo-training]] — the other failed post-training intervention
- [[littlelearner-project]] — where this was tested
- [[induction-heads]] — the mechanism for ICL in transformers
