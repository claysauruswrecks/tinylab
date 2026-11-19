"""MoRRouter — per-token recursion depth (Bae et al. Mixture-of-Recursions)."""

from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F


class MoRRouter(nn.Module):
    """Map each token to a discrete loop depth, with optional continuous scale.

    Args:
        d_model: Hidden size.
        n_levels: How many depths to use from DEPTHS (default 6 → 1..6).
        scale_range: (min, max) for the continuous scale expert.
                     If None, no scale expert is added.
        route_stat: Routing statistic mode — "prefix" (default) or "windowed".
                    Windowed mean uses a sliding window to compute routing
                    statistics, which prevents expert (depth) collapse by
                    ensuring the router sees recent context, not just the
                    full prefix mean.
    """

    DEPTHS = (1, 2, 3, 4, 5, 6)

    def __init__(
        self,
        d_model: int,
        n_levels: int = 6,
        scale_range: tuple[float, float] | None = (0.0, 1.0),
        route_stat: str = "prefix",
    ) -> None:
        super().__init__()
        if n_levels < 1 or n_levels > len(self.DEPTHS):
            raise ValueError(f"n_levels must be in 1..{len(self.DEPTHS)}, got {n_levels}")
        self.n_levels = n_levels
        self.scale_range = scale_range
        self.has_scale = scale_range is not None
        self.route_stat = route_stat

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

        # Windowed-mean routing: a second head that computes routing from a
        # sliding window of recent hidden states instead of the full prefix
        # mean.  This was shown to beat prefix mean (4.431 → 4.041 val loss
        # in the AMX paper).  Only used when route_stat == "windowed".
        self.window_size: int = 32  # sliding window size
        self._window_buffer: list[torch.Tensor] = []  # stores recent hidden states
        self._window_pos: int = 0
        if route_stat == "windowed":
            # Separate head for windowed routing — prevents prefix bias
            self.head_windowed = nn.Linear(d_model, n_heads)
        else:
            self.head_windowed = None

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

    def update_window(self, x: torch.Tensor) -> None:
        """Update the sliding window buffer with recent hidden states.

        This is called at the start of each forward pass to maintain a
        rolling buffer of the last `window_size` hidden state tensors.

        Args:
            x: Hidden states [B, T, d_model].
        """
        # Append this batch's hidden states
        self._window_buffer.append(x.detach().clone())
        # Keep only the last window_size entries
        if len(self._window_buffer) > self.window_size:
            self._window_buffer.pop(0)

    def assign_with_stat(
        self,
        x: torch.Tensor,
    ) -> tuple[torch.Tensor, torch.Tensor]:
        """Assign depths using the configured routing statistic.

        When route_stat == "windowed", uses the sliding window buffer to
        compute routing from recent context.  Otherwise uses prefix mean
        (the default).

        Args:
            x: Hidden states [B, T, d_model].

        Returns:
            depths: Token depths [B, T] in DEPTHS[:n_levels].
            scale: Per-token scale factors [B, T] in [scale_min, scale_max].
        """
        if self.route_stat == "windowed" and self.head_windowed is not None:
            # Use windowed routing head
            # Average the window buffer to get a representative hidden state
            if len(self._window_buffer) > 0:
                windowed_h = torch.stack(self._window_buffer).mean(dim=0)  # [B, T, d]
                logits = self.head_windowed(windowed_h)  # [B, T, n_heads]
            else:
                # Fallback to prefix mean if buffer is empty
                logits = self.head(x)
        else:
            logits = self.head(x)

        # Discrete depth: argmax over the first n_levels heads
        idx = logits[..., : self.n_levels].argmax(dim=-1)  # [B, T]
        depths = self.depths[idx]  # [B, T]

        # Continuous scale: sigmoid on the scale head
        if self.has_scale:
            scale_logit = logits[..., self.scale_idx]  # [B, T]
            scale = torch.sigmoid(scale_logit)
            scale = self.scale_min + scale * (self.scale_max - self.scale_min)
        else:
            scale = torch.ones(x.shape[:2], dtype=x.dtype, device=x.device)

        return depths, scale
