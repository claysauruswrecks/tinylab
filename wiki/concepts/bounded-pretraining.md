---
---
title: Bounded Pretraining
created: 2026-09-07
updated: 2026-09-07
type: concept
tags: [data, dataset, curation, tiny-models, cpu-native]
sources: [raw/articles/littlelearner-bounded-pretrain-wiki-brief.md]
confidence: high
state: draft
---

# Bounded Pretraining

## Overview
The methodology of training a language model on a curriculum-aligned, knowledge-bounded corpus to create a clean sandbox for studying which capabilities can emerge from post-training alone.

## Two Variants
1. **Pedagogical bound** — LittleLearner: K-5 U.S. Common Core filter on FineWeb-Edu
2. **Temporal bound** — Talkie-1930: pre-1931 English cutoff

## Purpose
Modern web LMs confound three things:
1. Architecture / scale
2. Post-training (SFT, RL, ICL)
3. Unmeasured prior exposure to the test domain

You cannot tell whether GSM8K "emerged" or was *already in Common Crawl*. Bounded pretraining removes (3) by construction.

## Key Design Choices
- **Validation:** filter quality must be checked against independent grade-labeled corpora
- **Precision-first:** accept lower recall (65% of true K-5 discarded) for a clean boundary
- **Custom tokenizer:** trained on the bounded corpus so out-of-scope types are not privileged atoms
- **Cool-off / late mix:** 91% K-5 pretrain + 5% K-5-rewritten math + 2% K-5-rewritten instruction + 2% general instruction (so base is chat-evaluable without dumping high-school CoT into pretrain)

## Results
LittleLearner shows that even with 88B tokens, 5B params, and aggressive post-training, the K-5 boundary holds. Post-training raises in-scope performance but cannot create out-of-scope primitives.

## See Also
- [[littlecurriculum]] — the K-5 filter implementation
- [[littlelearner-project]] — the primary experiment
- [[talkie-1930]] — the temporal bound comparison
- [[elicitation-vs-acquisition]] — the central finding
- [[data-curation-as-distillation]] — Diamos's data philosophy (companion work)
