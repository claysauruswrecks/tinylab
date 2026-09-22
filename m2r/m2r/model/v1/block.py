"""V1 Block — mirrors v0 Block but uses v1 components.

Architecture per block:
    x -> RMSNorm -> mixer (BandedSWA or VectorizedLIN) -> +
        -> RMSNorm -> BottleneckFFN -> +
        -> output

QK normalization is applied within BandedSWA after projection but before
the SDPA dot product. VectorizedLinearAttention does not use dot products
(linear attention), so QKNorm is not applicable there.

BottleneckFFN replaces the dense GLU-MLP but preserves the same input/output
shape [B, T, d_model], with a smaller latent dimension to reduce parameters.
"""
from __future__ import annotations

import torch
import torch.nn as nn

from ...config import ModelConfig
from ..mlp import RMSNorm
from .banded_swa import BandedSlidingWindowAttention
from .vectorized_lin import VectorizedLinearAttention
from .bottleneck_ffn import BottleneckFFN
from .qk_norm import QKNorm
from .config import V1Config


class V1Block(nn.Module):
    """A single M2R v1 block: RMSNorm + mixer + BottleneckFFN.

    The mixer is either BandedSlidingWindowAttention or
    VectorizedLinearAttention depending on `kind`. MoE is not supported
    in v1 (the bottleneck FFN replaces the dense GLU-MLP; MoEMLP was
    removed per V1Config defaults).

    Args:
        c: V1Config (or any ModelConfig-compatible config).
        kind: "banded_swa" or "vectorized_lin".
    """

    def __init__(self, c: V1Config, kind: str) -> None:
        super().__init__()
        self.kind = kind

        # Pre-attention normalization (same as v0).
        self.n1 = RMSNorm(c.d_model, c.rms_eps)
        # Pre-MLP normalization (same as v0).
        self.n2 = RMSNorm(c.d_model, c.rms_eps)

        # Mixer with optional QK normalization.
        # For banded_swa: QKNorm is applied after projection but before SDPA.
        # For vectorized_lin: QKNorm is not applicable (linear attention,
        # no dot product between Q and K).
        if kind == "banded_swa":
            qkn = QKNorm(c, eps=c.qk_norm_eps) if c.qk_norm else None
            self.mixer = BandedSlidingWindowAttention(c, qkn=qkn)
        elif kind == "vectorized_lin":
            self.mixer = VectorizedLinearAttention(c)
        else:
            raise ValueError(f"unknown v1 kind: {kind!r}")

        # Bottleneck FFN replaces the dense GLU-MLP.
        # latent_dim = d_model // 2 by default (128 for d_model=256).
        self.ffn = BottleneckFFN(c, latent_dim=c.latent_dim)

    def forward(
        self,
        x: torch.Tensor,
        mask: torch.Tensor | None = None,
        doc: torch.Tensor | None = None,
        aux: list[torch.Tensor] | None = None,
    ) -> torch.Tensor:
        """Forward pass through the v1 block.

        Args:
            x: Token embeddings [B, T, d_model].
            mask: Unused by banded_swa (mask is computed internally).
                  Passed for interface compatibility with v0.
            doc: Document IDs [B, T] for document isolation.
            aux: Unused in v1 (kept for interface compatibility).

        Returns:
            Output tensor [B, T, d_model].
        """
        # Pre-attention normalization.
        h = self.n1(x)

        # Mixer: BandedSWA returns [B, T, d] directly.
        # VectorizedLIN returns (output, state); discard state here.
        if self.kind == "banded_swa":
            x = x + self.mixer(h, mask, doc)
        else:
            x = x + self.mixer(h, None, doc)[0]

        # Pre-MLP normalization + Bottleneck FFN (has its own residual).
        x = x + self.ffn(self.n2(x))

        return x
