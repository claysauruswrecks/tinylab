---
---
title: Adaptive Softmax
created: 2026-11-19
updated: 2026-11-19
type: concept
tags: [training, optimization, architecture, cpu-native]
sources: [arxiv.org/abs/1809.10853, raw/articles/outrageously-small-amx-lm-wiki-brief.md]
confidence: high
state: draft
---

# Adaptive Softmax

## Overview
A factorized output head for large-vocabulary language models that reduces softmax computation from O(V·d) to O(k·d + log₂C·d) where V is vocab size, d is hidden dim, C is number of clusters, and k is the smallest cluster dimension.

## How It Works (Baevski & Auli, 2019)
1. **Frequency-ordered clustering**: Sort vocabulary by corpus frequency. Divide into C clusters from most to least frequent.
2. **Decreasing dimensionality**: Head cluster uses full dimension d₁ = d. Each subsequent cluster uses dᵢ₊₁ = dᵢ/k (typically k=8).
3. **Two-stage computation**:
   - Stage 1: Small softmax over C clusters (O(d·log₂C)) to select cluster
   - Stage 2: Full softmax within cluster (O(dᵢ)) only for the selected cluster
4. **Tied embeddings**: Output weights are tied to input embeddings. Tied adaptive softmax + tied adaptive embeddings = 61% parameter reduction.

## Original vs Our Implementation

### Original (Baevski & Auli 2019)
- Frequency-ordered clusters (most frequent tokens in head cluster)
- Decreasing dimensionality per cluster level
- Tied adaptive embeddings (output = input transpose)
- Designed for vocab sizes 100k–1M

### Our Implementation (`tinylab/model/adaptive_softmax.py`)
- Equal-size clusters (simpler, no frequency sorting)
- Fixed dimensionality across clusters
- Tied embeddings via `tied=True` flag
- Designed for vocab size 16k (smaller scale)

## Why It Matters for Tiny LMs
1. **Ghost token mitigation**: Unlike sampled softmax, adaptive softmax trains ALL vocabulary rows (not just a unigram proposal). Untrained tokens appear in the least frequent cluster and receive downward gradients during every step.
2. **No ban list needed**: Since all tokens are trained, the 800-token ban list (from sampled softmax ghost tokens) becomes unnecessary.
3. **AMX-friendly**: Fewer GEMM dispatches than full softmax. Factorized head issues 2-3 large matrix multiplications instead of 1 massive one.

## AMX v1 Training Config
The AMX v1 config uses `loss: sampled` (sampled softmax), NOT adaptive softmax. However, the blog post and paper discuss adaptive softmax as a potential improvement over sampled softmax for handling untrained vocabulary rows.

```yaml
# AMX v1 actual config
loss: sampled softmax
  n_negatives: 128
  negatives: unigram

# Our AMX v1 fix attempt (adaptive softmax)
adaptive_softmax: true
adaptive_softmax_cutoff: [0.9, 0.99]  # cluster boundaries
adaptive_softmax_sample_softmax: true  # hybrid: adaptive head + sampled negatives
```

## Open Problems
- Equal-size clusters may not be optimal; frequency-ordered clusters follow the original paper
- No empirical comparison between adaptive softmax and sampled softmax at 16k vocab
- The `adaptive_softmax_sample_softmax` hybrid flag (adaptive head + sampled negatives) is untested
- Tied embeddings may cause capacity competition between input and output vocab

## Related
- [[sampled-softmax]] — the technique AMX v1 actually uses
- [[vocab-surgery]] — broader vocabulary improvement direction
- [[doc-isolation]] — packed sequences affect token frequency distribution
- [[m2r-architecture]] — where this is wired into the model
