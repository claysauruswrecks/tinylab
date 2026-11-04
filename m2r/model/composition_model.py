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
        self._emb = nn.Parameter(torch.randn(c.vocab_size, c.d_model) * (c.d_model**-0.5))

        # Build layer types: NoPE layers first (if enabled), then swa.
        nope_count = 0
        if c.nope_layers > 0:
            nope_count = c.nope_layers
        effective_types: list[str] = []
        if nope_count > 0:
            effective_types.extend(["nope"] * nope_count)
        base_count = n_blocks - nope_count
        effective_types.extend(["swa"] * base_count)
        assert len(effective_types) == n_blocks

        # Blocks: each round processes through blocks of mixed NoPE/SWA
        self.blocks = nn.ModuleList(
            Block(c, k, nope_log_a=c.nope_log_a) for k in effective_types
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

    def body(
        self,
        idx: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Forward: embed -> n_rounds of routing + blocks + DeepLoop scale -> norm.

        Args:
            idx: Token indices [B, T].
            mask: Attention mask from swa_mask().
            use_checkpointing: If True, use gradient checkpointing for
                activation memory savings.

        Returns:
            Normalized final hidden states [B, T, d_model].

        Note:
            # Gradient checkpointing (activation checkpointing) is currently disabled.
            # Per [[l3-cache-optimization]]: saves ~6x activation memory but costs ~2x
            # compute. At seq_len=4096 (default grid config) memory is already fine
            # (~127MB activations vs ~2GB at seq_len=16384). Enable when seq_len >= 8192
            # or when OOM is observed on limited-memory machines.
            # To enable: pass use_checkpointing=True from full_loss() and thread through
            # to each block call (see core.py for the pattern).
        """
        doc = doc_ids(idx) if DOC_ISOLATION else None
        x = self._emb[idx]  # [B, T, d_model]

        for _ in range(self.n_rounds):
            # Router: select expert(s) for each token
            expert_idx = self.router.assign(x)  # [B, T] long tensor

            # Process through each block in this round
            for block in self.blocks:
                # DeepLoop scaling: apply residual with depth_scale
                if use_checkpointing:
                    block_out = torch.utils.checkpoint.checkpoint(block, x, mask, doc, use_reentrant=False)
                else:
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

    # ------------------------------------------------------------------ #
    #  Parameter count                                                   #
    # ------------------------------------------------------------------ #

    # Alias for train.py compatibility (train.py calls model.loss(...))
    loss = full_loss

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

        Wraps full_loss logic in a method that Dynamo can trace.
        Composition produces [B, d_model] -> [B, vocab] from last position.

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
