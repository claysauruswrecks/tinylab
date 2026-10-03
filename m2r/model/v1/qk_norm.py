#!/usr/bin/env python3
"""QK normalization for M2R v1 attention layers.

Normalizes Q and K before the dot product to improve training stability.
Uses per-head RMSNorm on the query and key vectors.

This is one of the key v1 improvements from the crash notes. It helps
stabilize the attention scores by constraining the magnitude of Q and K
before the dot product, which reduces the variance of the softmax input.

Forward usage (in attention modules):
    q, k = qk_norm(q, k)  # after projection, before SDPA/dot product
"""
from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F

from ...config import ModelConfig


class QKNorm(nn.Module):
    """Per-head RMSNorm on Q and K before attention dot product.

    Applies per-channel gains to normalize Q and K vectors independently
    per head, improving training stability by constraining attention score
    magnitudes.

    Args:
        c: ModelConfig with q_heads and kv_heads.
        eps: RMSNorm epsilon for numerical stability (default: 1e-6).
    """

    def __init__(self, c: ModelConfig, eps: float = 1e-6) -> None:
        super().__init__()
        self.eps = eps
        # Per-channel gains for each head: shape [q_heads, d_head] / [kv_heads, d_head]
        # This allows each (head, channel) pair to have its own learnable scaling.
        self.q_gain = nn.Parameter(torch.ones(c.q_heads, c.d_head))
        self.k_gain = nn.Parameter(torch.ones(c.kv_heads, c.d_head))

    def forward(
        self, q: torch.Tensor, k: torch.Tensor
    ) -> tuple[torch.Tensor, torch.Tensor]:
        """Normalize Q and K before attention.

        Args:
            q: Query tensor of shape [B, h, T, d_head]
            k: Key tensor of shape [B, h_kv, T, d_head]

        Returns:
            Tuple of (normalized_q, normalized_k), same shapes as inputs.
        """
        # Use F.rms_norm on the last dim with no gain, then apply per-head
        # per-channel gain. reshape gain from [h, d] → [1, h, 1, d] to
        # broadcast with [B, h, T, d] (aligned from right: d matches d,
        # 1 broadcasts over T, h matches h, 1 broadcasts over B).
        q = F.rms_norm(q, (q.shape[-1],), None, self.eps)
        q = q * self.q_gain.reshape(1, q.shape[1], 1, q.shape[3]).to(q.dtype)

        k = F.rms_norm(k, (k.shape[-1],), None, self.eps)
        k = k * self.k_gain.reshape(1, k.shape[1], 1, k.shape[3]).to(k.dtype)

        return q, k
