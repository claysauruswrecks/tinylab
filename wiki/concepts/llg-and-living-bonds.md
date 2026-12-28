---
title: LLG and Living Bonds
created: 2026-12-26
updated: 2026-12-28
type: concept
tags: [hierarchical, verified, eval]
sources: []
---
# LLG and Living Bonds

**Status:** hypothesis (partially verified)
**Domain:** Adaptive coupling in neural networks
**Origin:** §14.7 Landau–Lifshitz–Gilbert equation, coherence-lattice

## Summary

The Landau–Lifshitz–Gilbert (LLG) equation is claimed to be "the key governing equation of the brain." The "living bonds" concept proposes that adaptive (plastic) coupling in oscillator/spin networks beats frozen (static) coupling.

## Key Claims

- **Frozen bonds** (static coupling): stay stuck when the world switches to a new pattern
- **Self-reinforcing plasticity** (bonds that learn the network's own state): also stay stuck
- **Decaying bonds**: reach target pattern in 35 steps
- **Drive-learning bonds** (bonds that learn the external drive): reach target in 26 steps

## Evidence (L1 check — verified here)

64 ±1 spins with Hebbian bonds storing pattern A. The world switches to pattern B, triggered by a weak field (0.5):

| Bond type | Overlap with B | Steps to reach B |
|---|---|---|
| frozen | +0.25 (never 0.99) | stuck |
| self-reinforcing plasticity | +0.25 | stuck |
| decaying | converges | 35 |
| drive-learning | converges | 26 |

**Inference**: Most of the "living bond" advantage is forgetting. Self-reinforcing plasticity makes the stale-habit problem worse, not better.

## SU(2)+Glial Results

cirnosad's screenshot table (hierarchical eval mod 5, ~101K parameters):

| Model | OOD (7–10 ops) | Depth 10 |
|---|---|---|
| Looped-TF (845K) | 43.50% | 29.8% |
| SU(2)-Overdamped-FixPt (425K) | 71.00% | 47.2% |
| SU(2)-BoundedLLG + SympLLG (425K) | 71.75% | 52.2% |

The SU(2) models beat the standard GPT (2.108 bpb vs 1.900 bpb on WikiText-2 at 1× context) at extended context.

## tinylab Relevance

- **J6 (integer SU(2) spinor core)**: A new cell beside the SSD block, looped by loop_block.py
- **Contraction dynamics**: The SU(2) models use contracting rotation-based loops that extrapolate better in depth
- **Not relevant for**: Text prediction at standard context lengths — the GPT wins at 1× context

## See Also

- [[spinor-mind]], [[tinylab_section13_deep_jungle]], [[coherence-lattice]], [[tinylab_section14_survival]]
