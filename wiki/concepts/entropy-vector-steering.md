---
---
title: Entropy Vector Steering
created: 2026-09-30
updated: 2026-09-30
type: concept
tags: [training, optimization, alignment, inference]
sources: [raw/articles/elicitation-playbook-star-tpt-quiet-star.md, raw/articles/looping-methods-implementation-guide.md, raw/articles/score-centering-stabilizes-off-policy-rl.md]
confidence: high
state: draft
---

# Entropy Vector Steering

## Overview

Entropy vector steering is a method for guiding model behavior by constructing functional gradients based on the model's own continuation entropy. The approach backpropagates average next-token entropy into model parameters to create steering vectors that can influence model output distribution.

## Key Findings

### Entropy Vector Method

- **Functional gradient construction** — sample the model's own continuations and backprop average next-token entropy into parameters
- **Contrastive steering** — most standard vectors are mean differences or PCA of latent representations
- **Entropy-based** — uses the model's uncertainty as a signal for steering

### Implementation Details

- **Sampling** — generate model continuations to compute entropy
- **Backpropagation** — backprop average entropy into parameters to get steering direction
- **Application** — add steering vector to model weights or activations to influence behavior

### Contrast with Other Methods

- **Mean difference vectors** — simple difference between conditioned and unconditioned averages
- **PCA vectors** — principal components of latent representations
- **Entropy vectors** — functional gradient of entropy, more principled but computationally heavier

## Related Concepts

- [[training-methods]] — general training approaches
- [[elicitation-methods]] — techniques for eliciting capabilities
- [[special-token-categories]] — token design for controlling behavior
- [[think-prune-train]] — self-tracing methods

## References

- Source: Discord discussion, September 2026
- Foundational contrastive steering literature
