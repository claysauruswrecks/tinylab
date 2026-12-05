---
---
title: MathOdyssey
created: 2026-09-22
updated: 2026-09-22
type: entity
tags: [benchmark, k12, evaluation, k5, science]
sources: [raw/articles/edu-datasets-comparison-k12-math-science.md]
confidence: high
state: draft
---

# MathOdyssey

A small, high-quality held-out evaluation dataset for K-12 math and science reasoning.

## Details

- **Size:** 387 expert-generated problems
- **Content:** Math (K-12) plus K-12 science
- **Metadata:** Expert-generated solutions with difficulty, topic, and answer type
- **License:** Public domain / CC0 (no copyright restrictions)

## Use case

Use as a **quality-over-volume** evaluation set, not as training data. Its small size makes it ideal for:

- Sanity-checking model behavior on clean, hand-vetted problems
- Detecting overfitting / benchmark contamination
- Calibrating confidence scores against expert solutions

## Not for training

387 problems is too small for meaningful standalone SFT. Treat as a held-out diagnostic.

## Related

- [[mathcamps]]
- [[edu-datasets-comparison]]
- [[data-curation-as-distillation]]
- [[bounded-pretraining]]
