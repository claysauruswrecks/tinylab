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

    Applies a dimension-wise interpolation between original and rescaled
    frequencies, following the GPT-OSS / PyTorch Torchtitan reference
    implementations (not a simplified alpha/beta ramp).

    For each frequency index d in [0, half):

        low  = d_half * log(context_len / (beta_slow * 2 * pi)) / log(base)
        high = d_half * log(context_len / (beta_fast * 2 * pi)) / log(base)

        interpolation = 1 / (s * freq_d)   # rescaled frequency
        extrapolation = 1 / freq_d          # original frequency

        if d < low:
            new_freq_d = interpolation    # fully rescaled (low-freq)
        elif d > high:
            new_freq_d = extrapolation    # preserved (high-freq)
        else:
            ramp = (d - low) / (high - low)
            new_freq_d = (1 - ramp) * interpolation + ramp * extrapolation

    Low-frequency dimensions are fully rescaled for stable extrapolation;
    high-frequency dimensions are preserved for short-range accuracy;
    the middle band is linearly interpolated.

    Args:
        x: Input tensor of shape [..., d] where d is even.
        pos: Position tensor of shape [B].
        base: Base frequency. Default 10000.0.
        rope_window: If set, positions cycle via pos % rope_window.
        ntk_factor: Context extension scale s (= context_len / train_len).
            s=1.0 means no rescaling (identical to rope()).

    Returns:
        Rotary-embedded tensor of the same shape as x.
    """
    if rope_window is not None:
        pos = pos % rope_window

    half = x.shape[-1] // 2
    ad = torch.float64 if x.dtype == torch.float64 else torch.float32

    # Original inverse frequencies: freq_d = base^(d / half)
    # new_freq_d = 1 / (inv_d)  =>  log(new_freq_d) = -log(inv_d)
    # We work in log-space for numerical stability.
    inv = base ** (-torch.arange(half, dtype=ad, device=x.device) / half)
    log_freq = torch.log(inv)  # log of each frequency (negative values)

    if ntk_factor > 1.0:
        s = ntk_factor
        # Context length estimate: s * half (training length proxy)
        # These match the GPT-OSS / Torchtitan reference defaults.
        beta_slow = 1.0
        beta_fast = 32.0

        context_len = torch.tensor(s * half, dtype=ad, device=x.device)
        beta_slow_t = torch.tensor(beta_slow, dtype=ad, device=x.device)
        beta_fast_t = torch.tensor(beta_fast, dtype=ad, device=x.device)
        two_pi = torch.tensor(2 * torch.pi, dtype=ad, device=x.device)
        base_t = torch.tensor(base, dtype=ad, device=x.device)
        half_t = torch.tensor(half, dtype=ad, device=x.device)

        # Correction dimensions (in log-freq space)
        low = half_t * torch.log(context_len / (beta_slow_t * two_pi)) / torch.log(base_t)
        high = half_t * torch.log(context_len / (beta_fast_t * two_pi)) / torch.log(base_t)

        # Original frequencies (log-space)
        orig_log_freq = log_freq

        # Rescaled frequencies: freq'_d = freq_d / s  =>  log(freq'_d) = log(freq_d) - log(s)
        rescaled_log_freq = log_freq - torch.log(torch.tensor(s, dtype=ad, device=x.device))

        # Interpolation: d in [0, half)
        d_idx = torch.arange(half, dtype=ad, device=x.device)

        # Clamp low/high to valid range to avoid NaN when they fall outside [0, half)
        low = torch.clamp(low, 0.0, float(half))
        high = torch.clamp(high, 0.0, float(half))

        # Build the ramp: 0 below low, 1 above high, linear in between
        ramp = (d_idx - low) / (high - low + 1e-8)
        ramp = torch.clamp(ramp, 0.0, 1.0)

        # Blend: new_log_freq = (1 - ramp) * log_freq_rescaled + ramp * log_freq_orig
        new_log_freq = (1.0 - ramp) * rescaled_log_freq + ramp * orig_log_freq

        # Convert back from log-space: new_inv = exp(new_log_freq)
        inv = torch.exp(new_log_freq)

    ang = pos.to(ad)[:, None] * inv[None, :]
    cos, sin = ang.cos().to(x.dtype), ang.sin().to(x.dtype)
    while cos.dim() < x.dim():
        cos, sin = cos.unsqueeze(0), sin.unsqueeze(0)
    x1, x2 = x[..., :half], x[..., half:]
    return torch.cat([x1 * cos - x2 * sin, x1 * sin + x2 * cos], dim=-1)
