"""HybridModel — GRU memory + Linear Attention + Sliding Window.

Architecture:
    x → [GRU init block] → h_0
    h_0 → [Linear Attn blocks] → h_n
    h_n → [SWA blocks] → h_final
    h_final → GRU readout → logits

Design rationale:
    - GRU memory blocks at the start create a strong state signal
    - Linear attention in the middle provides O(T) processing for long context
    - SWA blocks at the end provide local reasoning and positional precision
    - GRU readout aggregates the final state (like SimCoT)

This hybrid approach should:
    1. Train faster than AMX v0 (linear attention is O(T) not O(T²))
    2. Learn better than SimCoT (hybrid attention captures more patterns)
    3. Be more intelligent (GRU memory + SWA reasoning)
    4. Have faster inference than Codi (O(T) complexity for most layers)

Reference: Combines SimCoT's GRU memory (SimCoT paper) with
linear attention (Katharopoulos et al. 2020) and sliding window
(Vaswani et al. 2017).
"""

from __future__ import annotations

from typing import Optional

import math
import torch
import torch.nn as nn
import torch.nn.functional as F

from ..config import ModelConfig
from .core import Block, LinearAttentionBlock
from .mixin import TiedReadoutMixin
from .mlp import RMSNorm
from .swa import doc_ids, DOC_ISOLATION


def _label_smooth_ce(log_probs, vocab_size, alpha):
    """Compute cross-entropy loss with label smoothing."""
    nll = -log_probs.mean()
    uniform = math.log(1.0 / vocab_size)
    smoothed = (1.0 - alpha) * nll + alpha * uniform
    return smoothed


class GRUCell(nn.Module):
    """Simple GRU cell for memory state.

    Args:
        c: ModelConfig.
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


class HybridModel(TiedReadoutMixin, nn.Module):
    """Hybrid model: GRU memory + Linear Attention + Sliding Window.

    Architecture:
        x → encoder_blocks[GRU + LinAttn + SWA] → h
        h → GRU readout → logits

    Args:
        c: ModelConfig.
        n_layers: Total number of layers (default 6).
        n_gru: Number of layers with GRU memory (default 2).
        n_lin: Number of linear attention layers (default 2).
        n_swa: Number of sliding window layers (default 2).
    """

    def __init__(
        self,
        c: ModelConfig,
        n_layers: int = 6,
        n_gru: int = 0,
        n_lin: int = 0,
        n_swa: int = 0,
        d_mem: int = 64,
    ) -> None:
        super().__init__()
        self.c = c
        self.d_mem = d_mem

        # Distribute layers: if n_gru/n_lin/n_swa are 0, split evenly
        if n_gru == 0 and n_lin == 0 and n_swa == 0:
            # Default: 1/3 GRU, 1/3 LinAttn, 1/3 SWA
            third = max(1, n_layers // 3)
            n_gru = third
            n_lin = third
            n_swa = n_layers - n_gru - n_lin  # remainder to SWA
        else:
            n_swa = n_swa  # use explicit value

        self.n_gru = n_gru
        self.n_lin = n_lin
        self.n_swa = n_swa

        # Shared embedding
        self._emb = nn.Parameter(torch.randn(c.vocab_size, c.d_model) * (c.d_model**-0.5))

        # GRU memory blocks (first layers)
        self.gru_blocks = nn.ModuleList()
        for _ in range(n_gru):
            self.gru_blocks.append(GRUCell(c, d_mem))

        # Linear attention blocks (middle layers)
        self.lin_blocks = nn.ModuleList(
            [LinearAttentionBlock(c) for _ in range(n_lin)]
        )

        # Sliding window blocks (last layers)
        self.swa_blocks = nn.ModuleList(
            [Block(c, "swa") for _ in range(n_swa)]
        )

        # Final norm + tied readout
        self.nf = RMSNorm(c.d_model, c.rms_eps)
        if c.logit_bias != "none":
            self.register_buffer("logit_bias", torch.zeros(c.vocab_size))
        else:
            self.logit_bias = None

        # Initialize GRU memory
        for block in self.gru_blocks:
            nn.init.zeros_(block.wz.weight.data)
            nn.init.zeros_(block.wr.weight.data)
            nn.init.zeros_(block.wh.weight.data)
            nn.init.eye_(block.w_in.weight.data)
            nn.init.eye_(block.w_out.weight.data)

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

        # GRU memory blocks (no mask needed)
        h = torch.zeros(x.shape[0], x.shape[1], self.d_mem, device=x.device)
        for gru_block in self.gru_blocks:
            x, h = gru_block(x, h)

        # Linear attention blocks (no mask needed)
        for lin_block in self.lin_blocks:
            if use_checkpointing:
                x = torch.utils.checkpoint.checkpoint(lin_block, x, None, doc, use_reentrant=False)
            else:
                x = lin_block(x, None, doc)

        # Sliding window blocks (mask needed)
        for swa_block in self.swa_blocks:
            if use_checkpointing:
                x = torch.utils.checkpoint.checkpoint(swa_block, x, mask, doc, use_reentrant=False)
            else:
                x = swa_block(x, mask, doc)

        return x[:, -1, :]

    def encode_full(
        self,
        idx: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Encode input sequence → full hidden states [B, T, d_model].

        Args:
            idx: Token indices [B, T].
            mask: Attention mask.
            use_checkpointing: Whether to use gradient checkpointing.

        Returns:
            Full hidden states [B, T, d_model].
        """
        doc = doc_ids(idx) if DOC_ISOLATION else None
        x = self._emb[idx]

        # GRU memory blocks (no mask needed)
        h = torch.zeros(x.shape[0], x.shape[1], self.d_mem, device=x.device)
        for gru_block in self.gru_blocks:
            x, h = gru_block(x, h)

        # Linear attention blocks (no mask needed)
        for lin_block in self.lin_blocks:
            if use_checkpointing:
                x = torch.utils.checkpoint.checkpoint(lin_block, x, None, doc, use_reentrant=False)
            else:
                x = lin_block(x, None, doc)

        # Sliding window blocks (mask needed)
        for swa_block in self.swa_blocks:
            if use_checkpointing:
                x = torch.utils.checkpoint.checkpoint(swa_block, x, mask, doc, use_reentrant=False)
            else:
                x = swa_block(x, mask, doc)

        return x

    def body(self, idx: torch.Tensor, mask: torch.Tensor, use_checkpointing: bool = False) -> torch.Tensor:
        """Forward: encode → final norm. Returns full sequence [B, T, d_model]."""
        h = self.encode_full(idx, mask, use_checkpointing=use_checkpointing)
        return self.nf(h)

    def full_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        loss_mask: Optional[torch.Tensor] = None,
        use_checkpointing: bool = False,
        label_smoothing: float = 0.0,
        step: Optional[int] = None,
        total_steps: Optional[int] = None,
    ) -> torch.Tensor:
        """Exact softmax loss over vocabulary. Handles 3D body output."""
        h = self.body(idx, mask, use_checkpointing=use_checkpointing)
        # If body returns 3D [B, T, d_model], use last position like v0
        if h.ndim == 3:
            t = tgt[:, -1].reshape(-1)
            logits = self.tied_logits(h[:, -1, :])
        else:
            # 2D output [B, d_model] — original path
            t = tgt[:, -1].reshape(-1)
            logits = self.tied_logits(h)
        ls = label_smoothing if label_smoothing is not None else 0.0
        if loss_mask is None:
            if ls > 0:
                lp = F.log_softmax(logits.float(), -1).gather(1, t.unsqueeze(1))[:, 0]
                return _label_smooth_ce(lp, self.c.vocab_size, ls)
            return F.cross_entropy(logits, t)
        w = loss_mask[:, -1].to(h.dtype)
        nll = F.cross_entropy(logits, t, reduction="none")
        if ls > 0:
            return (nll * w).sum() / w.sum().clamp(min=1.0)
        return (nll * w).sum() / w.sum().clamp(min=1.0)

    # Alias for train.py compatibility (train.py calls model.loss(...))
    loss = full_loss

    def stored_params(self) -> int:
        """Parameter count: embedding + GRU blocks + lin blocks + swa blocks.

        Uses the same per-block arithmetic as Block:
            norms(2*d) + mixer(hd*h*d + 2*hd*kv*d) + mlp(3*d*d_ff)
        """
        d = self.c.d_model
        vocab = self.c.vocab_size
        dm = self.d_mem
        h = self.c.q_heads
        hd = self.c.d_head
        kv = self.c.kv_heads

        # Embedding
        emb = vocab * d

        # GRU blocks: wz + wr + wh + w_in + w_out + 2 norms
        gru_per_block = 2 * dm * (d + dm) + 2 * dm * (d + dm) + 2 * dm * (d + dm) + dm * d + d * dm + 2 * d
        gru_total = self.n_gru * gru_per_block

        # Linear attention blocks: wq + wk + wv + wg + wo + 2 norms + GLU-MLP
        lin_per_block = d * h * hd + d * h * hd + d * h * hd + d * h + h * hd * d + 2 * d + 3 * d * self.c.d_ff
        lin_total = self.n_lin * lin_per_block

        # SWA blocks (same as Block class)
        swa_per_block = 2 * d + d * h * hd + 2 * d * kv * hd + h * hd * d + 3 * d * self.c.d_ff
        swa_total = self.n_swa * swa_per_block

        return emb + gru_total + lin_total + swa_total
