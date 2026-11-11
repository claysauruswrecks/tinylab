"""MoRRouter — per-token recursion depth (Bae et al. Mixture-of-Recursions)."""

from __future__ import annotations

import torch
import torch.nn as nn


class MoRRouter(nn.Module):
    """Map each token to a discrete loop depth, with optional continuous scale.

    Args:
        d_model: Hidden size.
        n_levels: How many depths to use from DEPTHS (default 6 → 1..6).
        scale_range: (min, max) for the continuous scale expert.
                     If None, no scale expert is added.
    """

    DEPTHS = (1, 2, 3, 4, 5, 6)

    def __init__(
        self,
        d_model: int,
        n_levels: int = 6,
        scale_range: tuple[float, float] | None = (0.0, 1.0),
    ) -> None:
        super().__init__()
        if n_levels < 1 or n_levels > len(self.DEPTHS):
            raise ValueError(f"n_levels must be in 1..{len(self.DEPTHS)}, got {n_levels}")
        self.n_levels = n_levels
        self.scale_range = scale_range
        self.has_scale = scale_range is not None

        # Discrete experts: n_levels heads for DEPTHS[:n_levels]
        # Scale expert: 1 extra head outputs a float in [scale_min, scale_max]
        n_heads = n_levels + (1 if self.has_scale else 0)
        self.head = nn.Linear(d_model, n_heads)
        self.register_buffer(
            "depths",
            torch.tensor(self.DEPTHS[:n_levels], dtype=torch.long),
        )
        if self.has_scale:
            self.scale_min, self.scale_max = scale_range
            self.scale_idx = n_levels  # last head index (discrete heads are 0..n_levels-1)

    def assign(self, x: torch.Tensor) -> torch.Tensor:
        """Return integer depths [B, T] in DEPTHS[:n_levels].

        Convenience method: calls head(x) internally. For efficiency when
        both depth and scale are needed, use assign_and_scale() instead.
        """
        logits = self.head(x)  # [B, T, n_heads]
        idx = logits[..., :self.n_levels].argmax(dim=-1)  # [B, T]
        return self.depths[idx]

    def get_scale(self, x: torch.Tensor) -> torch.Tensor:
        """Return per-token scale factor [B, T] in [scale_min, scale_max].

        Convenience method: calls head(x) internally. For efficiency when
        both depth and scale are needed, use assign_and_scale() instead.
        """
        if not self.has_scale:
            return torch.ones(x.shape[:2], dtype=x.dtype, device=x.device)
        logits = self.head(x)  # [B, T, n_heads]
        scale_logit = logits[..., self.scale_idx]  # [B, T]
        # Sigmoid → [0, 1], then scale to [scale_min, scale_max]
        scale = torch.sigmoid(scale_logit)
        scale = self.scale_min + scale * (self.scale_max - self.scale_min)
        return scale

    def assign_and_scale(self, x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        """Compute both depth and scale in a single head forward pass.

        This is the efficient path — the MoR paper computes both routing
        decisions from one head(x) call, not two.

        Args:
            x: Tensor of shape [B, T, d_model].

        Returns:
            depths: Token depths [B, T] in DEPTHS[:n_levels].
            scale: Per-token scale factors [B, T] in [scale_min, scale_max].
        """
        logits = self.head(x)  # [B, T, n_heads] — ONE pass
        # Discrete depth: argmax over the first n_levels heads
        idx = logits[..., :self.n_levels].argmax(dim=-1)  # [B, T]
        depths = self.depths[idx]  # [B, T]
        # Continuous scale: sigmoid on the scale head
        if self.has_scale:
            scale_logit = logits[..., self.scale_idx]  # [B, T]
            scale = torch.sigmoid(scale_logit)
            scale = self.scale_min + scale * (self.scale_max - self.scale_min)
        else:
            scale = torch.ones(x.shape[:2], dtype=x.dtype, device=x.device)
        return depths, scale

    def forward(self, x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        """Compute routing weights and selected depths.

        Args:
            x: Tensor of shape [B, T, d_model].

        Returns:
            routing_weights: Softmax weights [B, T, n_heads].
            selected_experts: Discrete depth assignments [B, T].
        """
        logits = self.head(x)  # [B, T, n_heads]
        routing_weights = torch.softmax(logits, dim=-1)  # [B, T, n_heads]
        selected_experts = self.assign(x)  # [B, T]
        return routing_weights, selected_experts
