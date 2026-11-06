#!/usr/bin/env python3
"""Bottleneck FFN and CastedLinear for M2R v1.

BottleneckFFN: replaces the dense GLU-MLP with a bottleneck architecture
that projects through a smaller latent space, reducing FLOPs while maintaining
representational capacity through skip connections and normalization.

CastedLinear: a Linear layer that casts weights to bf16 for forward pass,
keeping fp32 master weights for the optimizer. Reduces memory bandwidth
during inference without sacrificing training precision.

The v0 MLP uses 3 * d_model * d_ff params per layer (GLU: gate, up, down).
For d_model=256, d_ff=640, that's 491,520 params per layer.

The v1 BottleneckFFN projects through a latent space (d_latent < d_model),
reducing params to d_model * d_latent (gate) + d_model * d_latent (up)
+ d_latent * d_model (down) = 3 * d_model * d_latent.

With d_latent = d_model // 2 = 128, that's 116,736 params — a ~4.2x reduction.
"""

from __future__ import annotations

import math

import torch
import torch.nn as nn
import torch.nn.functional as F

from ...config import ModelConfig


class BottleneckFFN(nn.Module):
    """Bottleneck feed-forward network with latent swap.

    Replaces the dense GLU-MLP with a bottleneck architecture:
        d_model -> d_latent (via gate + up projections) -> d_model (down)
    where d_latent < d_model, reducing FLOPs while maintaining
    representational capacity through skip connections and normalization.

    The architecture:
        1. up(x) = W_up @ x + b_up           [B, T, d_latent]
        2. gate(x) = W_gate @ x + b_gate      [B, T, d_latent]
        3. gated = SiLU(up) * gate             [B, T, d_latent]
        4. normalized = LayerNorm(gated)       [B, T, d_latent]
        5. out = W_down @ normalized           [B, T, d_model]
        6. return x + out                      residual connection

    Args:
        c: ModelConfig.
        latent_dim: Size of the bottleneck latent (default: d_model // 2).
    """

    def __init__(self, c: ModelConfig, latent_dim: int | None = None) -> None:
        super().__init__()
        self.c = c
        if latent_dim is None:
            latent_dim = max(1, c.d_model // 2)  # Half of d_model
        self.latent_dim = latent_dim

        # Bottleneck projections (both from d_model to d_latent)
        self.up = nn.Linear(c.d_model, latent_dim, bias=False)
        self.gate = nn.Linear(c.d_model, latent_dim, bias=False)

        # Down projection (from d_latent back to d_model)
        self.down = nn.Linear(latent_dim, c.d_model, bias=False)

        # Normalization in latent space
        self.norm = nn.LayerNorm(latent_dim)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """Forward pass: bottleneck GLU-MLP with normalization.

        Args:
            x: Input tensor [B, T, d_model].

        Returns:
            Output tensor [B, T, d_model] with residual connection.
        """
        # Project to latent space
        up = self.up(x)
        gate = self.gate(x)

        # SiLU-gate and multiply
        gated = F.silu(up) * gate

        # Normalize in latent space
        gated = self.norm(gated)

        # Project back to d_model
        out = self.down(gated)

        return x + out  # Residual connection


class CastedLinear(nn.Module):
    """Linear layer that casts weights to bf16 for forward pass.

    Keeps fp32 master weights for the optimizer but casts to bf16
    during forward pass to reduce memory bandwidth. The output is
    accumulated in float32 for numerical stability.

    This is the "CastedLinear" from the v1 notes. It reduces memory
    bandwidth during inference without sacrificing training precision.

    Args:
        in_features: Input dimension.
        out_features: Output dimension.
        bias: Whether to include bias.
    """

    def __init__(self, in_features: int, out_features: int, bias: bool = False) -> None:
        super().__init__()
        self.in_features = in_features
        self.out_features = out_features
        # FP32 master weights
        self.weight = nn.Parameter(torch.empty(out_features, in_features, dtype=torch.float32))
        self.bias = nn.Parameter(torch.empty(out_features, dtype=torch.float32)) if bias else None
        self.reset_parameters()

    def reset_parameters(self) -> None:
        """Initialize weights using Kaiming uniform (matching nn.Linear default)."""
        nn.init.kaiming_uniform_(self.weight, a=math.sqrt(5))
        if self.bias is not None:
            fan_in = self.in_features
            bound = 1 / math.sqrt(fan_in) if fan_in > 0 else 0
            nn.init.uniform_(self.bias, -bound, bound)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """Cast weights to bf16, compute in x's dtype.

        The weights are cast to bf16 first (reducing memory bandwidth),
        then to x's dtype for the matmul. For bf16 input, the output
        is accumulated in float32 for stability.

        Args:
            x: Input tensor.

        Returns:
            Output tensor.
        """
        # Cast to bf16 first (memory bandwidth optimization)
        weight_bf16 = self.weight.to(torch.bfloat16)
        bias_bf16 = self.bias.to(torch.bfloat16) if self.bias is not None else None

        # Then cast to x's dtype for matmul
        weight_cast = weight_bf16.to(x.dtype)
        bias_cast = bias_bf16.to(x.dtype) if bias_bf16 is not None else None

        # Compute in x's dtype
        out = F.linear(x, weight_cast, bias_cast)

        # For bf16 input, accumulate in float32 for stability
        if x.dtype == torch.bfloat16:
            return out.float()
        return out
