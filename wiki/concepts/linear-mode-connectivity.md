---
---
title: Linear Mode Connectivity
created: 2026-09-30
updated: 2026-09-30
type: concept
tags: [architecture, training, optimization, fine-tuning, inference]
sources: [raw/articles/linear-mode-connectivity-knowledge-base.md, raw/articles/bpe-tokenizer-adversarial-vulnerabilities.md]
confidence: high
state: draft
---

# Linear Mode Connectivity

## Overview

Linear Mode Connectivity (LMC) refers to the phenomenon where independently trained neural network models with similar test accuracy can be connected by a linear path in weight space along which accuracy is preserved. This has significant implications for model ensembling, fine-tuning, and understanding the geometry of loss landscapes.

## Key Findings

### Core Properties

- **Linear interpolation** between two well-trained models with similar accuracy maintains performance along the interpolation path
- **Re-basin alignment** is often required before connectivity can be observed — models may need permutation alignment of hidden units
- **Sharp vs flat minima** — models in flat minima are more likely to exhibit linear connectivity

### Implementation Notes

- **Permutation alignment** — reorder hidden units of one model to match another before interpolation
- **Weight averaging** — simple average of weights can work if models are similarly trained
- **Path exploration** — linear interpolation provides a probe into the loss landscape geometry

### Relevance to Small LMs

For tiny models and CPU-native training:
- Enables **model averaging** without retraining
- Supports **incremental fine-tuning** along connected paths
- Provides a mechanism for **knowledge distillation** between model variants

## Related Concepts

- [[training-methods]] — general training approaches
- [[model-composition-hierarchy]] — combining model components
- [[architecture-search-methodology]] — searching model architectures
- [[neural-thickets-randopt]] — dense thicket of nearby experts (doc 19); Dufour Table 1 shows weight averaging (soup) never matches voting at K=50

## References

- Source thread: Rohan Anil (`@_arohan_`) — September 2026
- Literature sweep across arXiv and major ML venues, 2015–2026
