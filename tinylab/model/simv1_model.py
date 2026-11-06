"""SimV1Model — Single-path SWA + GRU memory.

Architecture:
    x → [SWA blocks] → h_last
    h_last → GRU memory → readout → logits

Design rationale:
    - SWA blocks (no positional embedding overhead): fast throughput
    - Single path (no encoder/decoder split): fewer params, faster
    - GRU memory: recurrent inductive bias for intelligence
    - Readout from (h_last, memory): combines context + memory

This model should:
    1. Train faster than SimCoT (single path, fewer blocks)
    2. Learn as well as SimCoT (GRU memory + SWA)
    3. Have fewer params than SimCoT (no dual-path overhead)
"""

from __future__ import annotations

from typing import Optional, Tuple

import torch
import torch.nn as nn
import torch.nn.functional as F

from ..config import ModelConfig
from .core import Block
from .mixin import TiedReadoutMixin
from .mlp import RMSNorm
from .swa import doc_ids, DOC_ISOLATION


class SimV1Model(TiedReadoutMixin, nn.Module):
    """Single-path SWA + GRU memory model.

    Args:
        c: ModelConfig.
        n_layers: Number of SWA blocks (default 6).
        d_mem: Memory cell dimension (default 16).
    """

    def __init__(self, c: ModelConfig, n_layers: int = 6, d_mem: int = 16) -> None:
        super().__init__()
        self.c = c
        self.d_mem = d_mem

        # Shared embedding
        self._emb = nn.Parameter(torch.randn(c.vocab_size, c.d_model) * (c.d_model**-0.5))

        # SWA blocks (single path)
        self.blocks = nn.ModuleList(Block(c, "swa") for _ in range(n_layers))

        # GRU cell for memory update
        self.gru_wz = nn.Linear(c.d_model + self.d_mem, self.d_mem, bias=False)
        self.gru_wr = nn.Linear(c.d_model + self.d_mem, self.d_mem, bias=False)
        self.gru_wn = nn.Linear(c.d_model + self.d_mem, self.d_mem, bias=False)

        # Readout: [d_model + d_mem, d_model]
        readout_in = c.d_model + self.d_mem
        self.readout = nn.Linear(readout_in, c.d_model, bias=False)

        # Final norm + tied readout
        self.nf = RMSNorm(c.d_model, c.rms_eps)
        if c.logit_bias != "none":
            self.register_buffer("logit_bias", torch.zeros(c.vocab_size))
        else:
            self.logit_bias = None

    def encode(
        self,
        idx: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Encode input sequence → last hidden state [B, d_model]."""
        doc = doc_ids(idx) if DOC_ISOLATION else None
        x = self._emb[idx]
        for block in self.blocks:
            if use_checkpointing:
                x = torch.utils.checkpoint.checkpoint(block, x, mask, doc, use_reentrant=False)
            else:
                x = block(x, mask, doc)
        return x[:, -1, :]

    def generate_memory(
        self, h: torch.Tensor, mask: torch.Tensor, use_checkpointing: bool = False
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        """Generate memory from last hidden state.

        Args:
            h: Last hidden state [B, d_model].
            mask: Attention mask (unused but passed for API consistency).
            use_checkpointing: Unused (no checkpointing for GRU).

        Returns:
            (hidden, memory_cell).
        """
        # Initialize memory to zeros
        m = torch.zeros(h.shape[0], self.d_mem, device=h.device, dtype=h.dtype)

        # Single GRU step (no loop — just one memory update)
        concat = torch.cat([h, m], dim=-1)  # [B, d + d_mem]
        z = torch.sigmoid(self.gru_wz(concat))  # update gate
        r = torch.sigmoid(self.gru_wr(concat))  # reset gate
        # Expand r to d_model dimensions
        r_exp = r.repeat_interleave(self.c.d_model // self.d_mem, dim=-1)  # [B, d_model]
        n_cell = torch.tanh(self.gru_wn(torch.cat([r_exp * h, m], dim=-1)))  # new cell
        m_new = (1 - z) * m + z * n_cell  # [B, d_mem]

        return h, m_new

    def forward(self, idx: torch.Tensor, mask: torch.Tensor) -> torch.Tensor:
        """Thin wrapper over body → tied_logits → logits."""
        h = self.body(idx, mask)
        return self.tied_logits(h)

    def body(self, idx: torch.Tensor, mask: torch.Tensor, use_checkpointing: bool = False) -> torch.Tensor:
        """Forward: encode → memory → readout → final norm."""
        h = self.encode(idx, mask, use_checkpointing=use_checkpointing)
        h, m = self.generate_memory(h, mask, use_checkpointing=use_checkpointing)
        # Concatenate h and m for readout
        combined = torch.cat([h, m], dim=-1)  # [B, d + d_mem]
        h_read = self.readout(combined)  # [B, d_model]
        return self.nf(h_read)

    def full_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        loss_mask: Optional[torch.Tensor] = None,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Exact softmax loss over vocabulary."""
        h = self.body(idx, mask, use_checkpointing=use_checkpointing)
        t = tgt[:, -1].reshape(-1)
        logits = self.tied_logits(h)
        if loss_mask is None:
            return F.cross_entropy(logits, t)
        w = loss_mask[:, -1].to(h.dtype)
        nll = F.cross_entropy(logits, t, reduction="none")
        return (nll * w).sum() / w.sum().clamp(min=1.0)

    # Alias for train.py compatibility
    loss = full_loss

    def enable_compile(self, mode: str = "reduce-overhead") -> None:
        """Enable torch.compile for the loss path."""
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
        """Compilable loss matching full_loss."""
        h = self.body(idx, mask, use_checkpointing=use_checkpointing)
        t = tgt[:, -1].reshape(-1)
        logits = self.tied_logits(h)
        return F.cross_entropy(logits, t)

    def stored_params(self) -> int:
        """Parameter count."""
        return sum(p.numel() for p in self.parameters())
