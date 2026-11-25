---
title: Optimizer Comparison
created: 2026-11-24
updated: 2026-11-24
type: comparison
tags: [optimization, comparison, adam, lion, muon, sophia, ademamix]
sources: []
confidence: medium
---

# Optimizer Comparison

## Summary

This page compares optimization algorithms for training small language models on CPU. The key trade-offs are: optimizer state memory, convergence speed, batch size sensitivity, and implementation complexity.

## Comparison Table

| Optimizer | State Tensors | Memory (bf16) | LR Sensitivity | Batch Size | Newton-Schulz | Best For |
|-----------|--------------|---------------|----------------|------------|---------------|----------|
| AdamW | 2 | 2× params | Medium | Any | No | Baseline, robust |
| Lion | 1 | 1× params | High | Large (≥256) | No | Memory-constrained |
| Sophia-G | 1 | 1× params | High | Large (≥256) | No | Second-order preconditioning |
| Muon | 1 | 1× params (2D only) | Very High | Large | Yes (5 steps) | Speed records |
| MuonWithAuxAdam | 1.5 avg | 1.5× params | Very High | Large | Yes (5 steps) | Production Muon |
| AdEMAMix | 3 | 3× params | Low | Any | No | Best loss (if memory allows) |
| AdamP | 2 | 2× params | Medium | Any | No | Models with normalization |
| SAGE | 2 | 2× params | Low | Any | No | Embedding stability |
| SGD | 0–1 | 0–1× params | Very High | Any | No | Baseline only |

## Loss Performance Ranking (124M Llama, Large Batch)

Based on [[benchmarking-llm-pretraining]] (2025), ranked by validation loss at optimal hyperparameters:

1. **AdEMAMix** — consistent leader across all durations
2. **D-Muon** — best at short horizons, closes gap over time
3. **SOAP** — strong, benefits from large batch
4. **Lion** (high WD) — competitive with WD=0.5
5. **AdamW** — solid baseline, closes gap with Lion at long horizons
6. **Signum** — comparable to AdamW
7. **Sophia** — good initially, degrades over time
8. **SGD** — worst performance

## Memory Footprint Ranking (lowest to highest)

1. **SGD** (0 state) — no optimizer state
2. **Lion / Sophia-G / Muon** (1 state) — half of AdamW
3. **AdamW / AdamP / SAGE** (2 states) — standard
4. **MuonWithAuxAdam** (1.5 avg) — hybrid approach
5. **AdEMAMix** (3 states) — 1.5× AdamW

## Batch Size Sensitivity

| Optimizer | Small Batch (32×512) | Large Batch (256×512) |
|-----------|---------------------|----------------------|
| AdamW | Good | Good |
| Lion | Poor | Good |
| Sophia-G | Diverges | Moderate |
| Muon | Poor | Good |
| AdEMAMix | Good | Excellent |
| Signum | Poor | Good |

## Recommendations for tinylab

For CPU-native training with memory constraints:

1. **Lion** — best memory/performance trade-off; use lr=1e-4, beta=0.99
2. **MuonWithAuxAdam** — best for 2D hidden weights; use lr=0.02, aux_lr=3e-4
3. **AdamW** — most robust baseline; use lr=1e-3, beta2=0.95

AdEMAMix offers the best loss but requires 3× state memory. Not yet implemented in tinylab.

## Implementation Notes

All optimizers in `tinylab/train/optimizers.py` support:
- `get_optimizer(config)` factory function
- Config via `OptimConfig.name` field
- Sophia-G config: `sophia_rho`, `sophia_update_interval`, `sophia_batch_tokens`
- Muon config: `muon_momentum`, `muon_ns_steps`, `muon_ns_coefficients`, `muon_adjust_lr_fn`

## References

- [[optimization-algorithms]] — detailed descriptions of each optimizer
- [[benchmarking-llm-pretraining]] — comprehensive LLM optimizer benchmark
- [[Deconstructing What Makes a Good Optimizer]] — autoregressive optimizer study
- [[littlelearner-project]] — LittleLearner uses Sharded Muon for 88B training
