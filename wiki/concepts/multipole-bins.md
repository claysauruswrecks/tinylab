---
title: Multipole Bins
created: 2026-12-26
updated: 2026-12-28
type: concept
tags: [multipole, attention, memory, model]
sources: []
---
# Multipole Bins

**Status:** hypothesis V1 (plausible)
**Domain:** Long-range memory for slow core
**Origin:** §14.9 Fold-KV at 1M tokens, SpinorMind multipole memory

## Summary

Multipole bins give the looped core a long-range memory of binary-counter bins (sizes 1, 2, 4, …). Each bin stores the mean key/value, the count, and a rank-r covariance factor of its keys. Attention over bins uses a cumulant expansion of log-sum-exp.

## Math

```python
mass_b = np.log(N_b) + beta * q @ mu_b + 0.5 * beta**2 * np.sum((F_b.T @ q)**2)
```

- **Monopole**: log N_b + β·q·μ_b (first-order, fast but inaccurate)
- **Quadrupole**: monopole + ½β²·qᵀΣ_b q (second-order, more accurate)

## Evidence (M1 check)

| Key noise in bin | Coherence R̄ | Monopole log-mass error | Quadrupole log-mass error | Bin-mass TV, mono → quad |
|---|---|---|---|---|
| 0.25 | 0.97 | 0.126 | 0.005 | 0.008 → 0.002 |
| 0.5 | 0.89 | 0.486 | 0.039 | 0.036 → 0.018 |
| 1.0 | 0.71 | 1.821 | 0.286 | 0.165 → 0.129 |
| 2.0 | 0.46 | 5.697 | 2.136 | 0.546 → 0.504 |

- Quadrupole cuts log-mass error 6–25× when bins are coherent (R̄ ≥ 0.7)
- Stops helping when R̄ ≈ 0.5 — that is where "unfold" to exact keys becomes necessary
- Matches the author's "knife-edge" description

## Prediction

- **CPU test**: A 1.5M byte model with window 256 plus 12 bins, on 20 MB of text with a 64K passkey probe
- **Predict**: quadrupole bins recover ≥ 50% of the bpb gap between window-only and exact, at < 2% of exact attention's memory
- **Kill**: quadrupole ≤ monopole + 0.005 bpb

## tinylab Relevance

- **Gap**: CompositionModel's banded-SWA handles short windows; multipole bins would handle the long-range gap
- **Implementation**: Could extend the SSD block's attention to use binned summaries for distant tokens
- **Fold-KV** at 1M tokens is the same mechanism at scale

## See Also

- [[fold-kv]], [[spinor-mind]], [[two-speed-hybrid]], [[tinylab_section14_survival]], [[physics-inspired-attention-mechanisms]]
