---
title: Vocab Surgery
created: 2026-09-07
updated: 2026-09-07
type: concept
tags: [training, architecture, cpu-native]
sources: [raw/articles/outrageously-small-amx-lm-wiki-brief.md]
confidence: medium
state: draft
---

# Vocab Surgery

## Overview
A proposed improvement direction for tiny LM vocabularies. The current setup (16k BPE + sampled softmax + ban list) is "a pile of hacks."

## Current Setup
- 16,384 BPE vocabulary
- Sampled softmax with unigram proposal
- 800 banned token IDs (see [[sampled-softmax]])
- Mask lifts EM 15.3→18.2, F1 19.6→23.2

## Proposed Improvements
1. Closed 4k–8k vocab built from the training mix
2. Character/byte fallback for OOVs
3. Adaptive softmax
4. Rebuild ban list from empirical token frequency when changing the mix

## Why It Matters
At 3M active params, the vocab design is load-bearing. Ghost tokens are a first-class failure mode. BPE adversarial vulnerabilities show how these mismatches can be exploited through character-level perturbations.

## Related
- [[sampled-softmax]] — why ghost tokens exist
- [[data-curation-as-distillation]] — why tail tokens are sparse
- [[amx-reasoning-v1-instruct]] — where this is a problem
- [[bpe-adversarial-vulnerabilities]] — BPE exploitation via homoglyphs, variation selectors, and character perturbations
