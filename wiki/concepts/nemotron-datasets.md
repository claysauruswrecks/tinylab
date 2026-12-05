---
---
title: NVIDIA Nemotron Datasets
created: 2026-09-07
updated: 2026-09-07
type: concept
tags: [data, dataset, synthetic-data, curation]
sources: [raw/articles/outrageously-small-amx-lm-wiki-brief.md]
confidence: high
state: draft
---

# NVIDIA Nemotron Datasets

## Overview
Public dataset family from NVIDIA. The [[amx-reasoning-v1-instruct]] pretrain used 4.91B tokens from this family (exact slice not public).

## Public Family
- **Nemotron-CC** (~6.3T, incl. 1.9T synthetic) — English language pretraining
- **Nemotron-Pretraining-Dataset-v1 / Nano 2** (~6.6T: CC + synthetic CC + diverse QA + math + code SFT)
- **Nemotron-Pretraining-SFT-v1** — supervised fine-tuning data

## Relevance
You will not replay Diamos's exact 4.91B slice; you *can* replay the idea: high-quality, LLM-rephrased, skill-tagged mix, not raw C4.

## Related Work
- [[data-curation-as-distillation]] — why this matters at tiny model scale
- [[sampled-softmax]] — why tail tokens are sparse
