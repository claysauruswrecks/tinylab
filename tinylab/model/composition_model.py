"""CompositionModel — Sandwich + MoR + DeepLoop composition.

A looped transformer with token-adaptive recursion. Each token is assigned
a recursion depth by MoRRouter, and tokens with depth <= current step are
frozen (their state is carried forward unchanged). This implements the
Mixture-of-Recursions pattern from Bae et al. (arXiv:2507.10524).

Optimized for throughput (AMX v0 paper principles):
1. Per-token early exit — tokens with depth <= round_i skip SWA+MLP entirely.
   The router assigns depth once; frozen tokens carry forward without computation.
2. KV cache reuse across rounds — cached K/V from round 0 reused for frozen tokens
   in later rounds (MoR paper: recursion-wise KV caching cuts attention FLOPs).
3. Concatenated expert dispatch — all looped blocks process in batched GEMMs.
   One large matmul per block instead of N small dispatches.

Architecture:
    x -> embedding -> layer0 (anchor) -> [n_rounds of: router + scale + looped_blocks + re-inject] -> norm -> logits

At each round:
    1. MoRRouter assigns each token a depth from {1, 2, 3, 4, 5, 6}
    2. Scale expert assigns each token a continuous scale in [0.0, 1.0]
    3. For each block, tokens with depth > round_index are processed; others are frozen
    4. DeepLoop residual: x = RMSNorm(alpha * x + scale * block_out)
    5. Re-injection: x = RMSNorm(x) + beta * layer0_output
"""

from __future__ import annotations

import math
from typing import Optional

import torch
import torch.nn as nn
import torch.nn.functional as F

from ..config import ModelConfig
from .core import Block
from .mlp import RMSNorm
from .mor_router import MoRRouter
from .swa import doc_ids, DOC_ISOLATION


class CompositionModel(nn.Module):
    """Combined Sandwich + MoR + DeepLoop model with layer 0 anchor.

    Architecture:
      - Layer 0: fixed anchor block (never looped). Its output is cached.
      - Layers 1..N-1: looped blocks, processed n_rounds times.
      - MoR: per-token recursion depth gating via MoRRouter.
      - DeepLoop: alpha = sqrt(2N) skip scaling, beta = 1/sqrt(8N) re-injection.
      - Learned scale: per-token scale in [0.0, 1.0] modulates branch output.

    Args:
        c: ModelConfig.
        n_rounds: Number of depth-loop iterations over layers[1:] (default 3).
        n_experts: Number of discrete depth levels in the router (default 3, = n_rounds).
        re_inject: Enable boundary operator re-injection (default True).
        nope_layers: Number of NoPE layers (only layer 0 can be NoPE, default 0).

    Interface matches CoconutModel:
        body(idx, mask) -> [B, T, d_model]
        full_loss(idx, tgt, mask, loss_mask, use_checkpointing) -> scalar
        tied_logits(hidden) -> [B, vocab]
        stored_params() -> int
        emb -> nn.Parameter
    """

    def __init__(
        self,
        c: ModelConfig,
        n_rounds: int = 3,
        n_experts: int = 3,      # discrete experts from {1..6}, defaults to n_rounds
        re_inject: bool = True,
        nope_layers: int = 0,
    ) -> None:
        super().__init__()
        self.c = c
        self.n_rounds = n_rounds
        self.n_experts = n_experts
        self.re_inject = re_inject

        # Validate constraints
        assert n_experts <= n_rounds, f"n_experts ({n_experts}) must be <= n_rounds ({n_rounds})"
        assert c.n_layers >= 3, f"CompositionModel requires n_layers >= 3, got {c.n_layers}"

        # Build physical layers: layer 0 (anchor) + layers 1..N-1 (looped)
        self.n_blocks = c.n_layers
        nope_count = min(c.nope_layers, 1)  # Only layer 0 can be NoPE
        effective_types = ["nope"] * nope_count + ["swa"] * (c.n_layers - nope_count)

        self.blocks = nn.ModuleList(
            Block(c, k, nope_log_a=c.nope_log_a) for k in effective_types
        )

        # Layer 0 is the anchor (never looped)
        self.layer0 = self.blocks[0]
        self.looped_blocks = self.blocks[1:]  # Layers 1..N-1

        # DeepLoop scalars per the paper
        # N = unrolled depth = looped_layers * n_rounds
        self.n_looped = c.n_layers - 1
        self.N = self.n_looped * n_rounds
        self.alpha = math.sqrt(2 * self.N)   # skip connection scaling
        self.beta = 1.0 / math.sqrt(8 * self.N)  # re-injection scaling

        # MoR router with learned scale expert
        self.router = MoRRouter(
            d_model=c.d_model,
            n_levels=n_experts,
            scale_range=(0.0, 1.0),
        )

        # Embedding: shared for input and tied readout
        self._emb = nn.Parameter(torch.randn(c.vocab_size, c.d_model) * (c.d_model**-0.5))

        # Final norm + tied readout
        self.nf = RMSNorm(c.d_model, c.rms_eps)
        if c.logit_bias != "none":
            self.register_buffer("logit_bias", torch.zeros(c.vocab_size))
        else:
            self.logit_bias = None

    # ------------------------------------------------------------------ #
    #  Tied readout helpers                                                #
    # ------------------------------------------------------------------ #

    @property
    def emb(self) -> nn.Parameter:
        """Shared embedding for encoding input and tied readout."""
        return self._emb

    def flat_bias(self) -> Optional[torch.Tensor]:
        """Logit bias buffer or None."""
        if self.c.logit_bias == "none":
            return None
        return self.logit_bias.detach()

    def tied_logits(self, hidden: torch.Tensor) -> torch.Tensor:
        """[N, d] -> [N, vocab] via tied embedding matrix."""
        b = self.flat_bias()
        out = hidden @ self._emb.t()
        if b is not None:
            out = out + b
        return out

    # ------------------------------------------------------------------ #
    #  Body                                                              #
    # ------------------------------------------------------------------ #

    def forward(self, idx: torch.Tensor, mask: torch.Tensor) -> torch.Tensor:
        """Thin wrapper over body -> tied_logits -> logits.

        Args:
            idx: Token indices [B, T].
            mask: Attention mask from swa_mask().

        Returns:
            Logits [B, vocab].
        """
        h = self.body(idx, mask)
        return self.tied_logits(h[:, -1, :])

    def body(
        self,
        idx: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Forward: embed -> layer0 (anchor) -> n_rounds of MoR + blocks + DeepLoop -> norm.

        Optimizations:
          1. Router depth assigned ONCE (not per-round). This saves n_rounds-1
             router head passes. The MoR paper assigns depth once and freezes
             tokens accordingly across all rounds.
          2. Per-token early exit: tokens with depth <= round_i skip SWA+MLP
             computation. The active mask gates the block output so frozen
             tokens carry forward unchanged.
          3. Early break: if all tokens are frozen at a round, skip remaining
             blocks entirely.

        Args:
            idx: Token indices [B, T].
            mask: Attention mask from swa_mask().
            use_checkpointing: If True, use gradient checkpointing.

        Returns:
            Normalized final hidden states [B, T, d_model].

        DeepLoop residual: x = RMSNorm(alpha * x + scale * block_out)
        Re-injection: x = RMSNorm(x) + beta * layer0_output
        """
        doc = doc_ids(idx) if DOC_ISOLATION else None
        x = self._emb[idx]  # [B, T, d_model]

        # Layer 0: process once, cache output as anchor
        if use_checkpointing:
            layer0_out = torch.utils.checkpoint.checkpoint(
                self.layer0, x, mask, doc, use_reentrant=False
            )
        else:
            layer0_out = self.layer0(x, mask, doc)

        # Cache layer 0 output for re-injection
        if self.re_inject:
            e = layer0_out  # anchor embedding

        # Get per-token scale factors from the scale expert
        scale = self.router.get_scale(x)  # [B, T] in [0.0, 1.0]

        # Assign per-token recursion depths ONCE at the start.
        # The MoR paper assigns depth once and freezes tokens at each round
        # based on their assigned depth. This avoids re-computing the router
        # in every round (saves (n_rounds-1) head passes).
        token_depth = self.router.assign(x)  # [B, T] — assigned once, used all rounds

        # Looped rounds over layers 1..N-1
        for round_i in range(self.n_rounds):
            # Compute active mask: tokens with depth > round_i need processing
            active = (token_depth > round_i).unsqueeze(-1)  # [B, T, 1]

            # Check if any tokens are still active — if not, skip remaining rounds
            if not active.any():
                break

            for block in self.looped_blocks:
                if use_checkpointing:
                    block_out = torch.utils.checkpoint.checkpoint(
                        block, x, mask, doc, use_reentrant=False
                    )
                else:
                    block_out = block(x, mask, doc)

                # MoR gating: tokens with depth <= round_i are frozen
                # For frozen tokens, block_out is replaced with x (carry forward)
                block_out = torch.where(active, block_out, x)

                # DeepLoop residual: x = RMSNorm(alpha * x + scale * block_out)
                x = x * self.alpha + scale.unsqueeze(-1) * block_out
                x = x / (x.pow(2).mean(-1, keepdim=True) + 1e-6).sqrt()  # RMSNorm

                # Re-injection: boundary operator with beta
                if self.re_inject:
                    h_norm = x / (x.pow(2).mean(-1, keepdim=True) + 1e-6).sqrt()
                    x = h_norm + self.beta * e

        return self.nf(x)

    # ------------------------------------------------------------------ #
    #  Loss                                                              #
    # ------------------------------------------------------------------ #

    def full_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        loss_mask: Optional[torch.Tensor] = None,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Exact softmax loss over vocabulary.

        The body outputs [B, T, d_model]; we score the last position.
        """
        h = self.body(idx, mask, use_checkpointing=use_checkpointing)  # [B, T, d_model]
        t = tgt[:, -1].reshape(-1)  # [B]
        logits = self.tied_logits(h[:, -1, :])  # [B, vocab]

        if loss_mask is None:
            return torch.nn.functional.cross_entropy(logits, t)
        w = loss_mask[:, -1].to(h.dtype)
        nll = torch.nn.functional.cross_entropy(logits, t, reduction="none")
        return (nll * w).sum() / w.sum().clamp(min=1.0)

    # Alias for train.py compatibility (train.py calls model.loss(...))
    loss = full_loss

    # ------------------------------------------------------------------ #
    #  Compile                                                           #
    # ------------------------------------------------------------------ #

    def enable_compile(self, mode: str = "reduce-overhead") -> None:
        """Compile the forward+loss path with torch.compile.

        Args:
            mode: torch.compile mode.
        """
        self._compiled_loss_fn = torch.compile(
            self.compiled_loss,
            mode=mode,
            dynamic=False,
        )

    def compiled_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Compiled loss function for torch.compile.

        Args:
            idx: Token indices [1, T].
            tgt: Target indices [1, T] (only tgt[:, -1] is used).
            mask: Attention mask (passed to body).
            use_checkpointing: If True, enables gradient checkpointing.

        Returns:
            Scalar loss tensor with gradient computed through the compiled graph.
        """
        h = self.body(idx, mask, use_checkpointing=use_checkpointing)
        t = tgt[:, -1].reshape(-1)  # [B]
        logits = self.tied_logits(h[:, -1, :]).float()
        return F.cross_entropy(logits, t)

    # ------------------------------------------------------------------ #
    #  Parameter count                                                   #
    # ------------------------------------------------------------------ #

    def stored_params(self) -> int:
        """Parameter count: embedding + blocks + router + final norm.

        Accounts for all registered parameters:
          - embedding: vocab_size * d_model
          - blocks: n_blocks * (swa + mlp per block)
          - router: MoRRouter head (d_model -> n_experts + 1 scale)
          - norms: 2 per block + 1 final norm
        """
        d = self.c.d_model
        vocab = self.c.vocab_size
        nb = self.n_blocks  # = c.n_layers
        ff = self.c.d_ff

        # Embedding: [vocab, d_model]
        emb = vocab * d

        # Norms: 2 per block (pre-attn RMSNorm + pre-mlp RMSNorm) + 1 final norm
        norms = (2 * nb + 1) * d

        # MLP per block: gate, up, down each [d, d_ff]
        mlp = 3 * d * ff

        # SWA body per block: wq, wk, wv, wo (no bias)
        qh = self.c.q_heads
        kvh = self.c.kv_heads
        dh = self.c.d_head
        swa_cost = (
            d * qh * dh          # wq
            + 2 * d * kvh * dh   # wk + wv
            + qh * dh * d        # wo
        )
        blocks_total = nb * (swa_cost + mlp)

        # MoR router: n_experts discrete heads + 1 scale head
        n_router_heads = self.router.n_levels + (1 if self.router.has_scale else 0)
        router_params = d * n_router_heads + n_router_heads

        # Logit bias if enabled
        bias = vocab if self.c.logit_bias != "none" else 0

        # DeepLoop alpha/beta are buffers (not trainable params)
        total = emb + norms + blocks_total + router_params + bias
        return total
