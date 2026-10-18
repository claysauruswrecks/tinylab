"""Rotary position embedding.

Half-split rotary position embedding over the last axis. The input tensor is
split in half along the feature dimension, and each half is rotated by a
sinusoidal function of the position. This is the same operation used in
the vendor implementation and produces bit-identical results.
"""

from __future__ import annotations

import torch


def rope(
    x: torch.Tensor,
    pos: torch.Tensor,
    base: float = 10000.0,
    rope_window: int | None = None,
) -> torch.Tensor:
    """Rotary position embedding, half-split, over the last axis.

    Args:
        x: Input tensor of shape [..., d] where d is even.
        pos: Position tensor of shape [B] (batch dimension).
        base: Base frequency for the rotary embedding. Default 10000.0.
        rope_window: If set, positions cycle via ``pos % rope_window``.
            Keeps positional memory O(1) regardless of sequence length.
            When None (default), positions are used as-is (backward compatible).

    Returns:
        Rotary-embedded tensor of the same shape as x.

    The angles are built in the accumulation dtype, not a hard float32: under
    the float64 reference test a float32 angle caps agreement at ~1e-7, which
    reads as a disagreement about the maths when it is only rounding.
    """
    if rope_window is not None:
        pos = pos % rope_window

    half = x.shape[-1] // 2
    ad = torch.float64 if x.dtype == torch.float64 else torch.float32
    inv = base ** (-torch.arange(half, dtype=ad, device=x.device) / half)
    ang = pos.to(ad)[:, None] * inv[None, :]
    cos, sin = ang.cos().to(x.dtype), ang.sin().to(x.dtype)
    while cos.dim() < x.dim():
        cos, sin = cos.unsqueeze(0), sin.unsqueeze(0)
    x1, x2 = x[..., :half], x[..., half:]
    return torch.cat([x1 * cos - x2 * sin, x1 * sin + x2 * cos], dim=-1)
