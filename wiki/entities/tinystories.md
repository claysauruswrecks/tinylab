---
title: TinyStories
created: 2026-09-21
updated: 2026-09-30
type: entity
tags: [dataset, tiny-lm]
sources:
  - raw/notes/message3.txt
  - raw/papers/tinystories-2305.07759.md
state: draft
---

# TinyStories

**Summary:** Prior that sub-10M (even ~2.5M) decoders can produce fluent English and limited reasoning when data is short and child-level. Optional 10-20% mix if the 6M pretraining grammar is unstable.

**Use for 6M:** Optional 10-20% pretrain mix. Do not use as primary data — LittleCurriculum is the main pretrain corpus.

**Refs:**
- https://arxiv.org/abs/2305.07759

---

## See Also

- [[littlecurriculum]] — K-5 filtered pretraining corpus
- [[tiny-lm-reasoning]] — Tiny LM reasoning concept
- [[6m-klpo-littlecurriculum-playbook]] — 6M KLPO LittleCurriculum playbook
