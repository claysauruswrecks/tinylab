---
type: entity
name: WalkureAlice
created: 2026-12-26
source: frontier_physics_tinylab_llm_mechanisms.md §6
title: WalkureAlice
updated: 2026-12-27
tags: [correction, byte-level, benchmark, model, token, math, moe]
---

# WalkureAlice

## Summary
Chinese concept designer who published a series of posts on X (December 24–25, 2026) about building tiny CPU-trained models with SU(2) state, ternary weights, and self-training. Claims 3.5M to 50.6M parameter models running on a single CPU thread (i9-13900K).

## Key Claims
- **SU(2)+NoPE+Ternary** byte-level language model
- 27-leaf ternary routing tree without auxiliary balancing loss
- Self-state token [感] that reports the model's own runtime depth
- Zero-shock model growth (2L → 12L)
- STaR-style self-training on advanced math (derivatives, integrals, ODEs)
- Synthetic sprite video prediction (4-frame world model)
- NVMe SSD weight streaming with 80% hit rate

## Reported Models
| Size | Layers | d | Context |
|------|--------|---|---------|
| 3.5M | 8 | 128 | — |
| 20.9M | 12 | 256 | — |
| 50.6M | 12 | 384 | — |

## Label
Screenshot tables throughout. No code or checkpoints released.

## Mapping to Known Mechanisms
- SU(2) state = unit-quaternion rotation (§4.5.1)
- Ternary weights = BitNet b1.58 (2402.17764)
- 27-leaf tree = tree-structured MoE (2308.14711)
- Zero-shock growth = Net2Net (1511.05641), LLaMA Pro (2401.02415)
- Self-training = STaR (2203.14465)
- [感] token = genuinely unusual, testable on its own

## Additional Post (2026-12-26/27 thread)

Reply post status 2136275441686348227: CPU single-thread benchmark table (i9-13900K, 192 real parameters, 288 model sets) contrasting Adam vs Adam+phase-correction vs direct phase/displacement solving (~17x speedup claimed; 0.034 ms detection+correction loop). **Unverified** — table image only; equations/loss/derivations not published (report's own admission); post unfetchable during 2026-12-27 ingest. Full treatment: [[jepa-symplectic-efficiency]].
