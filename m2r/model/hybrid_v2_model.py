"""HybridV2Model — 1 GRU + 5 LinearAttn (for n_layers=6).

Architecture:
    x → GRU init block → h_0
    h_0 → [LinearAttn blocks] → h_final
    h_final → GRU readout → logits

Design rationale:
    - 1 GRU layer at the start provides recurrent inductive bias (like SimCoT)
    - 5 LinearAttn layers provide O(T) throughput for long-range accumulation
    - No SWA layers (they are slower and the GRU replaces their learning capacity)
    - GRU readout aggregates the final state (like SimCoT)

This model should:
    1. Train faster than SimCoT (LinearAttn is O(T) not O(1) per step)
    2. Learn better than V2 (GRU provides recurrent inductive bias)
    3. Have faster inference than SimCoT (LinearAttn is parallelizable)
"""

from __future__ import annotations

from typing import List, Optional

import torch
import torch.nn as nn
import torch.nn.functional as F

from ..config import ModelConfig
from .core import LinearAttentionBlock, ModelMixin
from .mixin import TiedReadoutMixin
from .mlp import RMSNorm
from .swa import doc_ids, DOC_ISOLATION


class GRUCell(nn.Module):
    """Simple GRU cell for memory state.

    This is the same GRU cell used in SimCoT — it provides
    recurrent inductive bias that helps the model learn.
    """

    def __init__(self, c: ModelConfig, d_mem: int = 64) -> None:
        super().__init__()
        self.c = c
        self.d_model = c.d_model
        self.d_mem = d_mem

        # GRU projections: z (update), r (reset), h (candidate)
        self.wz = nn.Linear(self.d_model + self.d_mem, self.d_mem, bias=False)
        self.wr = nn.Linear(self.d_model + self.d_mem, self.d_mem, bias=False)
        self.wh = nn.Linear(self.d_model + self.d_mem, self.d_mem, bias=False)

        # Input projection to reduce dimensionality
        self.w_in = nn.Linear(self.d_model, self.d_mem, bias=False)

        # Output projection
        self.w_out = nn.Linear(self.d_mem, self.d_model, bias=False)

        # Final norm
        self.norm = RMSNorm(self.d_model, c.rms_eps)

    def forward(
        self,
        x: torch.Tensor,  # [B, T, d_model] or [B, d_model]
        h: torch.Tensor,  # [B, T, d_mem] or [B, d_mem] memory state
    ) -> tuple[torch.Tensor, torch.Tensor]:
        """Forward pass.

        Args:
            x: Input tensor [B, T, d_model] or [B, d_model].
            h: Memory state [B, T, d_mem] or [B, d_mem].

        Returns:
            Output tensor [B, T, d_model] or [B, d_model],
            new memory state [B, T, d_mem] or [B, d_mem].
        """
        # Handle sequence dimension
        if x.dim() == 2:
            x = x.unsqueeze(1)  # [B, 1, d_model]
            h = h.unsqueeze(1)  # [B, 1, d_mem]
            squeeze = True
        else:
            squeeze = False

        B, T, _ = x.shape

        # Ensure GRU weights are in the same dtype as input
        dtype = x.dtype
        wz_weight = self.wz.weight.data.to(dtype)
        wr_weight = self.wr.weight.data.to(dtype)
        wh_weight = self.wh.weight.data.to(dtype)
        w_out_weight = self.w_out.weight.data.to(dtype)

        # Concatenate input and memory
        h = h.to(x.dtype)  # Ensure h is in the same dtype as x
        cat = torch.cat([x, h], dim=-1)  # [B, T, d_model + d_mem]

        # GRU gates - match SimCoT stable pattern
        z = torch.sigmoid(F.linear(cat, wz_weight))  # Update gate [B, T, d_mem]
        r = torch.sigmoid(F.linear(cat, wr_weight))  # Reset gate [B, T, d_mem]

        # Expand r to d_model dimensions to gate h (like SimCoT)
        r_exp = r.repeat_interleave(self.c.d_model // self.d_mem, dim=-1)  # [B, T, d_model]
        h_cand = torch.tanh(F.linear(torch.cat([r_exp * x, h], dim=-1), wh_weight))  # Candidate [B, T, d_mem]

        # Update memory
        new_h = (1 - z) * h + z * h_cand  # [B, T, d_mem]

        # Project memory back to d_model
        out = F.linear(new_h, w_out_weight)  # [B, T, d_model]

        # Residual connection + norm
        out = self.norm(x + out)

        if squeeze:
            out = out.squeeze(1)  # [B, d_model]
            new_h = new_h.squeeze(1)  # [B, d_mem]

        return out, new_h


class HybridV2Model(TiedReadoutMixin, nn.Module):
    """Hybrid model: 1 GRU + (n_layers-1) LinearAttn.

    Architecture:
        x → GRU init block → h_0
        h_0 → [LinearAttn blocks] → h_final
        h_final → GRU readout → logits

    Args:
        c: ModelConfig.
        n_layers: Total number of layers (default 6).
        d_mem: GRU memory dimension (default 64).
    """

    def __init__(self, c: ModelConfig, n_layers: int = 6, d_mem: int = 64) -> None:
        super().__init__()
        self.c = c
        self.d_mem = d_mem

        # Shared embedding (named self._emb for TiedReadoutMixin compatibility)
        self._emb = nn.Parameter(torch.randn(c.vocab_size, c.d_model) * (c.d_model**-0.5))

        # 1 GRU memory block at the start
        self.gru_block = GRUCell(c, d_mem)

        # (n_layers - 1) LinearAttn blocks — max_seq_len=None removes the
        # fixed-size positional embedding so the model works at any length
        self.lin_blocks = nn.ModuleList(
            [LinearAttentionBlock(c, max_seq_len=None) for _ in range(n_layers - 1)]
        )

        # Final norm + tied readout
        self.nf = RMSNorm(c.d_model, c.rms_eps)
        if c.logit_bias != "none":
            self.register_buffer("logit_bias", torch.zeros(c.vocab_size))
        else:
            self.logit_bias = None

        # Initialize GRU memory
        nn.init.zeros_(self.gru_block.wz.weight.data)
        nn.init.zeros_(self.gru_block.wr.weight.data)
        nn.init.zeros_(self.gru_block.wh.weight.data)
        nn.init.eye_(self.gru_block.w_in.weight.data)
        nn.init.eye_(self.gru_block.w_out.weight.data)

    def encode(
        self,
        idx: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Encode input sequence → last hidden state [B, d_model].

        Args:
            idx: Token indices [B, T].
            mask: Attention mask.
            use_checkpointing: Whether to use gradient checkpointing.

        Returns:
            Last hidden state [B, d_model].
        """
        doc = doc_ids(idx) if DOC_ISOLATION else None
        x = self._emb[idx]

        # GRU memory block (no mask needed)
        h = torch.zeros(x.shape[0], x.shape[1], self.d_mem, device=x.device)
        x, h = self.gru_block(x, h)

        # LinearAttn blocks (no mask needed)
        for lin_block in self.lin_blocks:
            if use_checkpointing:
                x = torch.utils.checkpoint.checkpoint(
                    lin_block, x, None, doc, use_reentrant=False
                )
            else:
                x = lin_block(x, None, doc)

        return x[:, -1, :]

    def forward(self, idx: torch.Tensor, mask: torch.Tensor) -> torch.Tensor:
        """Thin wrapper over body → tied_logits → logits."""
        h = self.body(idx, mask)
        return self.tied_logits(h)

    def body(self, idx: torch.Tensor, mask: torch.Tensor, use_checkpointing: bool = False) -> torch.Tensor:
        """Forward: encode → final norm."""
        h = self.encode(idx, mask, use_checkpointing=use_checkpointing)
        return self.nf(h)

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
        """Compilable loss matching full_loss.

        Single cross-entropy on last token prediction.
        """
        h = self.body(idx, mask, use_checkpointing=use_checkpointing)
        t = tgt[:, -1].reshape(-1)
        logits = self.tied_logits(h)
        return F.cross_entropy(logits, t)

    def stored_params(self) -> int:
        """Parameter count: embedding + GRU + LinearAttn blocks."""
        return sum(p.numel() for p in self.parameters())
