---
title: Golden-Twisted Polar Codes
created: 2026-12-26
updated: 2026-12-28
type: concept
tags: [verified, grid]
sources: []
---
# Golden-Twisted Polar Codes

**Status:** hypothesis V4 (plausible)
**Domain:** Quantisation of 2D state pairs
**Origin:** §14.6 golden-twisted polar codes, escher-rope-kv-and-brain-diffs

## Summary

Quantise each (ω, γ) complex channel, or RoPE pair, as one 2D point from a 64-point twisted-polar or spiral codebook, decoded through a lookup table, instead of two 3-bit scalars.

## Evidence (E1 check — verified here)

64-point codes for 2D Gaussian pairs:

- Golden twist cuts MSE from 0.119 (untwisted polar) to 0.077
- Close to Vogel spiral (0.078) and k-means (0.060)
- Reduces rotation ripple from 76% to 60% (about same as square grid at 62%)
- The 6.7× ripple claim is **not reproduced** with the standard metric (std/mean of error over rotation angle, per radius)

**Inference**: The twist is mostly a better 2D code (fewer aligned spokes), not a rotation-invariance trick.

## tinylab Relevance

- **(ω, γ) channels**: CompositionModel's complex recurrence channels are natural 2D pairs
- **RoPE pairs**: Each RoPE frequency pair is a (ω, γ) channel — golden-twisted polar codes could quantise them more efficiently
- **LUT decode**: A 1 KB FP16 lookup table ran 2.1× faster than NF4 nibble-unpacking (author claim, not verified)

## See Also

- [[tinylab_section14_survival]], [[integer-online-learning]], [[fold-kv]]
