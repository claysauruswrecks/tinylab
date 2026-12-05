---
---
title: Vocab Surgery
created: 2026-09-07
updated: 2026-11-19
type: concept
tags: [training, architecture, cpu-native, vocabulary]
sources: [raw/articles/outrageously-small-amx-lm-wiki-brief.md, huggingface.co/gdiamos/amx-reasoning-v1-instruct, arxiv.org/abs/1809.10853]
confidence: high
state: draft
---

# Vocab Surgery

## Overview
A proposed improvement direction for tiny LM vocabularies. The current setup (16k BPE + sampled softmax + ban list) is "a pile of hacks." Vocab surgery aims to replace these hacks with principled alternatives.

## Current Setup (AMX v1)
- 16,384 BPE vocabulary
- Sampled softmax with unigram proposal (128 negatives)
- 800 banned token IDs (the "ban list")
- Mask lifts EM 15.3→18.2, F1 19.6→23.2
- Two ghost tokens (`' ballo'` and `'Frequently'`) were 29% of all DROP answers

## The Ghost Token Problem

### Root Cause
```
Negatives for the sampled-softmax loss are drawn from a unigram proposal over the corpus,
so a token that never occurs in training is never drawn as a negative, never receives
downward gradient, and keeps a logit near 0.

Every trained token that happens to be wrong in context is pushed to about -7.9.
The untrained rows therefore win the argmax precisely when the model is uncertain.
```

### Measured Impact
- Over 20 DROP prompts, the argmax was an untrained row in **11 of them** (55%)
- **39% of numeric-answer rows** contained no digit at all
- Masking 800 banned token IDs lifts EM from **15.3% to 18.2%**

## Proposed Improvements

### 1. Adaptive Softmax (Implemented)
- Factorized output head that trains ALL vocabulary rows
- No ghost tokens (all rows receive downward gradients)
- No ban list needed
- Tied embeddings + tied adaptive embeddings = 61% parameter reduction
- AMX-friendly: fewer GEMM dispatches than full softmax

### 2. Closed Vocabulary (4k–8k)
- Build vocab from the training mix only
- Eliminates OOV tokens entirely
- Smaller output head → faster inference
- Trade-off: may not cover all tokens needed for generation

### 3. Character/Byte Fallback
- Use BPE for common tokens, fall back to character-level for OOVs
- Eliminates UNK tokens
- More robust to tokenizer mismatches

### 4. Rebuild Ban List from Empirical Frequency
- When changing the training mix, rebuild the ban list from empirical token frequency
- Tokens with count 0 in the new mix should be added to the ban list
- This is a pragmatic fix that works but doesn't address the root cause

## Why It Matters
At 3M active params, the vocab design is load-bearing. Ghost tokens are a first-class failure mode. The ban list is "the single largest correctness fix in this repo" but it's a workaround, not a solution.

## Our Implementation Status

| Approach | Implemented | Tested | Notes |
|----------|------------|--------|-------|
| Adaptive Softmax | ✅ | Partial | Wired into `CompositionModel.full_loss` |
| Closed Vocab | ❌ | ❌ | Would require tokenizer rebuild |
| Byte Fallback | ❌ | ❌ | Would require tokenizer rebuild |
| Rebuild Ban List | ❌ | ❌ | Needs empirical frequency data |

## Related
- [[sampled-softmax]] — why ghost tokens exist
- [[adaptive-softmax]] — factorized head alternative
- [[doc-isolation]] — packed sequences affect token frequency distribution
- [[data-curation-as-distillation]] — why tail tokens are sparse
- [[m2r-architecture]] — where this is a problem
