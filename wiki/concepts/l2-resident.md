---
title: L2-Cache-Resident Inference
created: 2026-09-07
updated: 2026-09-07
type: concept
tags: [l2-resident, cpu-native, throughput, roofline]
sources: [raw/articles/outrageously-small-amx-lm-wiki-brief.md]
confidence: high
state: draft
---

# L2-Cache-Resident Inference

## Overview
The strategy of fitting active model parameters entirely in L2 cache to maximize inference throughput. When [[amx-reasoning-v1-instruct]] active params fit in L2, inference reaches 14,572 tok/s.

## Why It Matters
- Plain bf16 weights at these sizes (15 MB bf16 for entire model) are easily cache-resident
- Cache geometry is a first-class hyperparameter in [[cpu-native-training]]
- Diamos: "possible to make active param count higher through better weight compression"

## Compression Directions
- INT8 AMX tiles
- Expert paging (e.g., Cambrian continuum / llama.cpp MoE paging)
- Quantization, packing, shared experts
- Goal: raise active params without leaving L2, keep ≥10k tok/s

## Related
- [[roofline]] — performance analysis
- [[cpu-native-training]] — where this is applied
- [[block-routed-moe]] — MoE variant with expert affinity possibilities
