---
title: AMX Reasoning V1 Instruct
ingested: 2026-09-30
status: entity
state: current
sources: []
---
---
# AMX Reasoning V1 Instruct

AMX Reasoning V1 Instruct is a reasoning-oriented instruction-tuned model from the [AMX paper](arXiv:1910.09362) by Gregory Diamos et al. It is the **external reference point** for the tinylab project — not part of tinylab itself.

See [[amx-paper]] for the boundary between the AMX paper and tinylab.

## Key Details

- **Model family:** AMX Reasoning V1
- **Type:** Instruct (instruction-tuned variant)
- **Scale:** Very small — the brief describes it as "outrageously small," consistent with the <100M parameter regime
- **Domain:** Structured reasoning, math, and instruction following
- **Relation to project:** Serves as a benchmark target and architectural reference for the TinyLab reasoning pipeline

## Position in the AMX Lineup

The AMX Reasoning V1 family includes both base and instruct variants. The instruct version is fine-tuned on instruction-response pairs to improve compliance with user prompts and structured output formats. It is one of several small models being studied for their reasoning capabilities relative to parameter count.

## Relevance to TinyLab

AMX Reasoning V1 Instruct is part of the competitive landscape for tiny-model reasoning. The TinyLab project studies whether small models (6M–100M params) can elicit reasoning behavior through careful data curation, training methodology, and post-training — and AMX serves as a comparable reference point.

## Resources

- Source material: [outrageously-small-amx-lm-wiki-brief.md](../raw/articles/outrageously-small-amx-lm-wiki-brief.md)

## See Also

- [[architecture-search-methodology]]
- [[no-positional-encoding]]
- [[yarn-rope-extension]]
