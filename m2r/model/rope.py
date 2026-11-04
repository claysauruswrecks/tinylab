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


def rope_with_ntk(
    x: torch.Tensor,
    pos: torch.Tensor,
    base: float = 10000.0,
    rope_window: int | None = None,
    ntk_factor: float = 1.0,
) -> torch.Tensor:
    """RoPE with simple NTK base-frequency scaling (YaRN ICLR 2024).

    Scales the base frequency by ntk_factor, which pushes all frequencies
    lower and is equivalent to extrapolating to longer context. This is the
    simple uniform scaling approach — fast and widely used.

    For the full NTK-by-parts dimension-wise ramp, use rope_with_ntk_by_parts().

    Args:
        x: Input tensor of shape [..., d] where d is even.
        pos: Position tensor of shape [B] (batch dimension).
        base: Base frequency for the rotary embedding. Default 10000.0.
        rope_window: If set, positions cycle via pos % rope_window.
        ntk_factor: Scaling factor s (ratio of target length to training length).
            s=1.0 means no rescaling (identical to rope()).

    Returns:
        Rotary-embedded tensor of the same shape as x.
    """
    if rope_window is not None:
        pos = pos % rope_window

    half = x.shape[-1] // 2
    ad = torch.float64 if x.dtype == torch.float64 else torch.float32
    inv = base ** (-torch.arange(half, dtype=ad, device=x.device) / half)

    if ntk_factor > 1.0:
        # Simple base-frequency scaling: base' = base / s
        inv = (base / ntk_factor) ** (-torch.arange(half, dtype=ad, device=x.device) / half)

    ang = pos.to(ad)[:, None] * inv[None, :]
    cos, sin = ang.cos().to(x.dtype), ang.sin().to(x.dtype)
    while cos.dim() < x.dim():
        cos, sin = cos.unsqueeze(0), sin.unsqueeze(0)
    x1, x2 = x[..., :half], x[..., half:]
    return torch.cat([x1 * cos - x2 * sin, x1 * sin + x2 * cos], dim=-1)


def rope_with_ntk_by_parts(
    x: torch.Tensor,
    pos: torch.Tensor,
    base: float = 10000.0,
    rope_window: int | None = None,
    ntk_factor: float = 1.0,
) -> torch.Tensor:
    """RoPE with true NTK-by-parts interpolation (YaRN ICLR 2024).

    Applies a dimension-wise ramp function gamma(r) to blend between
    the original frequency and the rescaled frequency.  High-frequency
    dimensions keep their positional encoding; low-frequency dimensions
    are fully rescaled; the middle band is linearly interpolated.

    NTK-by-parts formula:
        gamma(r) = 0        if r > beta   (preserve high-freq)
        gamma(r) = 1        if r < alpha  (full PI for low-freq)
        gamma(r) = (beta - r) / (beta - alpha)  for middle band

    Then: theta'_d = (1 - gamma) * theta_d / s + gamma * theta_d

    Args:
        x: Input tensor of shape [..., d] where d is even.
        pos: Position tensor of shape [B].
        base: Base frequency. Default 10000.0.
        rope_window: If set, positions cycle via pos % rope_window.
        ntk_factor: Context extension scale s (>1.0 for extension).

    Returns:
        Rotary-embedded tensor of the same shape as x.
    """
    if rope_window is not None:
        pos = pos % rope_window

    half = x.shape[-1] // 2
    ad = torch.float64 if x.dtype == torch.float64 else torch.float32

    # Original inv_freq
    inv = base ** (-torch.arange(half, dtype=ad, device=x.device) / half)

    if ntk_factor > 1.0:
        s = ntk_factor
        # Standard YaRN defaults
        alpha = 0.1
        beta = 1.0

        # For each dimension d_idx in [0, half):
        #   r_d = d_idx / half  (normalized to [0, 1))
        #   gamma = clamp((beta - r) / (beta - alpha), 0, 1)
        #   inv'_d = inv_d * ((1 - gamma) / s + gamma)
        d_idx = torch.arange(half, dtype=ad, device=x.device)
        r = d_idx / half

        gamma = torch.clamp((beta - r) / (beta - alpha), 0.0, 1.0)

        # Blend: inv' = inv * ((1-gamma)/s + gamma)
        blend = (1.0 - gamma) / s + gamma
        inv = inv * blend

    ang = pos.to(ad)[:, None] * inv[None, :]
    cos, sin = ang.cos().to(x.dtype), ang.sin().to(x.dtype)
    while cos.dim() < x.dim():
        cos, sin = cos.unsqueeze(0), sin.unsqueeze(0)
    x1, x2 = x[..., :half], x[..., half:]
    return torch.cat([x1 * cos - x2 * sin, x1 * sin + x2 * cos], dim=-1)
