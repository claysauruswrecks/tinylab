---
---
title: Linear Attention
created: 2026-09-07
updated: 2026-11-01
type: concept
tags: [architecture, linear-attention, cpu-native, fast-weight, delta-rule, outer-product, swa, streaming-llm, emnlp-2026, rattention, native-hybrid, gated-delta, hybrid, long-context]
sources: [raw/articles/outrageously-small-amx-lm-wiki-brief.md, raw/articles/fast-weight-programmers-and-linear-transformers.md, raw/articles/sliding-window-beats-linear-attention.md, raw/articles/rattention-minimal-window.md, raw/articles/native-hybrid-attention.md, raw/articles/gated-deltanet-2.md, raw/articles/mini-cpm-sala.md]
confidence: high
state: draft
---

# Linear Attention

## Overview

A recurrent-style attention variant that compresses history cheaply. Used in the `lin` layers of [[m2r-architecture]].

Linear attention is mathematically equivalent to a **fast weight programmer (FWP)** — an outer-product associative memory where a slow network emits keys, values, and queries, and a fast matrix \(W \in \mathbb{R}^{d_v \times d_k}\) stores short-term associations. This equivalence was formalized by Schlag, Irie, and Schmidhuber (2021), tracing the mechanism back to Schmidhuber's 1991 ULTRA.

## Diamos's Implementation

- Log-decay linear attention
- `d_state=32` — state size
- Cheap long-range token mixing
- Recurrent-style compression of history

## FWP / Delta-Rule Family

The broader outer-product memory family includes:

- **Additive FWP** (baseline): \(W_t = W_{t-1} + v_t \phi(k_t)^\top\). Saturates; cannot overwrite.
- **Delta-rule FWP** (preferred): \(W_t = W_{t-1} + \beta_t (v_t - \hat{v}_t) \phi(k_t)^\top\). Overwrites on repeated keys.
- **Gated delta**: adds scalar decay \(\alpha_t\) for length generalization.
- **Feature maps**: \(\phi(x) = \mathrm{elu}(x)+1\) (Katharopoulos), \(\mathrm{ReLU}(x)\) (Schlag), DPFP (Schlag).

See [[fast-weight-programmers-and-linear-transformers]] for full implementation details and [[fast-weight-programmer-historical-lineage]] for the historical lineage from von der Malsburg (1981) through Schmidhuber's ULTRA (1991) to modern linear attention (2020–2025).

## Why Linear + SWA?

Full softmax attention at 4k context with d=256 is a dispatch/bandwidth loser on one core. This is the same pressure that produced Mamba, Griffin, Hymba, Nemotron-H, MiniMax-01, Qwen linear hybrids — but here the constraint is one TMUL, not an H100.

## Complexity

- **Softmax attention:** \(O(N^2 d)\) time, \(O(N d)\) KV cache.
- **Linear / FWP:** \(O(N d^2)\) time, \(O(d^2)\) state.
- **Crossover** favors the linear form when \(N \gg d\), or when the KV cache no longer fits cache.

## Open Problems

- [[doc-isolation]] — linear attention carrying state across packed docs is a silent eval contaminant
- Fuzz `doc_isolation: true` flag — when it flips off, state leaks across documents

## Related Architectures

- RetNet, RWKV, Mamba-2, Griffin, Hymba, Nemotron-H (Mamba-2 + sparse GQA + MoE)
- Compare kernels and stability before rewriting
- **RATTENTION:** SWA + residual linear attention — w=512 matches full attention at 3B/12B
- **NHA:** Unified linear RNN + SWA layer with single softmax — one hyperparameter controls the blend
- **Gated DeltaNet-2:** Decoupled erase/write gates; recurrent+SWA hybrid evaluated in paper
- **MiniCPM-SALA:** 75% linear + 25% sparse at 9B; transformer-to-hybrid paradigm

## See Also

- [[sliding-window-attention]] — the `swa` layer technique
- [[sliding-window-vs-linear-attention]] — static sink+window mask outperforms linear retrofits on long-context with zero training
- [[fast-weight-programmers-and-linear-transformers]] — implementation guide and update rules
- [[fast-weight-programmer-historical-lineage]] — von der Malsburg → Schmidhuber → modern linear attention
- [[kronlstm-kronecker-delta-rule]] — KronLSTM: scalar-association delta rule with provably bounded memory (added 2026-12-28)
- [[cpu-native-training]] — where this is deployed
