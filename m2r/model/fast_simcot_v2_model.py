"""FastSimCoT-v2 — Hybrid single-path with decoder for reasoning.

This model improves on FastSimCoT by adding a small decoder path
for reasoning capacity, while keeping the speed advantage of
parameter sharing.

Architecture:
    x → encoder[4x Block(swa)] → h_T
    h_T → decoder[2x Block(swa)] → h_dec_T
    h_dec_T → GRU → m'
    (h_dec_T, m') → readout → logits

Parameter sharing: encoder blocks are shared, decoder blocks are shared.
Total params: ~9.5M (between SimCoT 11.2M and FastSimCoT 8.0M).
"""

from __future__ import annotations

from typing import Any, Optional, Tuple

import torch
import torch.nn as nn
import torch.nn.functional as F

from ..config import ModelConfig
from .core import Block, doc_ids, DOC_ISOLATION
from .mixin import TiedReadoutMixin
from .swa import SlidingWindowAttention


class GRUCell(nn.Module):
    """GRU memory cell matching SimCoT's stable pattern."""

    def __init__(self, d_model: int, d_mem: int) -> None:
        super().__init__()
        self.d_model = d_model
        self.d_mem = d_mem
        # Input projection: [d + dm, 3*dm] split into 3 separate weights
        self.gru_wz = nn.Linear(d_model + d_mem, d_mem, bias=False)  # update gate
        self.gru_wr = nn.Linear(d_model + d_mem, d_mem, bias=False)  # reset gate
        self.gru_wn = nn.Linear(d_model + d_mem, d_mem, bias=False)  # new memory
        # Output projection: [dm, d] — projects memory back to d_model
        self.gru_wo = nn.Linear(d_mem, d_model, bias=False)

    def forward(
        self,
        x: torch.Tensor,  # [B, d_model] — current hidden state
        m: torch.Tensor,  # [B, d_mem] — current memory
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        """One GRU step.

        Returns:
            (m_new, h_out) where m_new is [B, d_mem] and h_out is [B, d_model].
        """
        concat = torch.cat([x, m], dim=-1)  # [B, d + d_mem]
        z = torch.sigmoid(self.gru_wz(concat))  # update gate [B, d_mem]
        r = torch.sigmoid(self.gru_wr(concat))  # reset gate [B, d_mem]
        n = torch.tanh(self.gru_wn(concat))     # new memory [B, d_mem]

        # Expand reset gate to match concat dimension for gated memory
        r_exp = r.repeat_interleave(self.d_model // self.d_mem, dim=-1)
        x_gated = x * r_exp  # [B, d_model]

        # New memory candidate using gated hidden state
        n_gated = torch.tanh(self.gru_wn(torch.cat([x_gated, m], dim=-1)))
        m_new = (1 - z) * m + z * n_gated  # [B, d_mem]

        # Project memory back to d_model for output
        h_out = self.gru_wo(m_new)  # [B, d_model]
        return m_new, h_out


class FastSimCoTV2Model(TiedReadoutMixin, nn.Module):
    """FastSimCoT-v2: single-path SWA + decoder path + GRU memory.

    Combines FastSimCoT's speed (parameter sharing) with SimCoT's
    intelligence (encoder/decoder split for reasoning).
    """

    def __init__(
        self,
        c: ModelConfig,
        n_layers: int = 6,
        n_encoder: int = 4,
        n_decoder: int = 2,
        d_mem: int | None = None,
    ) -> None:
        super().__init__()
        self.c = c
        self.d_mem = d_mem if d_mem is not None else c.d_model
        self.n_encoder = n_encoder
        self.n_decoder = n_decoder

        # Shared embedding (tied input/output)
        self._emb = nn.Parameter(torch.randn(c.vocab_size, c.d_model) * (c.d_model**-0.5))

        # Encoder blocks (shared across n_encoder layers)
        self.encoder_block = Block(c, "swa")

        # Decoder blocks (shared across n_decoder layers)
        self.decoder_block = Block(c, "swa")

        # GRU memory cell
        self.gru = GRUCell(c.d_model, self.d_mem)

        # Readout: concat(h, m) → d_model
        self.readout = nn.Linear(c.d_model + self.d_mem, c.d_model, bias=False)

        # Final norm + tied readout
        self.nf = nn.LayerNorm(c.d_model)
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
        """Encode input through SWA blocks.

        Returns:
            Hidden states [B, T, d_model].
        """
        doc = doc_ids(idx) if DOC_ISOLATION else None
        x = self._emb[idx]

        for _ in range(self.n_encoder):
            x = self.encoder_block(x, mask, doc)

        return x

    def generate_latents(
        self,
        h: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        """Process through decoder + GRU.

        Args:
            h: Last-position hidden state [B, d_model].
            mask: Attention mask (unused here, kept for API compat).
            use_checkpointing: Unused (kept for API compat).

        Returns:
            (h_out, m_new) where h_out is [B, d_model] and m_new is [B, d_mem].
        """
        # Initialize memory on first call
        if not hasattr(self, '_mem_buf'):
            self.register_buffer('_mem_buf', torch.zeros(1, self.d_mem))

        # Resize buffer to match current batch size if needed
        if self._mem_buf.shape[0] != h.shape[0]:
            self._mem_buf = torch.zeros(h.shape[0], self.d_mem, device=h.device, dtype=h.dtype)

        m = self._mem_buf.to(h.device).expand(h.shape[0], -1).to(h.dtype)

        # Decoder path (single token)
        h_last = h[:, -1, :] if h.dim() == 3 else h  # [B, d_model]
        for _ in range(self.n_decoder):
            h_last = self.decoder_block(
                h_last.unsqueeze(1), mask[:, -1:, -1:], None
            ).squeeze(1)

        # GRU memory update
        m_new, h_out = self.gru(h_last, m)
        return h_out, m_new

    def body(
        self,
        idx: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Forward: encode → decoder → GRU → readout → norm.

        Returns:
            Normalized hidden state [B, d_model].
        """
        h_encoded = self.encode(idx, mask, use_checkpointing=use_checkpointing)
        h_last = h_encoded[:, -1, :]  # [B, d_model]

        h_out, m_new = self.generate_latents(h_last, mask, use_checkpointing)

        # Readout: concat(h, m) → d_model
        combined = torch.cat([h_out, m_new], dim=-1)  # [B, d + d_mem]
        h_read = self.readout(combined)  # [B, d_model]

        # Residual from last hidden state
        h_read = h_read + h_last

        return self.nf(h_read)

    def forward(
        self,
        idx: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Thin wrapper: body → tied_logits.

        Returns:
            Logits [B, vocab].
        """
        h = self.body(idx, mask, use_checkpointing=use_checkpointing)
        return self.tied_logits(h)

    def full_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        loss_mask: Optional[torch.Tensor] = None,
        use_checkpointing: bool = False,
        label_smoothing: float = 0.0,
    ) -> torch.Tensor:
        """Cross-entropy loss over last position.

        Args:
            label_smoothing: Smoothing factor (0.0 = standard CE, 0.1 = smooth).
        """
        h = self.body(idx, mask, use_checkpointing=use_checkpointing)
        t = tgt[:, -1].reshape(-1)
        logits = self.tied_logits(h)

        if label_smoothing > 0.0:
            # Label-smoothed cross-entropy
            num_classes = logits.size(-1)
            smooth_target = torch.full_like(logits, label_smoothing / num_classes)
            smooth_target.scatter_(1, t.unsqueeze(1), 1.0 - label_smoothing)
            loss = -F.log_softmax(logits, dim=-1).mul(smooth_target).sum(dim=-1)
            if loss_mask is None:
                return loss.mean()
            w = loss_mask[:, -1].to(h.dtype)
            return (loss * w).sum() / w.sum().clamp(min=1.0)
        else:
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
        h = self.forward(idx, mask, use_checkpointing=use_checkpointing)
        t = tgt[:, -1].reshape(-1)
        logits = self.tied_logits(h)
        return F.cross_entropy(logits, t)

    def stored_params(self) -> int:
        """Parameter count estimate."""
        d = self.c.d_model
        vocab = self.c.vocab_size
        dm = self.d_mem
        h = self.c.q_heads
        hd = self.c.d_head
        kv = self.c.kv_heads
        d_ff = self.c.d_ff

        # Embedding
        emb = vocab * d

        # Norms: final norm only
        norms = d

        # Encoder block (shared)
        swa_cost = (
            d * h * hd  # wq
            + 2 * d * kv * hd  # wk, wv
            + h * hd * d  # wo
        )
        mlp_cost = 2 * d * d_ff  # gate + up + down (GLU)
        encoder_cost = 2 * d + swa_cost + mlp_cost  # 2 norms + mixer + mlp

        # Decoder block (shared)
        decoder_cost = 2 * d + swa_cost + mlp_cost

        # GRU: 4 projections [d+dm, dm] + [dm, d]
        gru = 3 * (d + dm) * dm + dm * d

        # Readout: [d + dm, d]
        readout = (d + dm) * d

        return emb + norms + encoder_cost + decoder_cost + gru + readout
