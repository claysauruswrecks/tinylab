---
title: Sampled Softmax
created: 2026-09-07
updated: 2026-09-07
type: concept
tags: [training, optimization, cpu-native]
sources: [raw/articles/outrageously-small-amx-lm-wiki-brief.md]
confidence: high
---

# Sampled Softmax

## Overview
A training technique used in [[amx-reasoning-v1-instruct]] to handle a large vocabulary (16k BPE) efficiently. Uses negative sampling with unigram proposal distribution.

## Training Config
```yaml
loss: sampled_softmax
  full_positions: 4096
  full_chunk: 512
  n_negatives: 128
  negatives: unigram
  recluster_every: 500
  pool_every: 50
  pool_clusters: 32
  pool_size: 2048
```

## Why It Matters
A huge tail of vocab never appears in the tiny curated mix. Untrained token rows are never drawn as negatives, so they win argmax when the model is uncertain. This produces "ghost tokens" like `' ballo'` and `'Frequently'` in 29% of DROP answers.

## Why Ban List Exists
The ban list (800 token IDs) is a workaround for sampled-softmax ghost tokens. Mask lifts EM 15.3→18.2 and F1 19.6→23.2.

## Open Problems
- 16k BPE + sampled softmax + ban list is a pile of hacks
- Try closed 4k–8k vocab built from the mix, or character/byte fallback for OOVs
- [[vocab-surgery]] — related research direction

## See Also
- [[vocab-surgery]] — proposed improvement
- [[amx-reasoning-v1-instruct]] — where this is used
- [[data-curation-as-distillation]] — why tail tokens are sparse
