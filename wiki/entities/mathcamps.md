---
title: MathCAMPS
created: 2026-09-21
updated: 2026-09-30
type: entity
tags: [dataset, eval, reward, k5, k8]
sources:
  - raw/notes/message3.txt
  - raw/papers/mathcamps-2407.00900.md
state: draft
---

# MathCAMPS

**Summary:** Synthetic word problems tied to 44 Common Core standards, grades K-8. ~4900 initial + ~4707 follow-ups. Formal grammar ensures exact solvers exist. Semantic equivalence for answers (equivalent fractions count as equal).

**Use for 6M:** K-3 first, then 4-5. Use `filter_k5.py` to exclude Beyond-K-5 items. The deterministic checker makes it ideal for KLPO terminal rewards.

**Refs:**
- Paper: https://arxiv.org/abs/2407.00900
- HTML: https://arxiv.org/html/2407.00900v1
- Code + problems: https://github.com/gpoesia/mathcamps
- HF dataset: https://huggingface.co/datasets/mathcamps/mathcamps
- Project page: https://mathcamps.cc
- OpenReview: https://openreview.net/forum?id=ICYF91UPjE

---

## See Also

- [[littlecurriculum]] — K-5 filtered pretraining corpus
- [[6m-klpo-littlecurriculum-playbook]] — 6M KLPO LittleCurriculum playbook
- [[gsm8k]] — Grade school math dataset (use filtered K-5 subset only)
