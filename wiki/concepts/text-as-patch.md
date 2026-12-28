---
type: concept
name: text-as-patch
created: 2026-12-26
source: tinylab_section14_survival.md §14.2 (V9)
title: Text as Patch for Counting Memory
updated: 2026-12-26
tags: [memory, model]
---

# Text as Patch for Counting Memory

## Summary
Instead of shipping weight diffs for a counting memory, ship (or keep) the raw text and replay it. The replay is deterministic and exactly reversible from a checkpoint. Weight diffs are kept only for the slow neural net.

## Rationale
33.6 KB of new text changed 5.86% of a 24 MiB table, about 2.8 MiB as a naive patch (86× the text). Replay is expected to be ≥ 10× smaller and run in < 2 seconds.

## Results
- 33.6 KB text → 5.86% table change
- 336 KB text → 25.8% table change
- **Rating**: grounded

## Kill Rule
Compressed patch is smaller than zstd-compressed text

## Mapping to Known Mechanisms
- Checkpoint-based model updates
- Deterministic replay for continual learning
- Overcoming catastrophic forgetting (1612.00796)
