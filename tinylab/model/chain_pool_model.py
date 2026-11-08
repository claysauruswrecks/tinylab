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

from typing import Optional

import torch
import torch.nn as nn
import torch.nn.functional as F

from ..config import ModelConfig
from .lin_attn import LinearAttention
from .mlp import RMSNorm
from .swa import SlidingWindowAttention, doc_ids, DOC_ISOLATION


class ChainPoolBlock(nn.Module):
    """Single ChainPool block: linear attention -> pooling -> SWA refinement.

    Args:
        c: ModelConfig.
        pool_stride: Stride for token pooling (default 4).
    """

    def __init__(self, c: ModelConfig, pool_stride: int = 4, block_idx: int = 0) -> None:
        super().__init__()
        self.pool_stride = pool_stride
        self.block_idx = block_idx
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
    ) -> tuple[torch.Tensor, int, bool, int, int, torch.Tensor | None]:
        """Forward with optional pooling. Returns (output, output_seq_len, did_pool, pool_stride, pooled_len, pooled_doc).

        If sequence length >= pool_stride, pool to reduce.
        Otherwise pass through without pooling.

        output_seq_len is the FINAL length (after SWA padding), not the pooled length.
        pooled_len is the length after pooling but before SWA padding (used for doc pooling).
        pooled_doc is the doc tensor after pooling, for passing to the next block.
        """
        B, T, d = x.shape
        # Pool doc to match sequence length before LA_MULT padding
        la_doc = doc
        h = self.n1(x)

        # Pad to multiple of LA chunk size (C=64) for linear attention
        C = min(self.chain_attn.CHUNK, max(1, T // 2))
        T_la = T
        if C > 1 and T % C != 0:
            pad = C - (T % C)
            h = F.pad(h, (0, 0, 0, pad))
            x = F.pad(x, (0, 0, 0, pad))
            T_la = T + pad
            if la_doc is not None:
                la_doc = F.pad(la_doc, (0, pad))

        # Also ensure T_la is a multiple of pool_stride for pooling
        if self.pool_stride > 1 and T_la % self.pool_stride != 0:
            pad = self.pool_stride - (T_la % self.pool_stride)
            h = F.pad(h, (0, 0, 0, pad))
            x = F.pad(x, (0, 0, 0, pad))
            T_la = T_la + pad
            if la_doc is not None:
                la_doc = F.pad(la_doc, (0, pad))

        # Chain attention
        chain_out = self.chain_attn(h, None, la_doc)[0]  # LA returns (out, state)

        # Pooling: average over chunks of pool_stride
        did_pool = False
        actual_stride = 1
        pooled_len = T_la  # use T_la (post-LA-padding) for pooled length
        if T >= self.pool_stride:
            # First, pool x and chain_out to pooled length (using T_la since chain_out is at T_la)
            x_pooled = x.view(B, T_la // self.pool_stride, self.pool_stride, d)
            x_pooled = x_pooled.mean(dim=2)
            chain_out = chain_out.view(B, T_la // self.pool_stride, self.pool_stride, d)
            chain_out = chain_out.mean(dim=2)  # average pool

            # Residual: pooled x + pooled chain_out
            x = x_pooled + chain_out
            pooled_len = T_la // self.pool_stride
            did_pool = True
            actual_stride = self.pool_stride
            T_new = pooled_len  # default: no SWA padding (set below if needed)
        else:
            x = x + chain_out
            pooled_len = T_la
            T_new = T_la

        # SWA refinement on pooled (or original) sequence
        # Pool la_doc to match pooled_len before SWA
        if did_pool and la_doc is not None:
            la_doc = la_doc.view(-1, pooled_len, actual_stride).max(dim=-1)[0]
        if did_pool:
            mask = None  # let refiner generate fresh mask for pooled length
        # Pad pooled sequence to a multiple of SWA window for processing
        W = self.refiner.c.window
        if pooled_len % W != 0:
            pad = W - (pooled_len % W)
            x_swa = F.pad(x, (0, 0, 0, pad))
            T_new = pooled_len + pad
            if la_doc is not None:
                la_doc = F.pad(la_doc, (0, pad))
        else:
            x_swa = x
            T_new = pooled_len
            if la_doc is not None and la_doc.size(1) % W != 0:
                pad = W - (la_doc.size(1) % W)
                la_doc = F.pad(la_doc, (0, pad))
        h2 = self.n2(x_swa)
        refine_out = self.refiner(h2, mask, la_doc)

        # MLP
        mlp_out = self.d(F.silu(self.g(h2)) * self.u(h2))

        # Unpad SWA output to pooled length for residual
        refine_out = refine_out[:, :pooled_len, :]
        mlp_out = mlp_out[:, :pooled_len, :]

        # Return unpooled x (without SWA padding) so next block sees correct length
        # Also unpad la_doc to pooled_len for body()'s doc handling
        if la_doc is not None and la_doc.dim() == 2 and la_doc.size(1) != pooled_len:
            la_doc = la_doc[:, :pooled_len]
        elif la_doc is not None and la_doc.dim() == 3 and la_doc.size(1) != pooled_len:
            la_doc = la_doc[:, :pooled_len, :]
        return x + refine_out + mlp_out, T_new, did_pool, actual_stride, pooled_len, la_doc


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
        self._emb = nn.Parameter(torch.randn(c.vocab_size, c.d_model) * (c.d_model**-0.5))

        # Block config: override d_ff (use object.__setattr__ since config is frozen)
        c_block = c.model("chain_pool")
        object.__setattr__(c_block, "d_ff", self._d_ff)

        # Blocks: linear attention -> pool -> SWA
        self.blocks = nn.ModuleList(
            ChainPoolBlock(c_block, pool_stride=pool_stride if use_pool else 1, block_idx=i) for i in range(n_layers)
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
            x, T_new, did_pool, pool_stride, pooled_len, doc = b(x, mask, doc)
        return self.nf(x)

    def full_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        loss_mask: Optional[torch.Tensor] = None,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        h = self.body(idx, mask, use_checkpointing=use_checkpointing)
        # ChainPool pools tokens (e.g. 32 -> 8), so crop target to match.
        T_out = h.size(1)
        t = tgt[:, :T_out].reshape(-1)
        logits = self.tied_logits(h.reshape(-1, self.c.d_model))
        if loss_mask is not None:
            m = loss_mask[:, :T_out].reshape(-1).bool()
            return F.cross_entropy(logits[m], t[m])
        return F.cross_entropy(logits, t)

    # Alias for train.py compatibility (train.py calls model.loss(...))
    loss = full_loss

    def stored_params(self) -> int:
        """Parameter count: sum of all registered parameter sizes."""
        return sum(p.numel() for p in self.parameters())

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
