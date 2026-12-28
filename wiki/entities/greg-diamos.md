---
title: Gregory Diamos
created: 2026-09-07
updated: 2026-12-27
type: entity
tags: [person, cpu-native, accelerator, tiny-models]
sources: [raw/articles/outrageously-small-amx-lm-wiki-brief.md]
confidence: high
state: draft
---

# Gregory Diamos

## Overview
AI systems architect and computer science researcher. Known for work at the intersection of AI training systems, hardware, and compiler design.

## Key Facts
- CUDA / SM architect at **NVIDIA**, worked on SIMT independent thread scheduling on Volta architecture
- Founding engineer at **Baidu SVAIL** (Deep Speech, Deep Voice, early large-scale GPU training)
- Credited with an early scaling-laws writeup pre-Kaplan
- Co-founder of **MLPerf / MLCommons**
- Entrepreneur: Landing AI, Lamini (enterprise fine-tuning), advisor to Celestial AI
- AMD Fellow; orbit of ScalarLM / Relational AI / TensorWave
- PhD from Georgia Tech (GPU-Ocelot dynamic compiler)
- Twitter: [@GregoryDiamos]

## Research Focus
- Hardware-aware AI system design
- Training at scale (GPU and now CPU via AMX)
- Research focus on "Outrageously Small Neural Networks" — 2026 experiment training ~3M active param model on one Intel AMX core
- Believes "per-core AMX is a new accelerator class, not CPU inference of GPU models"

## Philosophy
- "I build AI supercomputers" — buy hundreds of CPU cores rather than renting GPU clusters
- "AMX is the unlock. Back in Knights Landing we didn't know about tensor cores."
- "Data is doing more of the work than it used to. Every source in our mixture is a curated artifact built with large models."
- Favors skill-isolated data curation over architectural complexity for tiny models

## See Also
- amx-reasoning-v1-instruct — his 2026 tiny LM experiment
- intel-emerald-rapids — hardware he leverages
- [[cpu-native-training]] — his methodology
- [[data-curation-as-distillation]] — his data philosophy

<!-- merged from concepts/greg-diamos.md (archived 2026-12-27) -->

## Key Details

- **Role:** Researcher / engineer in efficient AI
- **Focus area:** Small-model reasoning, architecture search, compute-efficient training
- **Relation to project:** Referenced in the [outrageously-small AMX LM wiki brief](../raw/articles/outrageously-small-amx-lm-wiki-brief.md) as a point of comparison for small-model reasoning approaches

## Context

The TinyLab project tracks researchers and organizations working on the frontier of tiny-model capabilities. Greg Dianos is noted for contributions to efficient model architectures and reasoning elicitation at scale-constrained parameter budgets.

## Resources

- Source material: [outrageously-small-amx-lm-wiki-brief.md](../raw/articles/outrageously-small-amx-lm-wiki-brief.md)
