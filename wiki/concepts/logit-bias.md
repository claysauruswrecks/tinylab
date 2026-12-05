---
---
title: Logit Bias
created: 2026-09-24
updated: 2026-09-24
type: concept
tags: [architecture, logit-bias, unigram, vocabulary, cpu-native, v1]
sources: [tinylab/model/core.py, tinylab/model/v1/config.py]
state: [CURRENT]
---

# Logit Bias

`LogitBias` is an optional bias term added to token logits before softmax. Two modes available: `"none"` (default) or `"unigram"` (V1).

## Purpose

Corrects for vocabulary frequency bias. Rare tokens get a positive bias, frequent tokens get a negative bias, based on unigram frequencies in the training corpus. This helps the model learn less common but important tokens.

## Implementation

```python
# In model config:
self.c.logit_bias = "unigram"  # or "none"

# Registered as a buffer (frozen, not learned):
self.register_buffer("logit_bias", torch.zeros(c.vocab_size))
```

The bias is added to logits before softmax in the tied readout:

```python
z = hidden @ self.emb.t() + self.logit_bias
```

## Properties

- **Config:** `logit_bias: "unigram"` in V1Config or `logit_bias: "none"` (default)
- **Frozen:** registered as a buffer, not a parameter — not updated during training
- **Readout constraint:** only works with `readout: "tied"` (factorized not supported)
- **Initialization:** zeros at start, set externally from corpus statistics

## When to use

- V1 models where vocabulary distribution is highly skewed
- Training runs where rare token loss dominates
- When unigram frequency correction improves perplexity on tail tokens

## Related

- [[v1-improvements|V1 Improvements]] — LogitBias is one of six V1 improvements
- [[vocab-surgery|Vocabulary Surgery]] — related to vocabulary optimization
- [[sampled-softmax|Sampled Softmax]] — loss function that uses logits
- [[m2r-architecture|Architecture Overview]] — tied readout with optional bias
