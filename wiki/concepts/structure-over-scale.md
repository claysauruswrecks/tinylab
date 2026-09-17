---
title: Structure Over Scale
created: 2026-09-07
updated: 2026-09-07
type: concept
tags: [cpu-native, architecture, tiny-models]
sources: [raw/articles/outrageously-small-amx-lm-wiki-brief.md]
confidence: medium
---

# Structure Over Scale

## Overview
A 2026 parallel CPU-native line from [[reaperdoesntknow]] — 15 models across four families (MoA, Qemma, SAGI, DiscoverLM), trained for $24 on one AMD EPYC 9454P.

## Key Difference from Diamos
- Same "CPU is the cluster" bet
- Different ideology: FP32 purity, geometric constraints
- AMD EPYC vs Intel Xeon/AMX
- Sparse activation: 0.02–7%/token

## Relevance
Shows that CPU-native tiny LM design is a growing field, not a one-off. Different hardware (AMD vs Intel) but same constraint: derive architecture from roofline.

## See Also
- [[cpu-native-training]] — the methodology
- [[intel-emerald-rapids]] — Diamos's hardware
- [[roofline]] — performance analysis
