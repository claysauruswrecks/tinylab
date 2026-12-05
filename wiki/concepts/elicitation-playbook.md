---
title: Elicitation Playbook
ingested: 2026-09-30
status: concept
state: current
sources: []
---
---
# Elicitation Playbook

An elicitation playbook is a structured set of methods and recipes for drawing out specific capabilities (reasoning, planning, tool use, verification) from a model through training data design, prompt structure, and post-training — without necessarily increasing the model's base parameter count.

## Core Principle

Elicitation is distinct from acquisition: you can draw out capabilities the model partially learned during pretraining but never reliably expressed, without teaching entirely new knowledge. The [K5 Knowledge Boundary](k5-knowledge-boundary.md) concept illustrates this — LittleLearner showed that RL on K–5 math *elicits* K–5 reasoning but does not open the boundary to Grade-6+ content the corpus never contained.

## Key Methods

### Data-Centric Elicitation
- Carefully curated SFT traces with structured reasoning patterns (CoT, planning, verification)
- Grade-stratified datasets that match the model's pedagogical ceiling
- Format enforcement through training examples

### Post-Training Elicitation
- **KLPO:** Critic-free, single-rollout RL that elicits checkable reasoning traces
- **GRPO:** Group-relative policy optimization with terminal rewards
- **FlashREINFORCE:** Single-rollout REINFORCE with batch-mean baseline

### Structural Elicitation
- Special tokens that mark reasoning boundaries (`<think>
</think>

`<final>`)
- Template design that forces step-by-step output
- Tool-call schemas that enable deterministic parsing

## Elicitation vs Acquisition

| | Elicitation | Acquisition |
|---|---|---|
| What changes | Model's ability to express learned knowledge | Model's actual knowledge/reasoning capacity |
| Parameter change | None (or minimal head updates) | Significant (more params, more training) |
| Data requirement | Structured, verifiable examples | Broad, diverse corpus |
| Ceiling | Determined by pretraining data | Determined by params + data |

## Playbook Components

A complete elicitation playbook includes:

1. **Capability taxonomy** — what behaviors to elicit (reasoning, planning, tool use, verification)
2. **Data pipeline** — how to prepare SFT traces and RL prompts
3. **Token design** — special tokens for structure and boundaries
4. **Reward design** — terminal rewards for RL, format rewards for SFT
5. **Evaluation protocol** — in-scope vs. out-of-scope tests, leakage detection
6. **Failure mode catalog** — known pitfalls and mitigation strategies

## Resources

- Source: [elicitation-playbook-star-tpt-quiet-star.md](../raw/articles/elicitation-playbook-star-tpt-quiet-star.md)
- Related: [Elicitation Methods](elicitation-methods.md), [Elicitation vs Acquisition](elicitation-vs-acquisition.md)

## See Also

- [[architecture-search-methodology]]
- [[data-pipeline-review]]
- [[edu-datasets-comparison]]
