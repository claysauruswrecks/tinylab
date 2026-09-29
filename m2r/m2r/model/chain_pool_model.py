"""ChainPoolModel — chain attention + linear attention pool + sliding window.

Multi-stage processing with progressive token compression via pooling.
Stage 1: chain attention processes full sequence.
Stage 2: linear attention pool compresses tokens.
Stage 3: sliding window refines compressed representation.

Architecture:
    x -> emb -> [chain_attn] -> pool -> [swa_refine] -> nf -> tied_logits

Constructor:
    ChainPoolModel(c, n_layers=12, window_size=1024, n_stages=2,
                   d_ff=None, use_pool=True, pool_stride=4)
"""
from __future__ import annotations

from typing import List, Optional

import torch
import torch.nn as nn
import torch.nn.functional as F

from ..config import ModelConfig
from .lin_attn import LinearAttention
from .mlp import RMSNorm
from .swa import SlidingWindowAttention, swa_mask, doc_ids, DOC_ISOLATION, BOS_ID


class ChainPoolBlock(nn.Module):
    """Single ChainPool block: linear attention -> pooling -> SWA refinement.

    Args:
        c: ModelConfig.
        pool_stride: Stride for token pooling (default 4).
    """

    def __init__(self, c: ModelConfig, pool_stride: int = 4) -> None:
        super().__init__()
        self.pool_stride = pool_stride
        self.n1 = RMSNorm(c.d_model, c.rms_eps)
        self.n2 = RMSNorm(c.d_model, c.rms_eps)

        # Linear attention for chain processing
        self.chain_attn = LinearAttention(c)

        # Pooling: average over stride-sized chunks
        self.pool_stride = pool_stride

        # SWA refinement on pooled representation
        self.refiner = SlidingWindowAttention(c)

        # MLP
        self.g = nn.Linear(c.d_model, c.d_ff, bias=False)
        self.u = nn.Linear(c.d_model, c.d_ff, bias=False)
        self.d = nn.Linear(c.d_ff, c.d_model, bias=False)

    def forward(
        self,
        x: torch.Tensor,
        mask: torch.Tensor,
        doc: torch.Tensor | None = None,
        aux: list[torch.Tensor] | None = None,
    ) -> torch.Tensor:
        """Forward with optional pooling.

        If sequence length >= pool_stride, pool to reduce.
        Otherwise pass through without pooling.
        """
        B, T, d = x.shape
        h = self.n1(x)

        # Chain attention
        chain_out = self.chain_attn(h, None, doc)[0]  # LA returns (out, state)

        # Pooling: average over chunks of pool_stride
        if T >= self.pool_stride:
            # Pad to multiple of pool_stride
            pad = self.pool_stride - (T % self.pool_stride)
            if pad == self.pool_stride:
                pad = 0
            if pad > 0:
                chain_out = F.pad(chain_out, (0, 0, 0, pad))
                x = F.pad(x, (0, 0, 0, pad))
                T_padded = T + pad
            else:
                T_padded = T

            # Reshape and pool x and chain_out to same length
            x_pooled = x.view(B, T_padded // self.pool_stride, self.pool_stride, d)
            x_pooled = x_pooled.mean(dim=2)
            chain_out = chain_out.view(B, T_padded // self.pool_stride, self.pool_stride, d)
            chain_out = chain_out.mean(dim=2)  # average pool

            # Residual: pooled x + pooled chain_out
            x = x_pooled + chain_out
            T_new = T_padded // self.pool_stride
        else:
            x = x + chain_out
            T_new = T

        # SWA refinement on pooled (or original) sequence
        # Pool doc to match new sequence length for the refiner
        if T_new != T and doc is not None:
            doc = doc.view(B, T_new, self.pool_stride).max(dim=-1)[0]  # [B, T_new]
            mask = None  # let refiner generate fresh mask for pooled length
        h2 = self.n2(x)
        refine_out = self.refiner(h2, mask, doc)

        # MLP
        mlp_out = self.d(F.silu(self.g(h2)) * self.u(h2))

        return x + refine_out + mlp_out


class ChainPoolModel(nn.Module):
    """ChainPoolModel — chain attention + linear pool + sliding window.

    Args:
        c: ModelConfig.
        n_layers: Number of blocks (default 12).
        window_size: SWA window size (default 1024).
        n_stages: Number of processing stages (default 2).
        d_ff: Feed-forward dimension. None uses config.d_ff.
        use_pool: Enable token pooling between stages.
        pool_stride: Pooling stride (default 4).
    """

    def __init__(
        self,
        c: ModelConfig,
        n_layers: int = 12,
        window_size: int = 1024,
        n_stages: int = 2,
        d_ff: int | None = None,
        use_pool: bool = True,
        pool_stride: int = 4,
    ) -> None:
        super().__init__()
        self.c = c
        self.n_layers = n_layers
        self.window_size = window_size
        self.n_stages = n_stages
        self.use_pool = use_pool
        self.pool_stride = pool_stride

        self._d_ff = d_ff if d_ff is not None else c.d_ff

        # Shared embedding
        self._emb = nn.Parameter(
            torch.randn(c.vocab_size, c.d_model) * (c.d_model ** -0.5)
        )

        # Block config: override d_ff
        c_block = c.model("chain_pool")
        c_block.d_ff = self._d_ff

        # Blocks: linear attention -> pool -> SWA
        self.blocks = nn.ModuleList(
            ChainPoolBlock(c_block, pool_stride=pool_stride if use_pool else 1)
            for _ in range(n_layers)
        )

        # Final norm + tied readout
        self.nf = RMSNorm(c.d_model, c.rms_eps)
        if c.logit_bias != "none":
            self.register_buffer("logit_bias", torch.zeros(c.vocab_size))
        else:
            self.logit_bias = None

    @property
    def emb(self) -> nn.Parameter:
        return self._emb

    def flat_bias(self) -> Optional[torch.Tensor]:
        if self.c.logit_bias == "none":
            return None
        return self.logit_bias.detach()

    def tied_logits(self, hidden: torch.Tensor) -> torch.Tensor:
        b = self.flat_bias()
        out = hidden @ self._emb.t()
        if b is not None:
            out = out + b
        return out

    def body(
        self,
        idx: torch.Tensor,
        mask: torch.Tensor | None,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        doc = doc_ids(idx) if DOC_ISOLATION else None
        x = self._emb[idx]
        T_prev = x.size(1)
        for b in self.blocks:
            x = b(x, mask, doc)
            T_new = x.size(1)
            # If sequence length changed, pool doc to match
            if doc is not None and T_new != T_prev:
                pool_stride = T_prev // T_new
                doc = doc.view(-1, T_new, pool_stride).max(dim=-1)[0]
            T_prev = T_new
        return self.nf(x)

    def full_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        loss_mask: Optional[torch.Tensor] = None,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        h = self.body(idx, mask, use_checkpointing=use_checkpointing).reshape(-1, self.c.d_model)
        t = tgt.reshape(-1)
        logits = self.tied_logits(h)
        if loss_mask is not None:
            m = loss_mask.reshape(-1).bool()
            return F.cross_entropy(logits[m], t[m])
        return F.cross_entropy(logits, t)

    def stored_params(self) -> int:
        """Parameter count: embedding + blocks (LA + SWA + MLP) + final norm."""
        d = self.c.d_model
        vocab = self.c.vocab_size
        n = self.n_layers
        d_ff = self._d_ff
        qh = self.c.q_heads
        dh = self.c.d_head
        kvh = self.c.kv_heads

        # Embedding
        emb = vocab * d

        # Per block: LA + SWA + MLP + norms
        la_cost = (
            d * qh * dh +  # wq
            2 * (d * kvh * dh) +  # wk, wv
            qh * dh * d  # wo
        )
        swa_cost = la_cost  # same projection cost
        mlp_cost = 3 * d * d_ff  # gate, up, down
        norms = 2 * d  # n1 + n2

        block_cost = la_cost + swa_cost + mlp_cost + norms
        total = emb + n * block_cost + d  # final norm

        if self.c.logit_bias != "none":
            total += vocab

        return total

    def forward(self, idx: torch.Tensor, mask: torch.Tensor | None = None) -> torch.Tensor:
        """Run full model: body + tied readout.

        Args:
            idx: Token indices [B, T].
            mask: Optional [B, T] sequence mask (0 = mask, 1 = keep).
                  None → no extra masking; causal comes from windowed attention.

        Returns:
            Logits [B, T, vocab_size].
        """
        h = self.body(idx, mask, use_checkpointing=False)
        return self.tied_logits(h)

    def to_dict(self) -> dict:
        return {
            "d_model": self.c.d_model,
            "n_layers": self.n_layers,
            "layer_types": ["chain_pool"] * self.n_layers,
            "window_size": self.window_size,
            "n_stages": self.n_stages,
            "pool_stride": self.pool_stride,
        }
