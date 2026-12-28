---
type: concept
name: counting-memory
created: 2026-12-26
source: tinylab_section13_deep_jungle.md, tinylab_section14_survival.md
title: Counting Memory
updated: 2026-12-27
tags: [benchmark, engram, memory, model]
---

# Counting Memory

## Summary
A CPU-side hashed n-gram count table that serves as the primary memory substrate for tiny models. It stores exact counts of n-gram patterns and provides logits that are mixed with a small neural net's predictions.

## Key Properties
- Exact, short-range, instant access
- Hashed embeddings (LookupFFN, 2403.07221)
- On-the-fly updates: increment counts with no gradients
- Can be "healed" by recounting from raw text replay

## Related Concepts
- Doorkeeper admission (J2): Bloom-filter-like cache policy
- Text as patch (V9): replay raw text instead of shipping weight diffs
- Entropy patches (J5): skip net computation on predictable bytes
- Growth that forgets (J1): new experts zero-init, never copied from parents

## Why It Matters
The counting memory is the "big CPU-side memory" in the reconstructed 1.55 MB model architecture. It handles content storage; the small neural net handles generalization and mixing.

## Mapping to Known Mechanisms
- LookupFFN (2403.07221)
- Engram: conditional memory via scalable lookup (2601.07372) — see [[memorization-reasoning-separation]]
- cmix: compression benchmark software
- Context tree weighting
- Linear hashing
