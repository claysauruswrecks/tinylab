---
title: Greg Tiny MoE Reasoning
ingested: 2026-09-30
status: entity
state: current
sources: []
---
---
# Greg Tiny MoE Reasoning

Greg Tiny MoE Reasoning refers to a tiny mixture-of-experts (MoE) reasoning model associated with Greg Dianos's work. It represents an approach to scaling reasoning capability in small models through sparse activation rather than dense parameter growth.

## Key Details

- **Architecture:** Mixture-of-Experts (MoE)
- **Scale:** Tiny — consistent with the <100M parameter regime studied by TinyLab
- **Focus:** Reasoning elicitation through sparse expert routing
- **Relation to project:** Discussed in the [outrageously-small AMX LM wiki brief](../raw/articles/outrageously-small-amx-lm-wiki-brief.md) as a comparison point for dense vs. sparse small-model reasoning

## MoE in Tiny Models

The MoE approach splits parameters into specialized "experts" and routes each input through only a subset. For tiny models, this can effectively increase capacity without proportional compute cost, since the active parameter count per token remains low. This is particularly relevant for reasoning tasks where different experts may specialize in different reasoning patterns (arithmetic, logic, code, etc.).

## Resources

- Source material: [outrageously-small-amx-lm-wiki-brief.md](../raw/articles/outrageously-small-amx-lm-wiki-brief.md)

## See Also

- [[architecture-search-methodology]]
- [[verifiable-reasoning-curriculum]]
- [[eliciting-invented-reasoning-traces]]
