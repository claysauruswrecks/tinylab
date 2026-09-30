---
title: K-5 Knowledge Boundary
created: 2026-09-21
updated: 2026-09-30
type: concept
tags: [k5, knowledge-boundary, pretraining]
sources:
  - raw/notes/message3.txt
state: draft
---

# K-5 Knowledge Boundary

The capability ceiling is set by pretraining exposure, not by the RL algorithm.

Keep tokenizer, SFT traces, and RL prompts inside the same filter. A custom small vocab trained only on the 6M slice is the 6M analogue of LittleLearner's 64k K-5 tokenizer.

---

## See Also

- [[littlecurriculum]] — K-5 filtered pretraining corpus (~88B tokens)
- [[elicitation-vs-acquisition]] — Can a model learn reasoning from answers alone?
- [[6m-klpo-littlecurriculum-playbook]] — 6M KLPO LittleCurriculum playbook
