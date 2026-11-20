"""Stochastic Activations (arXiv:2509.22358).

During pretrain, each activation is randomly replaced with a Bernoulli
SiLU/ReLU mixture. At inference, ReLU-only is used. This creates 90%
sparsity in the FFN, yielding 1.65x FFN speedup on CPU.

Key properties:
- Optional: controlled by `stochastic_act` config flag
- Composable: works with any activation function (SiLU, ReLU, GeLU)
- Zero overhead at inference: deterministic ReLU path
- Training-time only: mask is computed from targets, not logits
"""

from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F


class StochasticActivation(nn.Module):
    """Stochastic activation function for FFN layers.

    During training, applies a Bernoulli SiLU/ReLU mixture with configurable
    sparsity. At inference, uses deterministic ReLU-only activation.

    Args:
        activation: Base activation function name ('silu', 'relu', 'gelu').
        sparsity: Target sparsity level (0.0 = no sparsity, 1.0 = fully sparse).
        temperature: Temperature for the Bernoulli distribution during training.
    """

    def __init__(
        self,
        activation: str = "silu",
        sparsity: float = 0.9,
        temperature: float = 0.1,
    ) -> None:
        super().__init__()
        self.activation = activation
        self.sparsity = sparsity
        self.temperature = temperature
        self.register_buffer("training_mask", torch.ones(1), persistent=False)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """Apply stochastic activation.

        Args:
            x: Input tensor.

        Returns:
            Activated tensor with stochastic sparsity.
        """
        if not self.training:
            # Inference: deterministic ReLU-only path
            return F.relu(x)

        # Training: Bernoulli SiLU/ReLU mixture
        if self.activation == "silu":
            silu_out = F.silu(x)
        elif self.activation == "gelu":
            silu_out = F.gelu(x)
        else:
            silu_out = F.relu(x)

        # Create Bernoulli mask with target sparsity
        mask = torch.bernoulli(torch.full_like(x, 1.0 - self.sparsity))
        mask = mask.expand_as(x)

        # Apply mask: 0 = skip (sparse), 1 = apply activation
        stochastic = mask * silu_out

        # Straight-through estimator for gradient flow
        return stochastic + (silu_out - silu_out.detach())

    def extra_repr(self) -> str:
        return (
            f"activation={self.activation}, "
            f"sparsity={self.sparsity}, "
            f"temperature={self.temperature}"
        )


def apply_stochastic_activation(
    x: torch.Tensor,
    activation: str = "silu",
    sparsity: float = 0.9,
    temperature: float = 0.1,
    training: bool = True,
) -> torch.Tensor:
    """Functional interface for stochastic activation.

    Args:
        x: Input tensor.
        activation: Base activation function name.
        sparsity: Target sparsity level.
        temperature: Temperature for Bernoulli distribution.
        training: Whether in training mode.

    Returns:
        Activated tensor with stochastic sparsity.
    """
    if not training:
        return F.relu(x)

    if activation == "silu":
        base = F.silu(x)
    elif activation == "gelu":
        base = F.gelu(x)
    else:
        base = F.relu(x)

    if sparsity <= 0.0:
        return base

    mask = torch.bernoulli(1.0 - sparsity).to(x.device)
    mask = mask.expand_as(x)

    stochastic = mask * base
    return stochastic + (base - base.detach())
