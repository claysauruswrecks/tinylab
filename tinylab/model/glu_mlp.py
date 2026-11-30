"""GLU-MLP: Gated Linear Unit MLP.

Gated Linear Unit (GLU) variant of the feed-forward layer. Uses SiLU
activation on the gate branch. Standard in modern architectures (PaLM,
Mixtral, etc.).

Reference: Shazeer et al., "GLU Variants Improve Transformer" (2020).
"""

from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F


class GLUMLP(nn.Module):
    """GLU-MLP with SiLU gating.

    Gated Linear Unit (GLU) variant of the feed-forward layer. Uses SiLU
    activation on the gate branch. Standard in modern architectures (PaLM,
    Mixtral, etc.).

    Uses separate gate/up/down projections (w1, w2, w3) for API compat.
    For production throughput, use FusedGLUMLP instead.

    Reference: Shazeer et al., "GLU Variants Improve Transformer" (2020).
    """

    def __init__(self, d_model: int, hidden_dim: int | None = None) -> None:
        super().__init__()
        self.d_model = d_model
        self.hidden_dim = hidden_dim or 4 * d_model
        self.w1 = nn.Linear(d_model, self.hidden_dim)
        self.w2 = nn.Linear(d_model, self.hidden_dim)
        self.w3 = nn.Linear(self.hidden_dim, d_model)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """Forward pass through GLU-MLP.

        Args:
            x: Input tensor of shape [batch, seq, d_model].

        Returns:
            Output tensor of shape [batch, seq, d_model].
        """
        gate = self.w1(x)
        activation = F.silu(gate)
        return self.w3(activation * self.w2(x))
