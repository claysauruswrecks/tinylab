---
title: Universal Transformer
created: 2026-10-13
updated: 2026-12-28
type: concept
tags: [universal-transformer, recurrent-transformer, weight-sharing, adaptive-computation, dehqani-2019]
sources: [raw/articles/lift-loop-flow-transformers.md]
related: [looped-transformer, recurrent-depth, depth-generalization, lift-loop-flow-transformer, iterative-supervision, sandwich-looping]
state: current
---
---

# Universal Transformer

## Definition

A Transformer variant where the same encoder/decoder block is applied repeatedly (recurrently) with a shared weight matrix, allowing adaptive computation per example. Published by Dehghani et al. (arXiv:1807.03819).

## Architecture

- Single transformer block repeated K times with shared weights.
- Halting mechanism: learn when to stop iterating per example.
- Can be trained with a fixed K or with a distribution over K.

## Relation to LiFT

LiFT shares the weight-sharing paradigm but differs significantly:
- Universal Transformer: all loops supervise the same target (next token prediction).
- LiFT: each loop supervises a different point along a chord from the prelude prediction to the final target (trajectory supervision).
- Universal Transformer: designed for sequence-to-sequence tasks with halting.
- LiFT: designed for generative models (flow matching) with depth extrapolation at inference.

## One-sentence summary

The Universal Transformer applies a shared transformer block recurrently for adaptive computation; LiFT extends this to visual generation with trajectory supervision on fractional path targets for depth extrapolation.

## See Also

- [[architecture-search-methodology]]
- [[flow-matching]]
- [[lift-loop-flow-transformers]]
