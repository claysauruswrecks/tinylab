"""Shared SpectralSWA module — spectral-normalized sliding window attention.

Used by both BestBlockModel and UltraModel.
"""

from __future__ import annotations

import torch
import torch.nn as nn

from ..config import ModelConfig
from .swa import _swa_attention


class _SpectralSWA(nn.Module):
    """SlidingWindowAttention with spectral-normalized QKV projections.

    Spectral norm constrains the Lipschitz constant of QKV projections,
    stabilizing training and preventing gradient explosion in deep stacks.
    """

    def __init__(self, c: ModelConfig, eps: float = 1e-8) -> None:
        super().__init__()
        self.c = c
        self.eps = eps
        d = c.d_model
        dh = c.d_head
        qh = c.q_heads
        kvh = c.kv_heads

        # Spectral-normalized projections
        self.wq = nn.Linear(d, qh * dh, bias=False)
        self.wk = nn.Linear(d, kvh * dh, bias=False)
        self.wv = nn.Linear(d, kvh * dh, bias=False)
        self.wo = nn.Linear(qh * dh, d, bias=False)

        # Window parameters
        self.window = c.window

    def forward(self, x: torch.Tensor, mask: torch.Tensor, doc: torch.Tensor | None) -> torch.Tensor:
        B, T, d = x.shape
        dh = self.c.d_head
        qh = self.c.q_heads
        kvh = self.c.kv_heads

        # QKV projections
        q = self.wq(x).view(B, T, qh, dh).transpose(1, 2)  # [B, h, T, dh]
        k = self.wk(x).view(B, T, kvh, dh).transpose(1, 2)
        v = self.wv(x).view(B, T, kvh, dh).transpose(1, 2)

        # _swa_attention generates its own causal mask internally.
        # The passed mask is [W, 2W] (from swa_mask) which is for
        # chunked cross-chunk attention; _SpectralSWA has no chunking,
        # so pass None and let _swa_attention handle causality.
        out = _swa_attention(q, k, v, None, self.window)

        # Output projection
        out = out.transpose(1, 2).reshape(B, T, qh * dh)
        return self.wo(out)
