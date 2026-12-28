---
title: Diamos Tiny Net vs LittleLearner — Companion Experiments
ingested: 2026-09-30
status: concept
state: current
sources: []
type: concept
created: 2026-09-30
updated: 2026-12-04
tags: [littlecurriculum, littlelearner, efficiency, reasoning, curation, model, k5, rl]
---
---
# Diamos Tiny Net vs LittleLearner — Companion Experiments

Diamos Tiny Net vs LittleLearner is a companion experiment comparing two approaches to building small, capable reasoning models: Gregory Diamos's Tiny Net architecture versus the LittleLearner project's curriculum-filtering approach.

## Core Comparison

| Aspect | Diamos Tiny Net | LittleLearner |
|---|---|---|
| Focus | Architecture efficiency | Data curation precision |
| Key insight | Curation is the lever — isolate X, watch it appear | K-5 boundary is hard — RL cannot open it |
| Model scale | Tiny | 0.6B / 1.3B / 5B |
| Data strategy | Architecture-driven | Curriculum-filtered FineWeb-Edu |

## Key Finding

Both approaches converge on the same conclusion: **data curation quality matters more than model architecture** for small-model reasoning. LittleLearner showed that a K-5 filtered corpus creates a hard knowledge boundary that RL cannot cross. Diamos's work independently arrived at similar conclusions through architecture search.

## Resources

- Source: [outrageously-small-amx-lm-wiki-brief.md](../raw/articles/outrageously-small-amx-lm-wiki-brief.md)
- Related: [K5 Knowledge Boundary](k5-knowledge-boundary.md), [LittleCurriculum](littlecurriculum.md)

## See Also

- [[architecture-search-methodology]]
- [[verifiable-reasoning-curriculum]]
- [[eliciting-invented-reasoning-traces]]
