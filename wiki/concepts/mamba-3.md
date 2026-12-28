---
title: Mamba-3
created: 2026-12-28
updated: 2026-12-28
type: concept
tags: [architecture, attention, linear-attention, model]
sources: [research-logs/2026-12-01-mamba3-training-inference-analysis.md, arxiv-index.md, concepts/looped-residual-scaling.md]
related: [ssd-chunkwise-attention, m2r-architecture, looped-residual-scaling, linear-attention]
confidence: high
state: current
---

# Mamba-3

## Overview

Mamba-3 (arXiv:2603.15569, "Mamba-3: Improved Sequence Modeling using State Space Principles") is the latest iteration of the structured state space sequence model (SSM) line — Mamba-1 → Mamba-2 (SSD) → Mamba-3. In tinylab it is integrated as three optional mechanics on top of the existing SSD block, gated by config flags. It is a **complex-valued / multi-input-multi-output (MIMO)** state space model.

## The three Mamba-3 mechanics in tinylab

All three flow config → model → checkpoint and are verified end-to-end:

| Flag | Meaning |
|------|---------|
| `mamba3_mimo_rank` | MIMO SSM rank: `0` = disabled, `1` = Mamba-2, `2` = Mamba-3 |
| `mamba3_trapezoidal` | Exponential-trapezoidal discretization (replaces exponential-Euler) |
| `mamba3_bc_norm` | RMS normalization after the B and C projections |

Current tinylab setting: `mamba3_mimo_rank=2`, `mamba3_trapezoidal=True`, `mamba3_bc_norm=True`.

### 1. MIMO SSM (rank-2)

The B projection output is expanded from `[B, H, D, R]` to `[B, H, D, R*R]` via a learned `mimo_B_expand` parameter; C is expanded similarly. Decode FLOPs increase by ~4× at fixed state size (by design). Verified parameter shapes in the checkpoint:

| Parameter | Shape | Meaning |
|-----------|-------|---------|
| `mimo_B_expand` | `[2, 32, 64]` | R=2, n_state=32, d_head*R=64 |
| `ssd_B_norm.weight` | `[128]` | RMS norm on B projection output |
| `ssd_C_norm.weight` | `[64]` | RMS norm on C projection output |
| `log_A_continuous` | `[2]` | Trapezoidal discretization (2 states) |
| `in_proj.weight` | `[578, 256]` | Widened for MIMO (256·2 + 256 + 64 = 578) |

### 2. Trapezoidal discretization

Replaces exponential-Euler (`gamma = exp(log_A + dt)`) with the trapezoidal rule via `_trapezoidal_gamma()`, giving a more expressive recurrence. `log_A_continuous` stores the continuous-time A matrix.

### 3. BC RMS normalization

`ssd_B_norm` (dim=128) and `ssd_C_norm` (dim=64) are applied after the B/C projections and before the SSM recurrence.

## Verified results

Trained Composition d256 l5 r2 w128 (LoGo SSD + Mamba-3 mechanics):

- **Throughput:** 853 tok/s at 16K, 1,448 tok/s at 131K decode (batch=1).
- **Loss:** SFT val loss 9.86 at 131K — comparable to runs without Mamba-3, so the mechanics do not degrade performance at this scale.
- **Checkpoint:** all 393 tensors load; Mamba-3 config fields preserved.

Recommendation from frontier throughput research: keep `mamba3_mimo_rank=2` and avoid increasing it — the MIMO benefit only matters at larger scale.

## Deriving the MIMO expansion

```python
# MIMO B expansion: rank-R lifts the scalar B projection to R parallel states.
class MimoBExpand(nn.Module):
    def __init__(self, rank, n_state, d_head):
        super().__init__()
        self.expand = nn.Parameter(torch.randn(rank, n_state, d_head * rank))
    def forward(self, B):                    # B: [B, H, D, n_state]
        # lift to rank-R and flatten the R*d_head output dim
        return torch.einsum('bhdn,rnd->bhnr', B, self.expand)
```

The full SSD recurrence then runs over the expanded state; see [[ssd-chunkwise-attention]] for the chunkwise scan.

## See Also

- [[ssd-chunkwise-attention]] — the SSD chunkwise scan Mamba-3 mechanics attach to
- [[m2r-architecture]] — where the Mamba-3 config flags are set
- [[looped-residual-scaling]] — cites Mamba-3 SSD (complex-valued SSM, MIMO)
- [[linear-attention]] — the broader linear-attention / SSM family