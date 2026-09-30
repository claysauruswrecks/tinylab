---
title: LittleLearner
created: 2026-09-21
updated: 2026-09-30
type: entity
tags: [model-family, k5]
sources:
  - raw/notes/message3.txt
  - raw/papers/littlelearner-2608.13545.md
  - raw/articles/littlelearner-project-site.md
state: draft
---

# LittleLearner

**Summary:** Qwen3-dense models trained from scratch on [[littlecurriculum]] at 0.6B, 1.3B, 5B. Demonstrates that scale, SFT+GRPO, and ICL improve use of in-scope K-5 knowledge. They do not raise Beyond-K-5 capability.

Key findings:
- Post-training on MathCAMPS traces improves K-5 reasoning
- Beyond-K-5 knowledge remains at floor regardless of scale
- Elicitation works within the K-5 boundary but not beyond it

---

## See Also

- [[littlecurriculum]] — K-5 filtered pretraining corpus
- [[klpo]] — KLPO: critic-free RL with KL penalties
- [[6m-klpo-littlecurriculum-playbook]] — 6M KLPO LittleCurriculum playbook
- [[k5-knowledge-boundary]] — K-5 knowledge boundary concept
