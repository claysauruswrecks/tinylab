---
title: Linear Attention
created: 2026-09-07
updated: 2026-09-07
type: concept
tags: [architecture, linear-attention, cpu-native]
sources: [raw/articles/outrageously-small-amx-lm-wiki-brief.md]
confidence: high
---

# Linear Attention

## Overview
A recurrent-style attention variant that compresses history cheaply. Used in the `lin` layers of [[m2r-architecture]].

## Diamos's Implementation
- Log-decay linear attention
- `d_state=32` — state size
- Cheap long-range token mixing
- Recurrent-style compression of history

## Why Linear + SWA?
Full softmax attention at 4k context with d=256 is a dispatch/bandwidth loser on one core. This is the same pressure that produced Mamba, Griffin, Hymba, Nemotron-H, MiniMax-01, Qwen linear hybrids — but here the constraint is one TMUL, not an H100.

## Open Problems
- [[doc-isolation]] — linear attention carrying state across packed docs is a silent eval contaminant
- Fuzz `doc_isolation: true` flag — when it flips off, state leaks across documents

## Related Architectures
- RetNet, RWKV, Mamba-2, Griffin, Hymba, Nemotron-H (Mamba-2 + sparse GQA + MoE)
- Compare kernels and stability before rewriting

## See Also
- [[sliding-window-attention]] — the `swa` layer technique
- [[m2r-architecture]] — where this is used
- [[cpu-native-training]] — where this is deployed
