"""MoRRouter — per-token recursion depth (Bae et al. Mixture-of-Recursions)."""

from __future__ import annotations

import torch
import torch.nn as nn


class MoRRouter(nn.Module):
    """Map each token to a discrete loop depth.

    Args:
        d_model: Hidden size.
        n_levels: How many depths to use from DEPTHS (default 4 → 1,2,4,8).
    """

    DEPTHS = (1, 2, 4, 8)

    def __init__(self, d_model: int, n_levels: int = 4) -> None:
        super().__init__()
        if n_levels < 1 or n_levels > len(self.DEPTHS):
            raise ValueError(f"n_levels must be in 1..{len(self.DEPTHS)}, got {n_levels}")
        self.n_levels = n_levels
        self.head = nn.Linear(d_model, n_levels)
        self.register_buffer(
            "depths",
            torch.tensor(self.DEPTHS[:n_levels], dtype=torch.long),
        )

    def assign(self, x: torch.Tensor) -> torch.Tensor:
        """Return integer depths [B, T] in DEPTHS[:n_levels]."""
        idx = self.head(x).argmax(dim=-1)
        return self.depths[idx]

    def forward(self, x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        """Compute routing weights and selected depths.

        Args:
            x: Tensor of shape [B, T, d_model].

        Returns:
            routing_weights: Softmax weights [B, T, n_levels].
            selected_experts: Discrete depth assignments [B, T].
        """
        logits = self.head(x)  # [B, T, n_levels]
        routing_weights = torch.softmax(logits, dim=-1)  # [B, T, n_levels]
        selected_experts = self.assign(x)  # [B, T]
        return routing_weights, selected_experts
