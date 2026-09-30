---
title: LittleCurriculum
created: 2026-09-21
updated: 2026-09-30
type: entity
tags: [dataset, pretrain, k5]
sources:
  - raw/notes/message3.txt
  - raw/articles/littlecurriculum-hf-card.md
  - raw/papers/littlelearner-2608.13545.md
state: draft
---

# LittleCurriculum

**Summary:** K-5 filtered pretraining corpus. ~88B tokens, ~244,297,194 documents, 178 GB parquet. Schema `{id, text}`. License ODC-By 1.0. Derived from FineWeb-Edu via five filters (AoA/word-frequency, fastText grade, ModernBERT grade, symbolic math, beyond-K-5 vocab). Topic is not curated; everyday subjects appear if written at K-5 level.

**Use for 6M:** Do not stream all 88B tokens. Build a short slice (80-800 tokens/doc, K-2 heavy, 0.5-2B tokens seen). See [[6m-klpo-littlecurriculum-playbook]].

**Refs:**
- https://huggingface.co/datasets/littlelearner/LittleCurriculum
- https://arxiv.org/abs/2608.13545
- https://github.com/littlelearner-ll/littlecurriculum-filter
- https://huggingface.co/datasets/HuggingFaceFW/fineweb-edu-score-2

---

## See Also

- [[littlecurriculum-chat]] — Synthetic K-5 dialogues from Gemini 2.5 Flash
- [[littlelearner]] — Qwen3-dense models trained on LittleCurriculum
- [[k5-knowledge-boundary]] — K-5 knowledge boundary concept
- [[6m-klpo-littlecurriculum-playbook]] — 6M KLPO LittleCurriculum playbook
