---
---
title: greg/tiny-moe-reasoning
created: 2026-09-07
updated: 2026-09-07
type: entity
tags: [open-source, moe, tiny-models, training]
sources: [raw/articles/outrageously-small-amx-lm-wiki-brief.md]
confidence: medium
state: draft
---

# greg/tiny-moe-reasoning

## Overview
Referenced source path in the training config of [[amx-reasoning-v1-instruct]] as `tinylab.model.torch_model`. Treated as possibly private — not publicly confirmed available. The training code that *does* ship is the `tinylab/` tree inside the HF repo `gdiamos/amx-reasoning-v1-instruct`.

## Relation to Instruct Checkpoint
This repo is cited as the path for the model code, but the instruct checkpoint on Hugging Face ships its own `tinylab/` tree. The pretrain MoE experiments (block-routed, E=128) may originate from code here, though access is uncertain.

## Note for Agents
If reproducing the MoE pretrain (E=128, ~3.65M active), the training code is in `tinylab/` within the HF repo. The `config.json` leftover knobs (`n_experts=0`, `route_block=1024`, `grow_by=0.6`) suggest the trainer supports MoE even when this checkpoint does not use it.

## Related
- [[block-routed-moe]] — the MoE variant used in pretrain experiments
- [[m2r-architecture]] — the model family
-  — the shipped instruct checkpoint (dense, no MoE)
- [[littlelearner-project]] — the LittleLearner companion experiment
- [[diamos-vs-littlelearner|Diamos Tiny Net vs LittleLearner]] — side-by-side comparison with LittleLearner
