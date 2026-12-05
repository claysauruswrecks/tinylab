---
---
title: Structure Over Scale
created: 2026-09-07
updated: 2026-09-21
type: concept
tags: [cpu-native, architecture, tiny-models]
sources: [raw/articles/outrageously-small-amx-lm-wiki-brief.md]
confidence: medium
state: draft
---

# Structure Over Scale

## Overview
A 2026 parallel CPU-native line from a researcher known for "reaperdoesntknow" — 15 models across four families (MoA, Qemma, SAGI, DiscoverLM), trained for $24 on one AMD EPYC 9454P.

## Key Difference from Diamos
Same "CPU is the cluster" bet, different ideology: FP32 purity, geometric constraints, AMD EPYC vs Intel Xeon/AMX, sparse activation 0.02–7%.

## Relevance
Shows that CPU-native tiny LM design is a growing field. Different hardware (AMD vs Intel) but same constraint: derive architecture from roofline.

## See Also
- [[cpu-native-training]] — the methodology
- [[intel-emerald-rapids]] — Diamos's hardware
- [[roofline]] — performance analysis
