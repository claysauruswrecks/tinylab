"""LoopBlock — wrap a Block R times with input re-injection.

Architecture:
    x -> [R repetitions of inner_block with re-injection] -> output

Input re-injection (mandatory, per wiki):
    Each loop step mixes the original embedding e with the carried state s_{i-1}:
        s_i = inner_block(n1(e, s_{i-1}), mask, doc) + α·e

DeepLoop scaling (for shared weights, per wiki):
    α = (2N)^{1/2}, β = (8N)^{-1/2} to keep gradients flowing across iterations.

Randomized training depth (Phase 4):
    depth_sampler: samples a variable R' at training time, clamped to [2, max_r].
    early_exit: adaptive termination based on hidden-state convergence.

Interface:
    LoopBlock(inner_block, R) -> forward(x, mask, doc=None, aux=None) -> tensor
    Matches V0 Block interface exactly.
"""

from __future__ import annotations

import math
from typing import List

import torch
import torch.nn as nn


class LoopBlock(nn.Module):
    """A block that repeats an inner Block R times with input re-injection.

    Args:
        inner_block: A single Block subclass instance (SWA, LinAttn, etc.).
        R: Number of loop rounds (integer, randomized at training time).
        re_inject: Re-inject original embedding at each loop step (mandatory).
        deeploop_scale: Apply DeepLoop residual scaling for shared weights.
        boundary_operator: Boundary operator before each core pass.
        depth_sampler: Optional DepthSampler for randomized training depth.
            When set and training=True, samples a variable R' at each forward.
        early_exit: If True, compute per-step convergence metric and exit
            when hidden states converge (consecutive small step-sizes).
        exit_threshold: Threshold for step-size convergence (default 1e-4).
        exit_patience: Number of consecutive steps below threshold to exit
            (default 2).

    The forward pass:
        e = prelude(x)  # cache original embedding
        s_0 = x
        for i in 1..R:
            s_i = inner_block(boundary(e, s_{i-1}), mask, doc)
        return s_R

    Phase 4 — Randomized training depth:
        - If depth_sampler is set and training=True, R' = sampler.sample()
        - If early_exit=True, exit loop early when hidden states converge.
    """

    def __init__(
        self,
        inner_block: nn.Module,
        R: int = 4,
        re_inject: bool = True,
        deeploop_scale: bool = True,
        boundary_operator: str = "rmsnorm_alpha",
        depth_sampler=None,  # DepthSampler, lazy import to avoid torch dep issues
        early_exit: bool = False,
        exit_threshold: float = 1e-4,
        exit_patience: int = 2,
    ) -> None:
        super().__init__()
        self.inner = inner_block
        self.R = R
        self.re_inject = re_inject
        self.deeploop_scale = deeploop_scale
        self.boundary_operator = boundary_operator

        # Phase 4: depth sampling and early exit
        self.depth_sampler = depth_sampler
        self.early_exit = early_exit
        self.exit_threshold = exit_threshold
        self.exit_patience = exit_patience

        # DeepLoop scaling for shared weights (fixed buffers, not trainable)
        # N = loop rounds (physical blocks reused R times).
        # alpha = sqrt(2N) for skip scaling, beta = 1/sqrt(8N) for re-injection.
        # Formula: s = alpha * s + block_out, then RMSNorm (composition_model pattern).
        # alpha is fixed at init time — depth sampling varies R but alpha stays
        # constant so the gradient scaling doesn't change mid-training.
        if deeploop_scale:
            self.register_buffer("alpha", torch.tensor(math.sqrt(2 * R)))
            self.register_buffer("beta", torch.tensor(1.0 / math.sqrt(8 * R)))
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
        max_r: int = 64,
    ) -> torch.Tensor:
        """Forward pass through R loop repetitions.

        Args:
            x: Input tensor [B, T, d_model].
            mask: Attention mask.
            doc: Optional document IDs [B, T] for isolation.
            aux: If provided, collect per-loop hidden states for iterative supervision.
            max_r: Maximum allowed R when using depth_sampler (default 64).

        Returns:
            Output tensor [B, T, d_model].

        Phase 4:
            - If training AND depth_sampler is set, sample R' from sampler.
            - If early_exit is True, exit loop early on convergence.
            - R' is clamped to [2, max_r].
        """
        B, T, _ = x.shape

        # Determine actual R for this forward
        if self.training and self.depth_sampler is not None:
            R_actual = self.depth_sampler.sample(min_r=2, max_r=max_r)
        else:
            R_actual = self.R

        # Cache original embedding
        e = x.clone()

        # Initial state
        s = x

        # Phase 4: Early exit tracking
        consecutive_below = 0
        prev_s = None

        # Collect per-loop states for iterative supervision
        if aux is not None:
            aux_states: List[torch.Tensor] = []

        for i in range(R_actual):
            # Boundary operator: mix e and s
            h = self.boundary(e, s)

            # DeepLoop residual scaling (fixed, per wiki)
            # s_new = prev_state + alpha * (inner_output - prev_state)
            # where alpha = sqrt(2N) amplifies the residual to compensate
            # for gradient vanishing across N loop iterations.
            if self.deeploop_scale:
                block_out = self.inner(h, mask, doc)
                if prev_s is not None:
                    s = prev_s + self.alpha * (block_out - prev_s)
                else:
                    s = self.alpha * block_out
                s = s / (s.pow(2).mean(-1, keepdim=True) + 1e-6).sqrt()  # RMSNorm
            else:
                s = self.inner(h, mask, doc)

            # Phase 4: Early exit check (after each step, starting at i=1)
            if self.early_exit and prev_s is not None and i > 0:
                # Compute step-size: Δ_i = ||s_i - s_{i-1}|| / (||s_{i-1}|| + 1e-8)
                step_size = (s - prev_s).norm().item() / (prev_s.norm().item() + 1e-8)
                if step_size < self.exit_threshold:
                    consecutive_below += 1
                    if consecutive_below >= self.exit_patience:
                        # Converged — exit early
                        break
                else:
                    consecutive_below = 0

            # Track previous state for early exit
            prev_s = s.clone()

            # Collect states for iterative supervision
            if aux is not None:
                aux_states.append(s.clone())

        # Store collected states if aux was provided
        if aux is not None:
            aux.append(aux_states)

        return s
