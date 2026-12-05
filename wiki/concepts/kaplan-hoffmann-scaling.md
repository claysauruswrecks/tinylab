---
---
title: Kaplan / Hoffmann Scaling Laws
created: 2026-09-07
updated: 2026-09-07
type: concept
tags: [scaling-laws, cpu-native, training]
sources: [raw/articles/outrageously-small-amx-lm-wiki-brief.md]
confidence: high
state: draft
---

# Kaplan / Hoffmann Scaling Laws

## Overview
Classic scaling laws from Kaplan & Hoffmann. The [[amx-reasoning-v1-instruct]] run **intentionally overtrains** vs these laws.

## Key Difference
- Kaplan/Hoffmann: optimize for train-optimal loss (Chinchilla-optimal compute allocation)
- Diamos: optimize for **decode cost**, not train $
- This run: 1.5k tokens/param (far above Chinchilla-optimal ~20 tokens/param)

## Why Overtrain?
The objective is inference cost. A 3M param model that runs at 14.5k tok/s on CPU and answers QA is more useful than a larger model that costs more to run.

## Context
- Llama 3, Qwen, Nemotron practice: 15T+ tokens on 8B models (inference-optimal)
- Diamos is running that play at 3M
- "1.5k tokens/param" is overtrained vs Chinchilla on purpose

## See Also
- [[tiny-models-emergence]] — why loss keeps falling
- [[cpu-native-training]] — the methodology
- [[roofline]] — why decode cost matters
