---
title: LittleCurriculum-Chat
created: 2026-09-21
updated: 2026-09-30
type: entity
tags: [dataset, sft, k5]
sources:
  - raw/notes/message3.txt
  - raw/articles/littlecurriculum-chat-hf-card.md
state: draft
---

# LittleCurriculum-Chat

**Summary:** Synthetic K-5 dialogues from Gemini 2.5 Flash, filtered by the LittleCurriculum pipeline.

Configs: `math`, `factual_qa`, `explanation`, `definition`, `comprehension`. Drop comprehension items that need missing seed text.

**Use for 6M SFT:** Keep `math` + `factual_qa`/`explanation`/`definition`. Force schema: `User: {problem}` → `Assistant: Let's think step by step. {2-6 short sentences} Final answer: {canonical}`.

---

## See Also

- [[littlecurriculum]] — K-5 filtered pretraining corpus
- [[6m-klpo-littlecurriculum-playbook]] — 6M KLPO LittleCurriculum playbook
- [[mathcamps]] — MathCAMPS: K-8 word problems
