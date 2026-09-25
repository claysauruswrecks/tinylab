"""LoopBlock — wrap a Block R times with input re-injection.

Architecture:
    x -> [R repetitions of inner_block with re-injection] -> output

Input re-injection (mandatory, per wiki):
    Each loop step mixes the original embedding e with the carried state s_{i-1}:
        s_i = inner_block(n1(e, s_{i-1}), mask, doc) + α·e

DeepLoop scaling (for shared weights, per wiki):
    α = (2N)^{1/2}, β = (8N)^{-1/2} to keep gradients flowing across iterations.

Interface:
    LoopBlock(inner_block, R) -> forward(x, mask, doc=None, aux=None) -> tensor
    Matches V0 Block interface exactly.
"""
from __future__ import annotations

import math
from typing import List

import torch
import torch.nn as nn

from .mlp import RMSNorm


class LoopBlock(nn.Module):
    """A block that repeats an inner Block R times with input re-injection.

    Args:
        inner_block: A single Block subclass instance (SWA, LinAttn, etc.).
        R: Number of loop rounds (integer, randomized at training time).
        re_inject: Re-inject original embedding at each loop step (mandatory).
        deeploop_scale: Apply DeepLoop residual scaling for shared weights.
        boundary_operator: Boundary operator before each core pass.

    The forward pass:
        e = prelude(x)  # cache original embedding
        s_0 = x
        for i in 1..R:
            s_i = inner_block(boundary(e, s_{i-1}), mask, doc)
        return s_R
    """

    def __init__(
        self,
        inner_block: nn.Module,
        R: int = 4,
        re_inject: bool = True,
        deeploop_scale: bool = True,
        boundary_operator: str = "rmsnorm_alpha",
    ) -> None:
        super().__init__()
        self.inner = inner_block
        self.R = R
        self.re_inject = re_inject
        self.deeploop_scale = deeploop_scale
        self.boundary_operator = boundary_operator

        # DeepLoop scaling for shared weights
        # α = (2N)^{1/2} for residual, β = (8N)^{-1/2} for input
        if deeploop_scale:
            N = self.inner.n1.weight.numel()
            self.alpha = nn.Parameter(torch.tensor(math.sqrt(2 * N)))
            self.beta = nn.Parameter(torch.tensor(1.0 / math.sqrt(8 * N)))
        else:
            self.register_buffer("alpha", torch.tensor(1.0))
            self.register_buffer("beta", torch.tensor(1.0))

    def boundary(self, e: torch.Tensor, s: torch.Tensor) -> torch.Tensor:
        """Boundary operator: mix original embedding e with carried state s.

        boundary(h, e) = RMSNorm(h) + α·e
        Applied before each core pass to prevent the shared block from drifting
        the input-conditioned reference.

        Args:
            e: Original embedding [B, T, d]
            s: Carried state from previous loop step [B, T, d]

        Returns:
            Mixed state [B, T, d]
        """
        if self.boundary_operator == "rmsnorm_alpha":
            # RMSNorm(h) + α·e
            h_norm = s / (s.pow(2).mean(-1, keepdim=True) + 1e-6).sqrt()
            return h_norm + self.alpha * e
        elif self.boundary_operator == "vanilla":
            # No boundary operator — direct pass
            return s
        else:
            # Default: RMSNorm(h) + α·e
            h_norm = s / (s.pow(2).mean(-1, keepdim=True) + 1e-6).sqrt()
            return h_norm + self.alpha * e

    def forward(
        self,
        x: torch.Tensor,
        mask: torch.Tensor,
        doc: torch.Tensor | None = None,
        aux: list[torch.Tensor] | None = None,
    ) -> torch.Tensor:
        """Forward pass through R loop repetitions.

        Args:
            x: Input tensor [B, T, d_model].
            mask: Attention mask.
            doc: Optional document IDs [B, T] for isolation.
            aux: If provided, collect per-loop hidden states for iterative supervision.

        Returns:
            Output tensor [B, T, d_model].
        """
        B, T, _ = x.shape

        # Cache original embedding
        e = x.clone()

        # Initial state
        s = x

        # Collect per-loop states for iterative supervision
        if aux is not None:
            aux_states: List[torch.Tensor] = []

        for _ in range(self.R):
            # Boundary operator: mix e and s
            h = self.boundary(e, s)

            # Apply inner block
            s = self.inner(h, mask, doc)

            # DeepLoop residual scaling
            if self.deeploop_scale:
                s = s * self.alpha

            # Collect states for iterative supervision
            if aux is not None:
                aux_states.append(s.clone())

        # Store collected states if aux was provided
        if aux is not None:
            aux.append(aux_states)

        return s
