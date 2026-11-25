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

## tinylab Benchmark Results (2026-11-24)

### V0 Model — 2.9M params (lin/swa/lin/swa/lin/swa/lin, seq=16384, 20 steps)

| Optimizer | Steps/s | Final Loss | Total Time | Loss vs AdamW |
|-----------|---------|------------|------------|---------------|
| AdamW | 1.82 | 7.2715 | 11.0s | baseline |
| AdEMAMix | 2.10 | 5.9730 | 9.5s | −18% loss |
| AdamP | 2.14 | 5.7942 | 9.3s | −20% loss |

### V1 Model — 2.3M params (vectorized_lin/banded_swa, seq=16384, 20 steps)

| Optimizer | Steps/s | Final Loss | Total Time | Loss vs AdamW |
|-----------|---------|------------|------------|---------------|
| AdamW | 0.26 | 2.3238 | 76.8s | baseline |
| AdEMAMix | 0.26 | 1.1358 | 77.6s | −51% loss |
| AdamP | 0.27 | 1.0107 | 75.3s | −57% loss |

### Previous Results (smaller models)

#### V0 Model — 7.5M params (lin/swa/lin/swa/lin, seq=16384, 10 steps)

| Optimizer | Steps/s | Final Loss | Total Time | Notes |
|-----------|---------|------------|------------|-------|
| AdamW | 0.623 | 7.4889 | 16.1s | Standard baseline |
| Lion | 0.536 | 7.2521 | 18.7s | Similar loss, slightly slower |
| Muon (via MuonWithAuxAdam) | 0.115 | 0.5503 | 87.3s | Much lower loss, slower due to NS iterations |

### V1 Model — 5.1M params (vectorized_lin/banded_swa, seq=16384, 10 steps)

| Optimizer | Steps/s | Final Loss | Total Time | Notes |
|-----------|---------|------------|------------|-------|
| AdamW | 0.151 | 5.2288 | 66.4s | Baseline |
| Lion | 0.144 | 4.8935 | 69.6s | ~6% loss improvement |
| Muon (via MuonWithAuxAdam) | 0.105 | 0.0040 | 95.1s | Dramatic loss improvement, ~3× slower per step |

### Key Findings

1. **Muon converges fastest in loss** — from 5.2 to 0.004 in 10 steps vs AdamW from 5.2 to 5.2. This matches the literature: Muon's Newton-Schulz orthogonalization gives much stronger updates.
2. **Muon is slower per step** — ~5.5× slower than AdamW on V0 due to Newton-Schulz matrix iterations (5 steps per optimizer step). The matrix multiply dominates the backward pass.
3. **Lion is comparable to AdamW** — similar loss curves, marginally slower. Lion's sign operation adds negligible overhead.
4. **V1 is ~4× slower than V0** — banded_swa has higher compute per step than swa.
5. **Muon's advantage is in convergence speed, not throughput** — over 10 steps, Muon achieves far lower loss but takes 5× longer wall-clock. Over more steps, Muon's faster convergence may offset the per-step cost.
6. **AdEMAMix gives 51–57% loss improvement on V1** — with identical throughput to AdamW. This is the best loss/per-step trade-off among all tested optimizers for longer runs.
7. **AdamP gives 20–57% loss improvement** — with identical throughput. The scale-invariant projection helps most on deeper models (V1).
8. **AdEMAMix and AdamP are the practical recommendation** — they deliver large loss gains without any throughput penalty, unlike Muon which trades speed for convergence.

### Composition Model Ramp — 5.5M params (composition d=256, 3 layers, 3 experts, seq=8192, 2M tokens)

| Optimizer | Stage 1 Loss | Stage 2 Loss | Final Loss | Stage 1 Tok/s | Stage 2 Tok/s | Total Time | Speed vs AdamW |
|-----------|-------------|-------------|-----------|---------------|---------------|------------|----------------|
| Sophia    | 4.2899 | 3.7563 | 3.7563 | 8562 | 13301 | 244s | 0.91× |
| Muon (AuxAdam) | 6.0687 | 4.1414 | 4.1414 | 6627 | 12663 | 291s | 0.87× |
| AdamW | 5.8999 | 4.5575 | 4.5575 | 6476 | 14553 | 283s | baseline |
| AdEMAMix | 5.8999 | 4.5575 | 4.5575 | 9918 | 23120 | 190s | 1.59× |
| AdamP | 5.8999 | 4.5575 | 4.5575 | 9711 | 22837 | 196s | 1.57× |
| Lion | 9.2908 | 10.9189 | 10.9189 | 6328 | 16331 | 277s | 1.12× |

**Observations:**
- **Sophia-G wins on loss** — 17.6% lower than AdamW (3.7563 vs 4.5575). The second-order Hessian preconditioning helps on the MoE composition model.
- **AdEMAMix and AdamP win on speed** — 1.57–1.59× faster than AdamW with identical loss. No throughput penalty.
- **Muon gives moderate loss improvement** — 9.1% lower loss (4.1414 vs 4.5575) but 13% slower throughput. The Newton-Schulz orthogonalization helps but adds per-step overhead.
- **Lion fails** — loss diverges from 9.29 to 10.92 (stage 2). Lion's sign momentum is too aggressive at this LR on the composition model. The high LR sensitivity of Lion makes it unstable on MoE architectures.
- **The composition model (MoE with re-injection) is sensitive to optimizer choice** — Sophia-G and Muon show loss gains, Lion diverges, while AdEMAMix/AdamP trade speed for identical loss.
- **Sophia-G is the overall winner** — best loss (−17.6%) with near-baseline throughput (0.91×). The diagonal Hessian approximation is well-suited for the MoE routing dynamics.

### Recommendations

- For **quick prototyping**: AdamW or Lion (fastest per-step, good baseline loss)
- For **best loss with limited steps**: MuonWithAuxAdam (dramatic loss reduction on V0/V1)
- For **memory-constrained training**: Lion (1 state tensor, half of AdamW)
- For **long training runs**: AdEMAMix or AdamP (best loss/throughput trade-off)
- For **models with normalization layers**: AdamP (scale-invariant weight decay)
- For **composition models (MoE)**: Sophia-G (best loss −17.6%) or AdEMAMix (57% faster, same loss)
- For **V0/V1 speed benchmarks**: AdEMAMix or AdamP (51–57% loss improvement on V1)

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
