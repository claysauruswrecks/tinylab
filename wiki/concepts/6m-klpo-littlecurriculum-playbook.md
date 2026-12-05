---
title: 6M KLPO LittleCurriculum Playbook
ingested: 2026-09-30
status: concept
state: current
sources: []
---
---
# 6M KLPO LittleCurriculum Playbook

The 6M KLPO LittleCurriculum Playbook is an offline, implementable recipe for eliciting K–5 reasoning in a ~6M parameter model. It consolidates the KLPO methodology with the LittleCurriculum dataset into a concrete 4-week training plan.

## See Also
- [[architecture-search-methodology]]
- [[context-window-extension]]
- [[sliding-window-attention]]

For the full detailed recipe, see [[klpo-littlecurriculum-6m-reasoning|KLPO LittleCurriculum 6M Reasoning]], which contains:
- Architecture specifications (d_model=256, 8 layers, 512 context)
- 3-stage data plan (pretrain → SFT → KLPO)
- Reward function design
- Training hyperparameters
- Evaluation protocol
- Failure mode catalog

This entry serves as a quick-reference index to the full playbook.
