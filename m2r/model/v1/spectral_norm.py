#!/usr/bin/env python3
"""Spectral norm for M2R v1 weight matrices.

Applies spectral normalization to weight matrices to bound the Lipschitz
constant, improving training stability.

Spectral norm constrains the largest singular value of a weight matrix
to be <= max_val (default: 1.0), preventing gradients from exploding
and making optimization more stable.

PyTorch's spectral_norm stores:
  weight_orig — the original weight before normalization
  weight_u — left singular vector (out_features,)
  weight_v — right singular vector (in_features,)
  weight — computed as weight_orig / sigma (where sigma = max singular value)

Usage:
    layer = spectral_normed_linear(in_features, out_features, max_val=1.0)
    # or for an existing layer:
    layer = spectral_norm(layer, name='weight')
"""

from __future__ import annotations

import torch
import torch.nn as nn
from torch.nn.utils import spectral_norm


def spectral_normed_linear(
    in_features: int,
    out_features: int,
    bias: bool = True,
    max_val: float = 1.0,
) -> nn.Linear:
    """Create a Linear layer with spectral normalization.

    Args:
        in_features: Input dimension.
        out_features: Output dimension.
        bias: Whether to include bias.
        max_val: Maximum singular value (Lipschitz constant). Default 1.0.

    Returns:
        Spectrally-normalized Linear layer.
    """
    layer = nn.Linear(in_features, out_features, bias=bias)
    layer = spectral_norm(layer, name="weight", n_power_iterations=1)

    # PyTorch's spectral_norm stores:
    #   weight_orig — the original pre-normalization weight
    #   weight_u — left singular vector (out_features,)
    #   weight_v — right singular vector (in_features,)
    # The max singular value is: weight_u^T @ weight_orig @ weight_v
    with torch.no_grad():
        sigma = (layer.weight_u @ (layer.weight_orig @ layer.weight_v)).item()
        if sigma > max_val:
            layer.weight_orig.data *= max_val / sigma

    return layer


def apply_spectral_norm(layer: nn.Linear, max_val: float = 1.0) -> nn.Linear:
    """Apply spectral normalization to an existing Linear layer.

    Args:
        layer: A nn.Linear layer.
        max_val: Maximum singular value. Default 1.0.

    Returns:
        A new Linear layer with spectral normalization.
    """
    return spectral_normed_linear(
        layer.in_features,
        layer.out_features,
        bias=layer.bias is not None,
        max_val=max_val,
    )
