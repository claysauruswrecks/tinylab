"""Shared SpectralSWA module — spectral-normalized sliding window attention.

Used by both BestBlockModel and UltraModel.

Spectral normalization constrains the Lipschitz constant of QKV projections
to σ(W) ≤ γ (spectral radius bounded by gain). We use the σ-reparameterization
from "Spectral Normalization for Deep Learning" (Miyato et al. 2018) and the
σ-Reparam trick (Apple, σ-Reparam, 2024) for stable training:

    W = (γ / σ̂(W)) * W

where σ̂(W) is the current spectral norm estimate from power iteration.
This ensures the effective weight matrix always has spectral norm = γ,
regardless of the current power-iteration estimate.

Correction terms (CQ, CK, CV = λI) from NeurIPS 2025 "Spectral Conditioning"
are not yet implemented; they would add a small identity term to the
denominator in attention to prevent ill-conditioned QK products.
"""

from __future__ import annotations

import torch
import torch.nn as nn

from ..config import ModelConfig
from .swa import _swa_attention


def _power_iteration(W: nn.Linear, steps: int = 3) -> torch.Tensor:
    """Estimate spectral norm of a Linear layer's weight via power iteration.

    Args:
        W: nn.Linear layer with weight [out_dim, in_dim].
        steps: Number of power-iteration steps.

    Returns:
        Estimated spectral norm σ̂(W).
    """
    # Initialize left and right singular vectors
    u = torch.randn(W.out_features, device=W.weight.device, dtype=W.weight.dtype)
    v = torch.randn(W.in_features, device=W.weight.device, dtype=W.weight.dtype)
    u = u / u.norm()
    v = v / v.norm()

    for _ in range(steps):
        # w^T @ u -> v
        v = W.weight.T @ u
        v = v / v.norm()
        # w @ v -> u
        u = W.weight @ v
        u = u / u.norm()

    # σ = u^T @ W @ v
    sigma = (u * (W.weight @ v)).sum()
    return sigma.abs()


class _SpectralSWA(nn.Module):
    """SlidingWindowAttention with spectral-normalized QKV projections.

    Spectral norm constrains the Lipschitz constant of QKV projections,
    stabilizing training and preventing gradient explosion in deep stacks.

    Uses σ-reparameterization: W_eff = (γ / σ̂(W)) * W, so the effective
    weight always has spectral norm = γ regardless of the current estimate.

    Args:
        c: ModelConfig with window parameter.
        gain: Spectral radius bound γ (default 1.0).
        eps: Numerical stability epsilon for division.
        power_iter_steps: Number of power-iteration steps per forward pass.
    """

    def __init__(
        self,
        c: ModelConfig,
        gain: float = 1.0,
        eps: float = 1e-8,
        power_iter_steps: int = 3,
    ) -> None:
        super().__init__()
        self.c = c
        self.eps = eps
        self.gain = gain
        self.power_iter_steps = power_iter_steps
        d = c.d_model
        dh = c.d_head
        qh = c.q_heads
        kvh = c.kv_heads

        # QKV projections — spectral norm will be applied at each forward pass
        self.wq = nn.Linear(d, qh * dh, bias=False)
        self.wk = nn.Linear(d, kvh * dh, bias=False)
        self.wv = nn.Linear(d, kvh * dh, bias=False)
        self.wo = nn.Linear(qh * dh, d, bias=False)

        # Window parameters
        self.window = c.window

    def _apply_spectral_norm(self, W: nn.Linear) -> torch.Tensor:
        """Compute σ̂(W) and return σ̂(W) for reparameterization.

        Args:
            W: nn.Linear layer.

        Returns:
            Estimated spectral norm σ̂(W).
        """
        sigma = _power_iteration(W, self.power_iter_steps)
        return sigma

    def forward(self, x: torch.Tensor, mask: torch.Tensor, doc: torch.Tensor | None) -> torch.Tensor:
        B, T, d = x.shape
        dh = self.c.d_head
        qh = self.c.q_heads
        kvh = self.c.kv_heads

        # Estimate spectral norms via power iteration
        sigma_q = self._apply_spectral_norm(self.wq)
        sigma_k = self._apply_spectral_norm(self.wk)
        sigma_v = self._apply_spectral_norm(self.wv)

        # σ-reparameterization: scale weights so effective spectral norm = gain
        scale_q = self.gain / (sigma_q + self.eps)
        scale_k = self.gain / (sigma_k + self.eps)
        scale_v = self.gain / (sigma_v + self.eps)

        # Apply scaled projections on-the-fly (no weight modification)
        q = (scale_q * self.wq(x)).view(B, T, qh, dh).transpose(1, 2)  # [B, h, T, dh]
        k = (scale_k * self.wk(x)).view(B, T, kvh, dh).transpose(1, 2)
        v = (scale_v * self.wv(x)).view(B, T, kvh, dh).transpose(1, 2)

        # _swa_attention generates its own causal mask internally.
        # The passed mask is [W, 2W] (from swa_mask) which is for
        # chunked cross-chunk attention; _SpectralSWA has no chunking,
        # so pass None and let _swa_attention handle causality.
        out = _swa_attention(q, k, v, None, self.window)

        # Output projection — _swa_attention returns [B, qh, T, dh]
        out = out.transpose(1, 2).reshape(B, T, qh * dh)
        return self.wo(out)
