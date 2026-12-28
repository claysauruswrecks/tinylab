---
title: OpenThoughts-114k
type: entity
tags:
  - dataset
  - reasoning
  - synthetic-data
  - cross-domain
  - verified
  - deepseek-r1
sources:
  - url: https://github.com/open-thoughts/open-thoughts
    type: github
  - url: https://arxiv.org/html/2506.04178v1
    type: arxiv
    created: 2026-09-30
    type: message
state: draft
created: 2026-09-30
updated: 2026-12-28
tags: [contamination-control, decontamination, cross-domain, verification, deepseek-r1, reasoning, benchmark, verified]
---

# OpenThoughts-114k

A compact, cross-domain reasoning SFT corpus of 114,000 questions with DeepSeek-R1 traces and verification.

## Overview

A second option beyond OpenR1-Math-220k if you want broader modality coverage—math, science, code, and puzzles—in a relatively compact ready-to-train corpus.

## Composition

- **Total:** 114,000 examples
- **Math:** ~89,000 questions
- **Code:** ~20,000 questions
- **Science:** ~4,000 questions
- **Puzzles:** ~1,000 questions
- **Verification:** Answer matching for math; unit-test verification for code; incorrect traces filtered out

## Larger Successors

- **OpenThoughts3-1.2M:** ~850k math, 250k code, 100k science examples. However, this release does **not** rely on verification. It should be considered a scale condition, not the default gold-standard training corpus for causal architecture claims.

## Usage Notes

- Compact enough to inspect manually.
- Good when you want cross-domain reasoning behavior rather than only math.
- Best used as a carefully deduplicated slice, split by source/task family.
- Do not initially use the giant 1M+ datasets — they make it hard to know whether a gain comes from architecture, source overlap, raw task volume, teacher quality, or accidental benchmark leakage.

## See Also

- [[verifiable-reasoning-curriculum]] — curriculum design using this dataset
- open-r1-math-220k — math-focused CoT dataset
- [[edu-datasets-comparison]] — comparison of educational reasoning datasets
- [[contamination-control]] — benchmark decontamination protocols

<!-- merged from concepts/open-thoughts-114k.md (archived 2026-12-27) -->

## Key Details

- **Size:** 114k samples
- **Domains:** Math, code, science, puzzles
- **Verification:** Answer matching + unit tests for each trace
- **Purpose:** Cross-domain reasoning training — models learn to reason across multiple knowledge areas
- **Relation to project:** Referenced in the [dataset-engineering-lexical-graph](dataset-engineering-lexical-graph.md) concept as a key training resource

## Use in TinyLab

OpenThoughts-114k complements OpenR1-Math-220k by providing:
- Cross-domain reasoning traces beyond pure math
- Verified solutions with automated checking
- Diverse problem types for general reasoning capability

## Resources

- GitHub: https://github.com (search OpenThoughts-114k)
- Source: [dataset-engineering-lexical-graph.md](../raw/articles/dataset-engineering-lexical-graph.md)
