---
title: GSM8K
created: 2026-09-21
updated: 2026-09-30
type: entity
tags: [dataset, reward]
sources:
  - raw/notes/message3.txt
state: draft
---

# GSM8K

**Summary:** Grade school math dataset. Use only problems that pass `filter_k5.py`. LittleLearner used filtered GSM8K inside GRPO, not the raw set. Raw GSM8K is a Beyond-K-5 leakage eval.

**Use for 6M:** Only the K-5 filtered subset. The full set contains problems beyond K-5 grade level.

**Refs:**
- https://huggingface.co/datasets/openai/gsm8k

---

## See Also

- [[littlecurriculum]] — K-5 filtered pretraining corpus
- [[6m-klpo-littlecurriculum-playbook]] — 6M KLPO LittleCurriculum playbook
- [[k5-knowledge-boundary]] — K-5 knowledge boundary concept
