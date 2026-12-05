---
---
title: Looping Methods
created: 2026-09-30
updated: 2026-09-30
type: concept
tags: [architecture, training, optimization]
sources: [raw/articles/looping-methods-what-it-is.md, raw/articles/looping-methods-implementation-guide.md, raw/articles/looping-methods-overview.md]
confidence: high
state: draft
---

# Looping Methods

## Overview

Looping methods refer to transformer architectures that apply iterative computation loops, recurrent depth, or sandwitch-style looping to increase computational depth without increasing layer count. These methods enable deeper effective computation while maintaining parallelism within loops.

## Key Findings

### Core Methods

- **Looped transformers** — apply the same layers multiple times with intermediate outputs
- **Recurrent depth** — process inputs through layers recurrently over time steps
- **Sandwich looping** — alternate between forward and backward passes through layers
- **Input reinjection** — feed intermediate outputs back as additional input

### Implementation Notes

- **Computational depth** — distinguish raw layer count from effective depth via looping
- **Memory efficiency** — looping can reduce memory usage vs deep networks
- **Training stability** — looping requires careful initialization and gradient management

### Related Work

- **Huginn** — looped transformer architecture
- **Nanbeige** — recurrent-depth approach
- **Ouro** — sandwich-looping variant

## Related Concepts

- [[looped-transformer]] — basic looped architecture
- [[recurrent-depth]] — recurrent computation depth
- [[sandwich-looping]] — sandwich-style iteration
- [[input-reinjection]] — feeding intermediates back
- [[iterative-supervision]] — supervision during loops
- [[curse-of-depth]] — challenges with deep networks
- [[test-time-compute]] — using compute at inference
- [[token-adaptive-recursion]] — adaptive recursion depth

## References

- Source: Discord discussion, September 2026
- X and arXiv literature sweep on looping methods
