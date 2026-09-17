---
title: CoSMoEs (Meta On-Device MoE)
created: 2026-09-07
updated: 2026-09-07
type: concept
tags: [moe, architecture, cpu-native]
sources: [raw/articles/outrageously-small-amx-lm-wiki-brief.md]
confidence: medium
---

# CoSMoEs

## Overview
Meta's on-device MoE work. Relevant for understanding expert routing at small scale.

## Key Specs
- 200M / 1.4B active parameters
- Expert specialization + block-wise selection to cut offload traffic

## Relevance
Related to [[block-routed-moe]] design. Shows that expert specialization + block routing works at small scale for device deployment.

## See Also
- [[block-routed-moe]] — Diamos's routing scheme
- [[cpu-native-training]] — deployment context
