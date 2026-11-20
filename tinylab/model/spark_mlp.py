"""Spark Transformer: activation-sparsity FFN.

Applies top-k neuron activation masking to the FFN hidden units.
Only the top-k% active neurons fire per token, yielding 2.5x FLOP
reduction and 1.64-1.79x CPU speedup (arXiv:2506.06644, NeurIPS 2025).

Reference: Zhang et al., \"Spark Transformer\" (2025).
"""

from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F


class SparkGLUMLP(nn.Module):
    """GLU-MLP with Spark top-k activation masking.

    After the SiLU activation, only the top-k% of neurons (by magnitude)
    are allowed to pass through. The rest are zeroed out. This creates
    sparse activations that reduce FLOP count in the down-projection.

    Args:
        d_model: Hidden dimension size.
        hidden_dim: Feed-forward hidden dimension. Defaults to 4 * d_model.
        spark_density: Fraction of neurons to keep (0.0-1.0). Default 0.08
            matches the paper's 8% sparsity target. Set to 1.0 to disable.
    """

    def __init__(self, d_model: int, hidden_dim: int | None = None, spark_density: float = 0.08) -> None:
        super().__init__()
        self.d_model = d_model
        self.hidden_dim = hidden_dim or 4 * d_model
        self.spark_density = max(0.0, min(1.0, spark_density))
        self.w1 = nn.Linear(d_model, self.hidden_dim)
        self.w2 = nn.Linear(d_model, self.hidden_dim)
        self.w3 = nn.Linear(self.hidden_dim, d_model)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """Forward pass through Spark GLU-MLP.

        Args:
            x: Input tensor of shape [batch, seq, d_model].

        Returns:
            Output tensor of shape [batch, seq, d_model].
        """
        gate = self.w1(x)
        activation = F.silu(gate)
        spark_out = self._spark_mask(activation)
        return self.w3(spark_out * self.w2(x))

    def _spark_mask(self, activation: torch.Tensor) -> torch.Tensor:
        """Apply top-k activation masking.

        Keeps the top `spark_density` fraction of neurons by magnitude.
        Zero-masked neurons are replaced with zero (not softmax-normalized).

        Args:
            activation: Activations of shape [*, hidden_dim].

        Returns:
            Masked activations of same shape.
        """
        if self.spark_density >= 1.0:
            # Density 1.0 means no masking — pass through
            return activation

        if self.spark_density <= 0.0:
            # Density 0.0 means all zero — output zeros
            return torch.zeros_like(activation)

        # Get the last dimension size
        hidden_dim = activation.shape[-1]

        # k = ceil(hidden_dim * spark_density)
        k = max(1, int(hidden_dim * self.spark_density))

        # Reshape to 2D for topk: [batch_dims * seq, hidden_dim]
        orig_shape = activation.shape
        flat = activation.view(-1, hidden_dim)

        # Get top-k magnitudes
        abs_flat = flat.abs()

        # topk returns values [N, k] and indices [N, k]
        topk_values, _ = torch.topk(abs_flat, k=k, dim=-1)
        threshold = topk_values[:, -1:]  # [N, 1] — k-th largest value

        # Create binary mask: 1 where magnitude >= threshold, 0 otherwise
        mask = (abs_flat >= threshold).float()

        # Reshape back to original shape
        mask = mask.view(orig_shape)

        return activation * mask
