#!/usr/bin/env python3
"""Vectorized linear attention (chunk-based scan).

The v0 LinearAttention uses a chunked approach where L (cumulative decay) is
reset at each chunk boundary. This v1 version replicates the same formulas
but on the full sequence using block-diagonal masking, eliminating any
remaining Python loop overhead.

Math (matching v0's per-chunk formulas):
    Within-chunk:  rel = exp(L[t] - L[j]),  L = cumsum(la) within chunk
    Cross-chunk:   G = cumsum(Lc), Wt = exp(Gm1 - G),  block-scan

The key difference from v0: v1 handles all chunks simultaneously using
full-sequence block operations instead of per-chunk concatenation.
"""
from __future__ import annotations

import torch
import torch.nn as nn

from ...config import ModelConfig


def _acc(x: torch.Tensor) -> torch.Tensor:
    """Accumulation dtype: float32 normally, preserve float64 if input is double."""
    return x if x.dtype == torch.float64 else x.float()


def log_sigmoid(x: torch.Tensor) -> torch.Tensor:
    """log(sigmoid(x)), numerically stable for large |x|.

    Naive log(sigmoid(x)) underflows to -inf below x ~ -100.
    We use the stable formula: min(x, 0) - log1p(exp(-|x|)).
    """
    return torch.minimum(x, torch.zeros((), dtype=x.dtype, device=x.device)) \
        - torch.log1p(torch.exp(-x.abs()))


class VectorizedLinearAttention(nn.Module):
    """Linear attention with full vectorized scan (no chunk loop).

    The recurrence S_t = a_t * S_{t-1} + k_t^T * v_t is computed using
    the same formulas as v0 but applied to the full sequence via
    block-diagonal operations.

    This replaces the v0 chunk concatenation pattern with a single
    block-diagonal computation, eliminating the per-chunk overhead.

    Args:
        c: ModelConfig with q_heads, d_state, rms_eps parameters.
    """

    def __init__(self, c: ModelConfig) -> None:
        super().__init__()
        self.c = c
        h, ds = c.q_heads, c.d_state
        self.wq = nn.Linear(c.d_model, h * ds, bias=False)
        self.wk = nn.Linear(c.d_model, h * ds, bias=False)
        self.wv = nn.Linear(c.d_model, h * ds, bias=False)
        self.wg = nn.Linear(c.d_model, h, bias=False)
        self.wo = nn.Linear(h * ds, c.d_model, bias=False)
        # Per-head output norm. The raw output ran 8-15x larger than
        # attention layers without this — it drowns the mixed stack.
        self.no_weight = nn.Parameter(torch.ones(ds))

    def forward(
        self,
        x: torch.Tensor,
        state: torch.Tensor | None = None,
        doc: torch.Tensor | None = None,
    ) -> tuple[torch.Tensor, torch.Tensor]:
        """Forward pass with full vectorized scan.

        Uses v0's exact formulas (chunk-based cumsum, intra-chunk
        attention, cross-chunk block-scan) but eliminates the Python
        concatenation loop by operating on full-sequence block matrices.

        Args:
            x: Input tensor [B, T, d_model].
            state: Previous state from a prior forward pass [B, h, ds, ds].
                   If None, starts from zeros.
            doc: Document boundary tensor [B, T] for isolation.

        Returns:
            (output, final_state) where:
                output: [B, T, d_model]
                final_state: [B, h, ds, ds] — ready for next timestep
        """
        c = self.c
        B, T, _ = x.shape
        h, ds = c.q_heads, c.d_state
        dev = x.device
        C = min(64, max(1, T // 2))
        if T % C:
            raise ValueError(
                f"sequence length {T} must be a multiple of chunk {C}"
            )
        nc = T // C

        # Step 1: Project Q, K, V and reshape to chunk layout [B, nc, C, h, ds]
        sh = (B, nc, C, h, ds)
        q = _acc(self.wq(x)).reshape(sh).permute(0, 1, 3, 2, 4)  # [B, nc, h, C, ds]
        k = _acc(self.wk(x)).reshape(sh).permute(0, 1, 3, 2, 4)
        v = _acc(self.wv(x)).reshape(sh).permute(0, 1, 3, 2, 4)

        # Step 2: Compute per-position decay a_t = log_sigmoid(wg(x_t))
        la = log_sigmoid(_acc(self.wg(x)))  # [B, T, h]

        # Document isolation: reset decay at document boundaries.
        if doc is not None:
            start = torch.zeros_like(doc, dtype=torch.bool)
            start[:, 1:] = doc[:, 1:] != doc[:, :-1]
            la = torch.where(
                start[..., None],
                torch.full((), -30.0, dtype=la.dtype, device=dev),
                la,
            )

        # Reshape to chunk layout and cumsum within each chunk
        # la: [B, T, h] -> [B, nc, C, h] -> [B, nc, h, C]
        la = la.reshape(B, nc, C, h).permute(0, 1, 3, 2)  # [B, nc, h, C]
        L = la.cumsum(-1)  # [B, nc, h, C], within-chunk cumulative decay
        Lc = L[..., -1]  # [B, nc, h], last position in each chunk

        # Step 3: Intra-chunk attention (same formulas as v0)
        # rel = exp(L[t] - L[j]) for t, j within same chunk
        dL = L[..., :, None] - L[..., None, :]  # [B, nc, h, C, C]
        rel = torch.exp(dL.clamp(max=0.0))  # [B, nc, h, C, C]

        # q @ k^T * rel  =>  [B, nc, h, C, C] @ [B, nc, h, C, C]
        sc = (q @ k.transpose(-1, -2)) * rel

        # Causal mask within each chunk
        i = torch.arange(C, device=dev)
        causal = i[:, None] >= i[None, :]  # [C, C]
        o = torch.where(
            causal[None, None, None, :, :],  # broadcast to [1, 1, 1, C, C]
            sc,
            torch.zeros((), dtype=sc.dtype, device=dev),
        ) @ v  # [B, nc, h, C, ds]

        # Step 4: Cross-chunk scan (same formulas as v0)
        # For each chunk, compute its contribution to the global state
        # dk = k * exp(Lc - L)  [B, nc, h, C, ds]
        dk = k * torch.exp(Lc[..., None] - L).to(q.dtype)[..., None]  # [B, nc, h, C, 1] * [B, nc, h, C, ds]
        # Bc = dk^T @ v  =>  [B, nc, h, ds, C] @ [B, nc, h, C, ds] -> [B, nc, h, ds, ds]
        Bc = dk.transpose(-1, -2) @ v  # [B, nc, h, ds, ds]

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
        # S_prev = Wt @ Bf  =>  [B, h, nc, ds*ds] @ [B, h, nc, ds*ds] -> [B, h, nc, ds, ds]
        Wt_m = Wt.permute(0, 3, 1, 2)  # [B, h, nc, nc]
        S_prev = Wt_m @ Bf  # [B, h, nc, ds*ds]
        S_prev = S_prev.reshape(B, h, nc, ds, ds).permute(0, 2, 1, 3, 4)  # [B, nc, h, ds, ds]

        # Add initial state if provided
        if state is not None:
            S_prev = S_prev + torch.exp(Gm1)[..., None, None] * state[:, None]

        # Intra-chunk output + cross-chunk contribution
        # o: [B, nc, h, C, ds], S_prev: [B, nc, h, ds, ds]
        attn_intra = (q * torch.exp(L).to(q.dtype)[..., None]) @ S_prev  # [B, nc, h, C, ds]
        attn = o + attn_intra  # [B, nc, h, C, ds]

        # Step 5: Compute output state S_out for continuation
        # S_out = S_T = tail @ Bf + exp(G[-1]) * state
        tail = torch.exp(
            (G[:, -1:, None, :] - G[:, None, :, :]).clamp(max=0.0)
        )  # [B, 1, nc, h]
        S_out = (
            tail.to(q.dtype).permute(0, 3, 1, 2) @ Bf
        )[:, :, 0].reshape(B, h, ds, ds)  # [B, h, ds, ds]
        if state is not None:
            S_out = S_out + torch.exp(G[:, -1])[..., None, None] * state

        # Step 6: Reshape, normalize, and readout (same as v0)
        attn = attn.permute(0, 1, 3, 2, 4)  # [B, nc, C, h, ds]
        attn = _acc(attn)
        attn = attn * torch.rsqrt(
            attn.pow(2).mean(-1, keepdim=True) + c.rms_eps
        )
        attn = (attn * _acc(self.no_weight)).reshape(B, T, h * ds)

        return self.wo(attn.to(x.dtype)), S_out
