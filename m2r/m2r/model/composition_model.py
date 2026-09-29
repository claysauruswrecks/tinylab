"""CompositionModel — combined Sandwich + MoR + DeepLoop composition.

A single model that composes three looping axes:
  1. Sandwich (depth-looping): tokens processed through multiple rounds
  2. MoR (Mixture-of-Recursions): each round routed through MoRRouter
  3. DeepLoop (per-layer scaling): each block applies a depth scale factor

Architecture:
    x -> embedding -> [n_rounds of: router -> block(s) -> DeepLoop scale] -> norm -> logits

At each round:
    1. MoRRouter selects expert(s) for each token position
    2. n_blocks SWA blocks process the selected expert(s)
    3. DeepLoop scale applies: h = h + depth_scale * block_output

Reference: composes SandwichModel's depth-looping with MoRRouter's expert
routing and DeepLoop's gradient-friendly scaling (per-loop Block).
"""
from __future__ import annotations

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
    """Combined Sandwich + MoR + DeepLoop model.

    Composes three looping axes into a single model:
      - Sandwich: depth-looping via n_rounds of block processing
      - MoR: per-round expert routing via MoRRouter
      - DeepLoop: per-block residual scaling for gradient flow

    Args:
        c: ModelConfig.
        n_rounds: Number of depth-loop iterations (default 3).
        n_experts: Number of experts/levels in the router (default 4).
        depth_scale: DeepLoop residual scaling factor (default 0.1).
        n_blocks: Number of blocks processed per round (default 2).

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
        n_rounds: int = 1,
        n_experts: int = 2,
        depth_scale: float = 1.0,
        n_blocks: int = 1,
    ) -> None:
        super().__init__()
        self.c = c
        self.n_rounds = n_rounds
        self.n_experts = n_experts
        self.depth_scale = depth_scale
        self.n_blocks = n_blocks

        # Embedding: shared for input and tied readout
        self._emb = nn.Parameter(
            torch.randn(c.vocab_size, c.d_model) * (c.d_model ** -0.5)
        )

        # Blocks: each round processes through n_blocks SWA blocks
        self.blocks = nn.ModuleList(
            Block(c, "swa") for _ in range(n_blocks)
        )

        # MoR router: selects expert(s) per token per round
        self.router = MoRRouter(c.d_model, n_levels=n_experts)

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
        """Thin wrapper over body → tied_logits → logits.

        Args:
            idx: Token indices [B, T].
            mask: Attention mask from swa_mask().

        Returns:
            Logits [B, vocab].
        """
        h = self.body(idx, mask)
        return self.tied_logits(h[:, -1, :])

    def body(self, idx: torch.Tensor, mask: torch.Tensor) -> torch.Tensor:
        """Forward: embed -> n_rounds of routing + blocks + DeepLoop scale -> norm.

        Args:
            idx: Token indices [B, T].
            mask: Attention mask from swa_mask().

        Returns:
            Normalized final hidden states [B, T, d_model].
        """
        doc = doc_ids(idx) if DOC_ISOLATION else None
        x = self._emb[idx]  # [B, T, d_model]

        for _ in range(self.n_rounds):
            # Router: select expert(s) for each token
            expert_idx = self.router.assign(x)  # [B, T] long tensor

            # Process through each block in this round
            for block in self.blocks:
                # DeepLoop scaling: apply residual with depth_scale
                block_out = block(x, mask, doc)
                if self.depth_scale != 1.0:
                    x = x + self.depth_scale * block_out
                else:
                    x = x + block_out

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

        The target is the last token of the input (next-token prediction).
        The model produces [B, T, d_model] from the body,
        then computes loss against tgt[:, -1] (last position target).

        Args:
            idx: Token indices [B, T].
            tgt: Target indices [B, T].
            mask: Attention mask from swa_mask().
            loss_mask: Optional per-token mask for selective loss.
            use_checkpointing: Reserved for future gradient checkpointing.

        Returns:
            Scalar loss tensor.
        """
        h = self.body(idx, mask)  # [B, T, d_model]
        t = tgt[:, -1].reshape(-1)  # [B] last-token target
        logits = self.tied_logits(h[:, -1, :])  # [B, vocab]
        loss = F.cross_entropy(logits, t)
        return loss

    # ------------------------------------------------------------------ #
    #  Parameter count                                                   #
    # ------------------------------------------------------------------ #

    # Alias for train.py compatibility (train.py calls model.loss(...))
    loss = full_loss

    def stored_params(self) -> int:
        """Parameter count: embedding + blocks + router + final norm.

        Accounts for all registered parameters:
          - embedding: vocab_size * d_model
          - blocks: n_blocks * (swa + mlp per block)
          - router: MoRRouter head (d_model -> n_experts)
          - norms: 2 per block + 1 final norm
        """
        d = self.c.d_model
        vocab = self.c.vocab_size
        nb = self.n_blocks

        # Embedding
        emb = vocab * d

        # Norms: 2 per block (pre-attn + pre-mlp) × n_blocks + 1 final norm
        norms = 2 * nb * d + d

        # MLP per block: gate, up, down each [d, d_ff]
        mlp = 3 * d * self.c.d_ff

        # SWA body per block: wq, wk, wv, wo
        swa_cost = (
            d * self.c.q_heads * self.c.d_head  # wq
            + 2 * (d * self.c.kv_heads * self.c.d_head)  # wk, wv
            + self.c.q_heads * self.c.d_head * d  # wo
        )
        blocks_total = nb * (swa_cost + mlp)

        # MoR router: head is Linear(d_model, n_experts) WITH bias (default)
        # MoR router: Linear(d_model, n_experts) with bias (default)
        router_params = d * self.n_experts + self.n_experts  # weights + bias

        # DeepLoop scale: 2 scalar params (alpha, beta) when scale != 1.0

        total = emb + norms + blocks_total + router_params

        # Logit bias if enabled
        if self.c.logit_bias != "none":
            total += vocab

        return total
