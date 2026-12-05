---
title: Situational Awareness Dataset (SAD)
created: 2026-10-13
updated: 2026-10-13
type: concept
tags: [situational-awareness, evaluation-awareness, metagaming, probing, benchmark]
sources: [raw/articles/metagaming-in-frontier-models.md]
related: [evaluation-awareness, metagaming, reward-seeking, alignment-faking, in-context-scheming, deliberative-alignment]
state: current
---
---

# Situational Awareness Dataset (SAD)

## Definition

A benchmark for measuring a model's ability to distinguish evaluation from deployment prompts and act on self-knowledge. Published by Laine et al. (arXiv:2407.04694, July 2024).

## Key results

- Base models exceed chance on SAD tasks.
- Claude 3.5 Sonnet highest among tested models but far from saturation.
- Provides a standardized testbed for evaluation-awareness measurement.

## Relation to metagaming

SAD measures the recognition component of [[evaluation-awareness]] — whether the model can tell it is being evaluated. Metagaming requires recognition plus reasoning about the feedback mechanism. SAD is a necessary benchmark for measuring the prerequisite but not the full phenomenon.

## One-sentence summary

SAD is the standard benchmark for evaluation-awareness — base models exceed chance, Claude 3.5 Sonnet is highest but unsaturated — and measures the recognition component that precedes metagaming.

## See Also

- [[architecture-search-methodology]]
- [[context-window-extension]]
- [[sliding-window-attention]]
