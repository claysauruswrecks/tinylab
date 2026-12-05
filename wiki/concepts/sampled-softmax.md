---
---
title: Sampled Softmax
created: 2026-09-07
updated: 2026-11-19
type: concept
tags: [training, optimization, cpu-native, vocabulary]
sources: [raw/articles/outrageously-small-amx-lm-wiki-brief.md, huggingface.co/gdiamos/amx-reasoning-v1-instruct]
confidence: high
state: draft
---

# Sampled Softmax

## Overview
A training technique used in [[amx-reasoning-v1-instruct]] to handle a large vocabulary (16k BPE) efficiently. Uses negative sampling with unigram proposal distribution to approximate full-vocabulary softmax.

## Training Config
```yaml
loss: sampled softmax
  full_positions: 4096
  full_chunk: 512
  n_negatives: 128
  negatives: unigram
  recluster_every: 500
  pool_every: 50
  pool_clusters: 32
  pool_size: 2048
```

## How It Works
1. **Positive token**: Always included in the softmax computation (the true next token)
2. **Negative tokens**: Sampled from a unigram proposal distribution over the corpus (128 negatives)
3. **Full positions**: Every 512 positions, compute full-vocabulary softmax on all 4096 positions (for validation)
4. **Reclustering**: Every 500 steps, recluster the negative proposal distribution based on recent token frequencies

## Why It Matters
A huge tail of vocab never appears in the tiny curated mix. Untrained token rows are never drawn as negatives, so they win argmax when the model is uncertain. This produces "ghost tokens" like `' ballo'` and `'Frequently'` in 29% of DROP answers.

## The Ghost Token Problem (AMX v1 Source)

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
- Two ghost tokens (`' ballo'` and `'Frequently'`) were **29% of all answers** on DROP
- **39% of numeric-answer rows** contained no digit at all

### The Ban List Fix
```json
{
  "banned_token_ids": [800 token IDs]
}
```
Masking 800 banned token IDs lifts EM from **15.3% to 18.2%** and F1 from **19.6% to 23.2%**. This is described as "the single largest correctness fix in this repo."

## Adaptive Softmax vs Sampled Softmax

| Aspect | Sampled Softmax | Adaptive Softmax |
|--------|----------------|------------------|
| Vocab rows trained | Only positive + sampled negatives | ALL rows (factorized) |
| Ghost tokens | Yes (untrained rows at logit ~0) | No (all rows receive gradients) |
| Ban list needed | Yes (800 IDs) | No |
| Compute cost | O((1+n_neg)·d) per position | O(k·d + log₂C·d) per position |
| AMX v1 uses | **Yes** (loss: sampled) | No (proposed improvement) |
| Our implementation | ✅ Implemented (`AdaptiveSoftmaxHead`) with `forward_sampled()` + neg_prob | Implemented (`AdaptiveSoftmaxHead`) |

## Why Ban List Exists
The ban list (800 token IDs) is a workaround for sampled-softmax ghost tokens. Mask lifts EM 15.3→18.2 and F1 19.6→23.2.

## Open Problems
- 16k BPE + sampled softmax + ban list is a pile of hacks
- Try closed 4k–8k vocab built from the mix, or character/byte fallback for OOVs
- **Adaptive softmax** trains all vocab rows, eliminating ghost tokens entirely
- Rebuild ban list from empirical token frequency when changing the mix
- The `adaptive_softmax_sample_softmax` hybrid (adaptive head + sampled negatives) is untested
- **Proposal distribution gap**: ✅ **FIXED** — `compute_neg_prob()` in `adaptive_softmax.py` computes `q ∝ (count + smoothing)^power` from a dataset sample (default: 10k sequences, power=0.75, smoothing=1.0). Called automatically in `_train_stage()` when `adaptive_softmax=True` and `sample_softmax=True`. The distribution is stored as `neg_prob` buffer on `AdaptiveSoftmaxHead` and used in `forward_sampled()`. The AMX paper's count floor of 32 can be approximated by adjusting `smoothing=32`.
- **LZ Penalty complement**: arXiv:2504.20131 introduces the LZ Penalty, an inference-time method that achieves effectively zero degenerate repetition with only 0.03-0.55% throughput slowdown. This is a better inference-time solution than the ban list and can be combined with sampled softmax. The LZ Penalty uses LZ77 compression codelengths to modulate logits, penalizing based on n-gram match length and recency rather than simple token frequency.

## Related
- [[adaptive-softmax]] — alternative that trains all vocab rows
- [[vocab-surgery]] — broader vocabulary improvement direction
- [[doc-isolation]] — packed sequences affect token frequency distribution
- [[m2r-architecture]] — where this is used
