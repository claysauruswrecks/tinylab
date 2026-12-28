---
title: SSD — Chunkwise Structured State Space Duality
created: 2026-12-04
type: concept
tags: []
state: current
sources: []
updated: 2026-12-09
---

# SSD — Chunkwise Structured State Space Duality

## What it is

SSD is the attention mechanism from Mamba-2 (Transformers are SSMs, Gu & Dao 2024).
It combines two modes in one layer:

1. **Intra-chunk**: full softmax attention within each chunk of size C (O(C²) per chunk).
2. **Inter-chunk**: SSM state passing between chunks (O(N²) per chunk pair).

This gives linear scaling O(T·(C·d + N²)) versus O(T²) for global attention.

## How it works

The input x[B, T, d] is projected to [q, k, v, Δ, B, C] parameters.
The sequence is split into chunks of size C.

### Intra-chunk (softmax mode)

Each chunk attends to itself with causal softmax attention, using RoPE
positional encoding on query/key. This captures precise short-range
dependencies within the chunk.

### Inter-chunk (SSM mode)

Between chunks, information flows through a small state matrix S[B, h, N, N].
The SSM recurrence:

```
S[c] = W[c] * S[c-1] + Bc[c]
y[c] = C[c] @ S[c] @ readout_proj
```

Where:
- `W[c] = exp(G_prev[c] - G[c])` is the cross-chunk decay factor
- `Bc[c] = sum_t (B_weighted[c,t] @ C_c[c,t]^T)` is the chunk-level state contribution
- `G[c]` is the cumulative log-decay up to chunk c

The final output combines both modes: `y = intra_out + inter_out`.

## Complexity

| Component | Complexity | Description |
|-----------|-----------|-------------|
| Intra-chunk | O(T · C · d) | Softmax attention within chunks |
| Inter-chunk | O(T · N²) | SSM state accumulation and readout |
| Total | O(T · (C·d + N²)) | Linear in sequence length T |
| Inference state | O(N²) | Constant per head |

With C=64, N=64, d=256: the per-token cost is roughly C·d + N² = 16,384 + 4,096 = 20,480.

## Benchmarks (CPU, B=1, d=256, h=2, dh=128)

| T | SSD (ms) | SWA (ms) | LoGo pooled (ms) |
|---|----------|----------|-------------------|
| 512 | 22.6 | 6.0 | 8.1 |
| 1024 | 4.2 | 2.3 | 4.1 |
| 2048 | 5.7 | 3.2 | 5.3 |
| 4096 | 9.7 | 5.7 | 10.7 |
| 8192 | 18.8 | 9.2 | 29.8 |
| 16384 | 62.3 | 68.2 | 86.9 |

At T=16384, SSD matches SWA and outperforms LoGo pooled attention.
SWA benefits from highly optimized SDPA kernels.

## When to use SSD

- **Long sequences** (T > 4096): SSD scales linearly, unlike O(T²) attention.
- **Replacement for LoGo global branch**: SSD can replace the pooled global branch
  in LoGo attention for better recall with similar throughput.
- **Training at scale**: Linear scaling enables training on longer sequences
  without the quadratic memory blowup of full attention.

## Limitations

- **Short sequences**: At T < 1024, SWA (via SDPA) is faster due to GPU/CPU
  kernel optimization overhead.
- **Batch size scaling**: SSD scales well with batch size (O(B·T)), but at
  very large batches (B > 4), SWA's SDPA optimization gives it an edge.
- **Chunk boundary artifacts**: Information must cross chunk boundaries via
  the SSM state, which can lose precision compared to full attention.

## Implementation

Location: `tinylab/model/ssd.py`

Key parameters:
- `d_model`: Hidden dimension (256 in benchmarks)
- `n_heads`: Number of attention heads (2)
- `d_head`: Dimension per head (128)
- `n_state`: SSM state dimension (64, default d_head // 2)
- `chunk_size`: Chunk size C (64)
- `dt_min`, `dt_max`: Delta time step clamping range

### MIMO State Expansion (Mamba3)

The Mamba3 variant uses MIMO (Multiple-Input Multiple-Output) state expansion via three 3D parameters: `mimo_B_expand`, `mimo_C_expand`, `mimo_C_shift`. These have shape `[n_rounds, n_heads, d_head]` (e.g., `[2, 32, 64]`).

- `mimo_B_expand`: Projects state expansion in the B projection via einsum `einsum('bhcr,hnr->bhcn', B_flat, self.mimo_B_expand)`
- `mimo_C_expand`: Projects state expansion in the C readout via einsum `einsum('bhcn,hnr->bhcr', state, self.mimo_C_expand)`
- `mimo_C_shift`: Per-head per-round learnable bias for C

**Optimization routing:** These 3D parameters are **not** reshaped for Muon (unlike conv weights). They are routed to AdamW because they have semantically distinct dimensions (`n_rounds`, `n_heads`, `d_head`) that don't fit the fan_out/fan_in pattern. Flattening would destroy the per-head structure that the einsum depends on. See [[optimization-algorithms]] for details.

See `tinylab/model/test_ssd.py` for unit tests.

## References

- [SSD Paper (arXiv:2405.21060)](https://arxiv.org/abs/2405.21060)
- [Mamba-2 Blog Post (tridao.me)](https://tridao.me/blog/2024/mamba2-part1-model/)

## Frontier Research: SSM→Attention State Sharing (2026-12-08)

Recent papers show how SSM states can influence attention branches:

### SISA (arXiv:2606.02332)
Adds the SSM's decayed state transition kernel into attention scores (before softmax). The SSM's data-dependent decay and rotation encode relative position, allowing RoPE removal. Only SISA benefits from context beyond the training window at 64K tokens.

### MARCH (ICLR 2027, arXiv:2608.12435)
Periodically checkpoints recurrent state at chunk boundaries as "state anchors." Each anchor gets a content-routed key. At each token, queries all visible anchors. Cumulative checkpoints (46.4% NIAH) outperform disjoint chunking (45.1%). Top-4 sparse variant achieves 41.3% NIAH with 40% lower first-token latency.

### Harmonic (arXiv:2606.24650)
Stacks three SSM levels at progressively slower timescales (τ ≈ 4/32/128). Each level receives the prediction error of the level below (not raw hidden state). Error signals prevent gradient explosion across the hierarchy. Trains successfully at 64K where Mamba and Transformer run out of memory.

### TransXSSM (arXiv:2506.09507)
Applies unified RoPE to both attention (Q,K) and SSM (C,B) projections, creating consistent positional phase across both modules. "A Transformer layer and an SSM layer will 'see' positional shifts in the same way."

### MemMamba (arXiv:2510.03279)
State summarization + cross-token attention. Compresses salient tokens into a state pool. Cross-token attention fires when forgetting is detected (threshold-based). Works at 200K+ contexts. 48% speedup vs Transformer.

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
- [[hybrid-ssm-attention-fusion]] — SISA, MARCH, Hymba, MemMamba, Harmonic, TransXSSM: how SSM states influence attention branches
