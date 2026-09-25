"""Gated linear attention — numerically stable chunked prefix-scan.

S_t = a_t * S_{t-1} + k_t^T @ v_t,  o_t = q_t @ S_t

where a_t = log_sigmoid(wg(x_t)) is a per-head decay factor (<= 0).

Uses the same chunked prefix-scan as V0's lin_attn.py but without
state management (no S_out return), since training doesn't need
continuation across batches.

Within each chunk (C=64):
    rel[t,j] = exp(L[t] - L[j]) for t >= j  -- always in (0, 1]
    intra[t] = sum_j rel[t,j] * q_t @ k_j^T @ v_j

Cross-chunk:
    Each chunk contributes Bc = dk^T @ v to the global state
    Cross-chunk decay Wt = exp(Gm1 - G) is bounded per chunk

This avoids the [T, T] intermediate that softmax attention creates
during backward. On seq=16384 with ds=32: ~17M FLOPs vs 8.6B for SDPA.

Math reference:
    https://arxiv.org/abs/2006.16236 (Linformer)
    https://arxiv.org/abs/2106.12481 (Performers)
"""
from __future__ import annotations

import torch
import torch.nn as nn

from ..config import ModelConfig


# The log-decay written at a document start. exp(-30) is ~9e-14: a reset
# in every way that matters, without the -inf that would make L[t] - L[j] NaN.
DOC_RESET: float = -30.0


def _acc(x: torch.Tensor) -> torch.Tensor:
    """The accumulation dtype for linear attention: float32 normally.

    float64 is preserved when the caller is already in double, because
    tests/test_torch_matches_reference.py compares against the float64
    reference and a hard .float() here would cap the agreement at ~6e-6.
    """
    return x if x.dtype == torch.float64 else x.float()


def log_sigmoid(x: torch.Tensor) -> torch.Tensor:
    """log(sigmoid(x)), stable for large |x|.

    Naive log(sigmoid(x)) underflows to -inf below x ~ -100, and the decay term
    needs L[t] - L[j]; -inf - -inf is NaN. That killed MLX training at step 20.
    """
    return (
        torch.minimum(
            x, torch.zeros((), dtype=x.dtype, device=x.device)
        )
        - torch.log1p(torch.exp(-x.abs()))
    )


def linear_attention(
    q: torch.Tensor,
    k: torch.Tensor,
    v: torch.Tensor,
    decay: torch.Tensor,
) -> torch.Tensor:
    """Gated linear attention with chunked prefix-scan.

    Implements: S_t = a_t * S_{t-1} + k_t^T @ v_t, o_t = q_t @ S_t

    where a_t = exp(decay[t]) is the per-position decay factor (<= 1).

    Chunks of size C=64 for numerical stability:
        Within-chunk: rel[t,j] = exp(L[t] - L[j]) in (0, 1]
        Cross-chunk: block-scan with decay Wt = exp(Gm1 - G) in (0, 1]

    Args:
        q: Query tensor [B, h, T, ds]
        k: Key tensor [B, h, T, ds]
        v: Value tensor [B, h, T, ds]
        decay: Log-decay tensor [B, h, T], each value <= 0 (from log_sigmoid)

    Returns:
        Output tensor [B, h, T, ds]
    """
    B, h, T, ds = q.shape
    dev = q.device
    C = min(64, max(1, T // 2))
    if T % C:
        raise ValueError(
            f"sequence length {T} must be a multiple of chunk {C}"
        )
    nc = T // C

    # Step 1: Reshape to chunk layout [B, nc, C, h, ds]
    sh = (B, nc, C, h, ds)
    q_c = q.reshape(sh).permute(0, 1, 3, 2, 4)  # [B, nc, h, C, ds]
    k_c = k.reshape(sh).permute(0, 1, 3, 2, 4)
    v_c = v.reshape(sh).permute(0, 1, 3, 2, 4)

    # Step 2: Compute per-position decay a_t = log_sigmoid(wg(x_t))
    la = decay.reshape(B, nc, C, h).permute(0, 1, 3, 2)  # [B, nc, h, C]
    L = la.cumsum(-1)  # [B, nc, h, C], within-chunk cumulative decay
    Lc = L[..., -1]  # [B, nc, h], last position in each chunk

    # Step 3: Intra-chunk attention
    # rel = exp(L[t] - L[j]) for t, j within same chunk
    dL = L[..., :, None] - L[..., None, :]  # [B, nc, h, C, C]
    rel = torch.exp(dL.clamp(max=0.0))  # [B, nc, h, C, C]

    # q @ k^T * rel  =>  [B, nc, h, C, C] @ [B, nc, h, C, C]
    sc = (q_c @ k_c.transpose(-1, -2)) * rel

    # Causal mask within each chunk
    i = torch.arange(C, device=dev)
    causal = i[:, None] >= i[None, :]  # [C, C]
    intra = torch.where(
        causal[None, None, None, :, :],  # broadcast to [1, 1, 1, C, C]
        sc,
        torch.zeros((), dtype=sc.dtype, device=dev),
    ) @ v_c  # [B, nc, h, C, ds]

    # Step 4: Cross-chunk scan
    # For each chunk, compute its contribution to the global state
    # dk = k * exp(Lc - L)  [B, nc, h, C, ds]
    dk = k_c * torch.exp(Lc[..., None] - L).to(q.dtype)[..., None]  # [B, nc, h, C, 1] * [B, nc, h, C, ds]
    # Bc = dk^T @ v  =>  [B, nc, h, ds, C] @ [B, nc, h, C, ds] -> [B, nc, h, ds, ds]
    Bc = dk.transpose(-1, -2) @ v_c  # [B, nc, h, ds, ds]

    # Cross-chunk decay: G = cumsum of Lc across chunks
    G = Lc.cumsum(1)  # [B, nc, h]
    Gm1 = G - Lc  # [B, nc, h], G shifted right (chunk-1's cumulative)

    # Wt[j < c] = exp(Gm1[c] - G[c])  =>  [B, nc, nc, h]
    j_idx = torch.arange(nc, device=dev)
    j_lt_c = j_idx[:, None] > j_idx[None, :]  # [nc, nc]
    Wt = torch.exp(
        (Gm1[:, :, None, :] - G[:, None, :, :]).clamp(max=0.0)
    )  # [B, nc, nc, h]
    Wt = torch.where(
        j_lt_c[None, :, :, None],
        Wt,
        torch.zeros((), dtype=Wt.dtype, device=dev),
    ).to(q.dtype)  # [B, nc, nc, h]

    # Reshape for matmul: Bf = [B, h, nc, ds*ds]
    Bf = Bc.permute(0, 2, 1, 3, 4).reshape(B, h, nc, ds * ds)
    # S_prev = Wt @ Bf  =>  [B, h, nc, nc] @ [B, h, nc, ds*ds] -> [B, h, nc, ds*ds]
    Wt_m = Wt.permute(0, 3, 1, 2)  # [B, h, nc, nc]
    S_prev = Wt_m @ Bf  # [B, h, nc, ds*ds]
    S_prev = S_prev.reshape(B, h, nc, ds, ds).permute(0, 2, 1, 3, 4)  # [B, nc, h, ds, ds]

    # Intra-chunk output + cross-chunk contribution
    # o: [B, nc, h, C, ds], S_prev: [B, nc, h, ds, ds]
    attn_intra = (q_c * torch.exp(L).to(q.dtype)[..., None]) @ S_prev  # [B, nc, h, C, ds]
    attn = intra + attn_intra  # [B, nc, h, C, ds]

    # Step 5: Reshape and normalize, then readout
    attn = attn.permute(0, 1, 3, 2, 4)  # [B, nc, C, h, ds]
    attn = _acc(attn)
    attn = attn * torch.rsqrt(
        attn.pow(2).mean(-1, keepdim=True) + 1e-6
    )

    return attn.reshape(B, T, h, ds)  # [B, T, h, ds]
