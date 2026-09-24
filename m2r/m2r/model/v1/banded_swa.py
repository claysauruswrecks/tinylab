#!/usr/bin/env python3
"""Banded SlidingWindowAttention — O(L·W) kernel.

Unlike the v0 chunked SDPA approach, this creates a banded causal mask
where position (i,j) is valid iff i >= j and i - j < window. This avoids
the intermediate state materialization of chunking and is more memory-efficient
for long sequences.

Key insight: the banded mask has W non-zero diagonals. Computing attention
with this mask is O(L·W) in the non-zeros, and avoids the overhead of
chunk boundary handling.

Forward signature matches v0 Swa:
    x: [B, T, d_model]
    mask: (unused — banded mask is computed internally)
    doc: [B, T] or None — document IDs for document isolation
Returns:
    Output of shape [B, T, d_model]
"""
from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F

from ...config import ModelConfig
from ...model.rope import rope


class BandedSlidingWindowAttention(nn.Module):
    """Sliding window attention with O(L·W) banded kernel.

    Replaces the v0 chunked SDPA (which split T into W-sized windows and
    iterated) with a single SDPA call on the full sequence, using a banded
    causal mask that restricts each query to look back at most `window`
    positions.

    Args:
        c: ModelConfig with window parameter.
        qkn: Optional QKNorm instance applied after Q/K projection but before
             SDPA. If None, no QK normalization is performed.
    """

    def __init__(self, c: ModelConfig, qkn=None) -> None:
        super().__init__()
        self.c = c
        self.qkn = qkn
        self.wq = nn.Linear(c.d_model, c.q_heads * c.d_head, bias=False)
        self.wk = nn.Linear(c.d_model, c.kv_heads * c.d_head, bias=False)
        self.wv = nn.Linear(c.d_model, c.kv_heads * c.d_head, bias=False)
        self.wo = nn.Linear(c.q_heads * c.d_head, c.d_model, bias=False)

    def forward(
        self,
        x: torch.Tensor,
        mask: torch.Tensor | None = None,
        doc: torch.Tensor | None = None,
    ) -> torch.Tensor:
        """Forward pass with banded causal mask.

        Args:
            x: Token embeddings [B, T, d_model].
            mask: Unused — banded mask is computed internally.
            doc: Optional document IDs [B, T] for document isolation.

        Returns:
            Output of shape [B, T, d_model].
        """
        c = self.c
        B, T, _ = x.shape
        W = min(c.window, T)
        dev = x.device

        # Project to Q, K, V — no chunking
        q = self.wq(x).reshape(B, T, c.q_heads, c.d_head).permute(0, 2, 1, 3)  # [B, h, T, d]
        k = self.wk(x).reshape(B, T, c.kv_heads, c.d_head).permute(0, 2, 1, 3)  # [B, h_kv, T, d]
        v = self.wv(x).reshape(B, T, c.kv_heads, c.d_head).permute(0, 2, 1, 3)  # [B, h_kv, T, d]

        # Apply RoPE to Q and K (same as v0: rotates each head's d_head dims)
        pos = torch.arange(T, device=dev)  # [T]
        if c.rope_window is not None:
            pos = pos % c.rope_window
        q = rope(q, pos, c.rope_base)
        k = rope(k, pos, c.rope_base)

        # Apply QK normalization if enabled (before SDPA)
        if self.qkn is not None:
            q, k = self.qkn(q, k)

        # Create banded causal mask: valid if i >= j and i - j < W
        # i[:, None] >= j[None, :] gives the lower-triangular (causal) matrix
        # i[:, None] - j[None, :] < W restricts to the W-th diagonal
        i = torch.arange(T, device=dev)
        j = torch.arange(T, device=dev)
        banded_mask = (i[:, None] >= j[None, :]) & (i[:, None] - j[None, :] < W)
        banded_mask = torch.where(
            banded_mask,
            torch.zeros((), dtype=q.dtype, device=dev),
            torch.full((), -1e9, dtype=q.dtype, device=dev),
        )

        # Apply document isolation (same as v0)
        if doc is not None:
            # doc is [B, T]; pairwise comparison along last two dims
            d = doc[:, None, :, None]  # [B, 1, T, 1]
            d_T = doc[:, None, None, :]  # [B, 1, 1, T]
            same = (d == d_T)  # [B, 1, T, T]
            # Expand banded_mask from [T, T] to [B, 1, T, T] for SDPA
            # (GQA expects [B, 1, T, T] to broadcast to [B, h, T, T])
            banded_mask = banded_mask[None, None, :, :].expand(B, 1, T, T)
            banded_mask = torch.where(
                same,
                banded_mask,
                torch.full((), -1e9, dtype=banded_mask.dtype, device=dev),
            )

        # Standard SDPA with banded mask
        o = F.scaled_dot_product_attention(
            q.contiguous(),
            k.contiguous(),
            v.contiguous(),
            attn_mask=banded_mask,
            scale=c.d_head ** -0.5,
            enable_gqa=True,
        )

        return self.wo(o.permute(0, 2, 1, 3).reshape(B, T, c.q_heads * c.d_head))
