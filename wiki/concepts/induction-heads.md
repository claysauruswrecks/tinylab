---
---
title: Induction Heads / In-Context Learning
created: 2026-09-07
updated: 2026-09-07
type: concept
tags: [emergent-behavior, reasoning, cpu-native]
sources: [raw/articles/outrageously-small-amx-lm-wiki-brief.md]
confidence: high
state: draft
---

# Induction Heads / In-Context Learning

## Overview
The ability of small models to perform in-context copying and induction. [[amx-reasoning-v1-instruct]] achieves 93% on in-context copying probes at 259M tokens (chance: 7%).

## Key Number
In-context induction/copying: **93%** at 259M tokens (MoE E=128), vs 7% chance. This is the thing to instrument with probes according to Anthropic's induction heads literature.

## Related Literature
- Olsson et al., Anthropic: induction heads and ICL circuits
- The 93% induction number is the most promising signal for agent investigation

## Relation to Classic Small LM Literature
Old papers (GPT-2-small on WebText) did not have synthetic skill slices or distilled corpora. Do not compare across eras.

## See Also
- [[tiny-models-emergence]] — emergence claims
- [[data-curation-as-distillation]] — why 2026 data differs from 2018
- [[kaplan-hoffmann-scaling]] — classic scaling laws
