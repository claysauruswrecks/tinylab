---
title: Repetition Basin
created: 2026-12-28
updated: 2026-12-28
type: concept
tags: [training, repetition-suppression, frontier, mode-collapse]
sources: [concepts/frontier-repetition-suppression.md, concepts/imitation-loss.md, analysis/exposure-bias-literature-review.md]
related: [frontier-repetition-suppression, imitation-loss, scheduled-sampling, exposure-bias-literature-review]
confidence: high
state: current
---

# Repetition Basin

## Overview

A **repetition basin** is an attractor state in autoregressive decoding: once the model emits a repeated n-gram or token loop, the conditional distribution collapses onto continuing that loop, so generation gets stuck. It is the failure mode that exposure bias and small capacity make most likely, and the pathology that repetition-suppression methods target.

## Why it happens

Two compounding causes:

1. **Exposure bias.** During training the model sees ground-truth prefixes; during inference it sees its own (possibly erroneous) prefixes. A single early repetition shifts the hidden state into a region the model rarely saw in training, and errors compound. See [[scheduled-sampling]] and [[exposure-bias-literature-review]].
2. **Limited capacity at small scale.** The AMX v1 base model enters a repetition basin within ~5 free-running tokens. At 3M active params there is no capacity to "recover" from its own mistakes. See [[imitation-loss]].

## Detection

- **Participation ratio** of expert/token usage catches degenerate repetition while the loss curve stays silent (AMX paper finding).
- Perplexity / val loss does **not** capture it: FastSimCoT V35 reached val loss 0.8208 (best of all experiments) yet collapsed to raw byte IDs during free-running generation. Perplexity measures teacher-forced fit, not error accumulation.

## Suppression methods

Frontier methods, ranked by CPU-training suitability (full detail in [[frontier-repetition-suppression]]):

| Method | Type | Cost | Effect |
|--------|------|------|--------|
| Unlikelihood loss (token) | training | zero overhead | −51% token repetition |
| LZ Penalty | inference | 0.03–0.55% | near-zero degenerate repetition |
| FTPO (Antislop) | training | low | 90% slop reduction |
| DRY-C | inference | cheap | 80% loop reduction |
| Imitation loss (DySI) | training | ~4× slowdown | prevents entering the basin |

Training-time fixes (imitation loss, scheduled sampling) aim to stop the model from *entering* the basin; inference-time fixes (LZ Penalty, DRY-C) aim to *escape* it once entered.

## tinylab relevance

- `imitation-loss` and `unlikelihood-loss` both cite the repetition basin as the pathology they prevent.
- The DRY-C implementation lives in `inference/common.py`; LZ Penalty and FTPO are optional config-gated methods.
- SAE repetition features (arXiv:2504.14218) give a mechanistic-interpretability handle on the basin — see [[frontier-repetition-suppression]].

## Deriving a detector

```python
def repetition_basin_score(tokens, n=4, window=64):
    """Cheap online detector: fraction of the last `window` tokens that
    repeat a recent n-gram. High score => stuck in a repetition basin."""
    recent = tokens[-window:]
    if len(recent) < n:
        return 0.0
    ngrams = {tuple(recent[i:i+n]) for i in range(len(recent) - n + 1)}
    repeats = sum(1 for i in range(len(recent) - n + 1)
                  if tuple(recent[i:i+n]) in ngrams)
    return repeats / max(1, len(recent) - n + 1)
```

A rising score during generation is the trigger to apply an inference-time penalty (LZ / DRY-C) or to resample.

## See Also

- [[frontier-repetition-suppression]] — the full ranked menu of suppression methods
- [[imitation-loss]] — DySI training-time prevention of the basin
- [[scheduled-sampling]] — exposure-bias curriculum that reduces basin entry
- [[exposure-bias-literature-review]] — why perplexity misses the collapse