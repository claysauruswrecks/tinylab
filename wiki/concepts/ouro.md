---
---
title: Ouro
created: 2026-09-24
updated: 2026-09-24
type: entity
tags: [model, looped-transformer, recurrent-depth, cpu-native]
sources: [raw/articles/looped-recurrent-transformers-2026.md]
confidence: high
state: draft
---

# Ouro

**Paper:** Scaling Latent Reasoning via Looped Language Models (Zhu et al., ByteDance Seed, arXiv:2510.25741, 2025)
**Project:** http://ouro-llm.github.io
**Models:** https://huggingface.co/ByteDance/Ouro-2.6B

## Overview

First looped LM pretrained at internet scale. The 1.4B and 2.6B models use fixed R=4 recurrent steps.

## Training

- **7.7T tokens** at internet scale — first looped model with this volume
- Entropy-regularized objective for learned depth allocation
- Fixed R=4 recurrent steps

## Key Claims

Claims to match much larger dense models on reasoning, with the gain attributed to **knowledge manipulation rather than knowledge storage**. This is a key distinction: looping enables the model to work with existing knowledge more effectively, not to store more knowledge.

## Production Viability

Ouro represents the high-compute end of sandwich looping. For CPU-native training at smaller scale, see the [[nanbeige]] entry for the simpler R=2 recipe.

## See Also

- [[sandwich-looping]] — the architecture pattern
- [[looped-transformer]] — the broader concept
- [[iterative-supervision]] — training methodology
- [[curse-of-depth]] — motivation for looping
