---
---
title: Sliding Window Attention
created: 2026-09-07
updated: 2026-09-07
type: concept
tags: [architecture, linear-attention, cpu-native]
sources: [raw/articles/outrageously-small-amx-lm-wiki-brief.md]
confidence: high
state: draft
---

# Sliding Window Attention

## Overview
A local token mixing technique that limits attention to a fixed window. Used in the `swa` layers of [[m2r-architecture]].

## Config
- Window size: 256 tokens
- Cheap local token mixing
- Part of hybrid linear/SWA design

## Critical: Doc Isolation
With packed multi-doc sequences, SWA **will leak across documents** unless isolated. `doc_isolation: true` is mandatory.

## Why at This Size?
Same pressure as linear attention: full softmax attention at 4k with d=256 is a dispatch/bandwidth loser on one core. SWA window of 256 is fat-enough for AMX tiles.

## See Also
- [[linear-attention]] — the `lin` layer technique
- [[doc-isolation]] — critical for packed sequences
- [[banded-swa]] — V1 banded mask implementation
- [[rattention]] — SWA + residual linear for out-of-window tokens
- [[pi-attention]] — periodic skips for extended receptive field
- [[scout-segment-compression]] — segment checkpointing for sub-quadratic attention
-  — where this is used
