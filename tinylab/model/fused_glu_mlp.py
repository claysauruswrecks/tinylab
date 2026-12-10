"""Fused GLU-MLP: concatenated gate+up weights for one GEMM.

Fuses the two up-projection matmuls (gate and up) into a single
concatenated weight, reducing memory bandwidth pressure by one full
read of the input tensor.  The SiLU+multiply step is already fused
by torch.compile into a cpp_fused_mul_silu kernel on CPU.

This matches the production approach used by TensorRT-LLM, oneDNN,
and torchtitan.  Reference: Shazeer et al., "GLU Variants Improve
Transformer" (2020).

Interface:
    - Attribute names `.g`, `.u`, `.d` (Block compat).
    - Attribute names `.w1`, `.w2`, `.w3` (GLUMLP compat).
    - `.w_gu` holds the concatenated [2*hidden, d_model] weight.
"""

from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F


class FusedGLUMLP(nn.Module):
    """GLU-MLP with fused gate+up projection.

    Args:
        d_model: Hidden dimension size.
        hidden_dim: Feed-forward hidden dimension. Defaults to 4 * d_model.
        act: Activation function. One of "gelu", "silu", "relu2".
             "relu2" uses gate*gate (ReLU²) which is faster on CPU/MPS
             than tanh-based GELU and avoids a separate elementwise kernel.
    """

    def __init__(
        self,
        d_model: int,
        hidden_dim: int | None = None,
        act: str = "gelu",
    ) -> None:
        super().__init__()
        self.d_model = d_model
        self.hidden_dim = hidden_dim or 4 * d_model
        self.act = act

        # Concatenated gate + up weights: [2 * hidden_dim, d_model]
        self.w_gu = nn.Linear(d_model, 2 * self.hidden_dim, bias=False)

        # Down projection: [d_model, hidden_dim]
        self.w3 = nn.Linear(self.hidden_dim, d_model, bias=False)

        # Aliases for Block (.g, .u, .d) compat
        self.g = self.w_gu
        self.u = self.w_gu
        # Aliases for GLUMLP (w1, w2, w3) compat
        self.w1 = self.w_gu
        self.w2 = self.w_gu
        self.w3 = self.w3

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """Forward pass through fused GLU-MLP.

        Args:
            x: Input tensor of shape [batch, seq, d_model].

        Returns:
            Output tensor of shape [batch, seq, d_model].
        """
        gu = self.w_gu(x)  # [B, S, 2*H] — one matmul instead of two
        gate, up = gu.chunk(2, dim=-1)  # each [B, S, H]

        # Activation: relu2 is gate*gate (simple mul), gelu/silu are
        # elementwise ops. On CPU/MPS relu2 avoids a separate kernel.
        if self.act == "relu2":
            act_out = gate * gate  # ReLU²: gate^2, always positive
        elif self.act == "silu":
            act_out = F.silu(gate)
        else:
            act_out = F.gelu(gate)

        return self.w3(act_out * up)  # [B, S, D]
