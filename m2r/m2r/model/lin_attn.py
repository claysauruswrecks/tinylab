"""Gated linear attention.

S_t = a_t * S_{t-1} + k_t^T * v_t,  o_t = q_t * S_t

Fully parallel over chunks -- the chunk-level recurrence is linear, so
S_c = exp(G_c) * S_init + sum_{j<=c} exp(G_c - G_j) * B_j is one masked
matmul over the chunk axis. Every exponent is <= 0, which is what keeps it
stable. A Python loop here costs T/CHUNK sequential dispatches.
"""
from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F

from ..config import ModelConfig


# The log-decay written at a document start. exp(-30) is 9e-14: a reset in
# every way that matters, without the -inf that would make L[t] - L[j] NaN.
DOC_RESET = -30.0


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


class LinearAttention(nn.Module):
    """Gated linear attention:  S_t = a_t S_{t-1} + k_t^T v_t ,  o_t = q_t S_t.

    Fully parallel over chunks -- the chunk-level recurrence is linear, so
    S_c = exp(G_c) S_init + sum_{j<=c} exp(G_c - G_j) B_j is one masked matmul
    over the chunk axis. Every exponent is <= 0, which is what keeps it stable.
    A Python loop here costs T/CHUNK sequential dispatches; mlx_model records
    3.7x from removing it, and a torch chunk loop measured 4,614 aten::bmm
    calls per step against 6 here.

    CHUNK = 64 is the default chunk size. At inference the actual chunk size
    is computed as min(CHUNK, max(1, T // 2)) to handle short sequences.

    Constructor:
        c: ModelConfig with q_heads, d_state, d_model, rms_eps.

    Forward:
        x: [B, T, d_model] — must be a multiple of the effective chunk size.
        state: Optional state tuple from a previous forward, for continuation.
        doc: [B, T] — optional document IDs for document isolation.

    Returns:
        Tuple of (output [B, T, d_model], state [h, ds, ds]).
    """

    CHUNK = 64

    def __init__(self, c: ModelConfig) -> None:
        super().__init__()
        self.c = c
        h, ds = c.q_heads, c.d_state
        self.wq = nn.Linear(c.d_model, h * ds, bias=False)
        self.wk = nn.Linear(c.d_model, h * ds, bias=False)
        self.wv = nn.Linear(c.d_model, h * ds, bias=False)
        self.wg = nn.Linear(c.d_model, h, bias=False)
        self.wo = nn.Linear(h * ds, c.d_model, bias=False)
        # Per-head output norm. o_t = q_t S_t has no denominator, so the raw
        # output ran 8-15x larger than the attention layers wrote and drowned
        # them in the mixed stack.
        self.no_weight = nn.Parameter(torch.ones(ds))

    def forward(
        self,
        x: torch.Tensor,
        state: torch.Tensor | None = None,
        doc: torch.Tensor | None = None,
    ) -> tuple[torch.Tensor, torch.Tensor]:
        c = self.c
        B, T, _ = x.shape
        h, ds = c.q_heads, c.d_state
        dev = x.device
        C = min(self.CHUNK, max(1, T // 2))
        if T % C:
            raise ValueError(
                f"sequence length {T} must be a multiple of chunk {C}"
            )
        nc = T // C
        sh = (B, nc, C, h, ds)
        # The MATMUL inputs stay in the model dtype. AMX bf16 already
        # accumulates into fp32 in hardware, so upcasting q/k/v forgoes the
        # tile unit and buys nothing.
        q = self.wq(x).reshape(sh).permute(0, 1, 3, 2, 4)
        k = self.wk(x).reshape(sh).permute(0, 1, 3, 2, 4)
        v = self.wv(x).reshape(sh).permute(0, 1, 3, 2, 4)

        la = log_sigmoid(_acc(self.wg(x)))
        if doc is not None:
            # A near-zero decay at a document start resets the state: every
            # term that reaches back past it carries this factor, so both the
            # intra-chunk rel = exp(L_t - L_j) and the chunk-level scan are
            # handled by this one line -- no separate cross-chunk logic.
            start = torch.zeros_like(doc, dtype=torch.bool)
            start[:, 1:] = doc[:, 1:] != doc[:, :-1]
            la = torch.where(
                start[..., None],
                torch.full((), DOC_RESET, dtype=la.dtype, device=la.device),
                la,
            )
        la = la.reshape(B, nc, C, h).permute(0, 1, 3, 2)
        L = la.cumsum(-1)  # within chunk, <= 0
        Lc = L[..., -1]  # [B, nc, h]

        # intra-chunk: score(t,j) = (q_t . k_j) * exp(L_t - L_j), t >= j
        dL = L[..., :, None] - L[..., None, :]
        rel = torch.exp(dL.clamp(max=0.0)).to(q.dtype)
        i = torch.arange(C, device=dev)
        causal = i[:, None] >= i[None, :]
        sc = (q @ k.transpose(-1, -2)) * rel
        o = torch.where(
            causal, sc, torch.zeros((), dtype=sc.dtype, device=dev)
        ) @ v

        # each chunk's own contribution to the state
        dk = k * torch.exp(Lc[..., None] - L).to(q.dtype)[..., None]
        Bc = dk.transpose(-1, -2) @ v  # [B, nc, h, ds, ds]

        # the scan, as one matmul over the chunk axis
        G = Lc.cumsum(1)  # [B, nc, h]
        Gm1 = G - Lc  # G shifted right
        j_lt_c = (
            torch.arange(nc, device=dev)[:, None]
            > torch.arange(nc, device=dev)[None, :]
        )
        Wt = torch.exp(
            (Gm1[:, :, None, :] - G[:, None, :, :]).clamp(max=0.0)
        )
        Wt = torch.where(
            j_lt_c[None, :, :, None],
            Wt,
            torch.zeros((), dtype=Wt.dtype, device=dev),
        ).to(q.dtype)
        Bf = Bc.permute(0, 2, 1, 3, 4).reshape(B, h, nc, ds * ds)
        S_prev = Wt.permute(0, 3, 1, 2) @ Bf  # [B, h, nc, ds*ds]
        S_prev = S_prev.reshape(B, h, nc, ds, ds).permute(0, 2, 1, 3, 4)
        if state is not None:
            S_prev = S_prev + torch.exp(Gm1)[..., None, None] * state[:, None]

        o = o + (q * torch.exp(L).to(q.dtype)[..., None]) @ S_prev

        tail = torch.exp(
            (G[:, -1:, None, :] - G[:, None, :, :]).clamp(max=0.0)
        )
        S_out = (
            tail.to(q.dtype).permute(0, 3, 1, 2) @ Bf
        )[:, :, 0].reshape(B, h, ds, ds)
        if state is not None:
            S_out = S_out + torch.exp(G[:, -1])[..., None, None] * state

        # Normalise in float32 like the rest of this layer: under bfloat16 the
        # error against the float64 reference doubled, because the readout
        # divides by the RMS of a 32-element vector.
        o = _acc(o.permute(0, 1, 3, 2, 4))  # [B, nc, C, h, ds]
        o = o * torch.rsqrt(o.pow(2).mean(-1, keepdim=True) + c.rms_eps)
        o = (o * _acc(self.no_weight)).reshape(B, T, h * ds)
        return self.wo(o.to(x.dtype)), S_out
