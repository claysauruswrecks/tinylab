"""FastSimCoTModel — Optimized Structured Memory with Chain-of-Thought.

This model improves on SimCoT by:
1. Single-path SWA blocks (no dual encoder/decoder split)
2. Lean GRU with separate gate projections (matches SimCoT pattern)
3. Efficient readout with residual connections

Architecture:
    x → encoder[Block(swa)] → h_T
    h_T → GRU → m'
    (h_T, m') → readout → logits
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
    """GRU memory cell matching SimCoT's stable pattern.

    Uses three separate projections (update, reset, new) instead of
    one combined projection, to avoid dimension mismatch bugs.
    """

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


class FastSimCoTModel(TiedReadoutMixin, nn.Module):
    """FastSimCoT: single-path SWA + GRU memory.

    Simpler than SimCoT (no encoder/decoder split) but uses the same
    proven Block(swa) components for correctness.
    """

    def __init__(
        self,
        c: ModelConfig,
        n_layers: int = 1,
        d_mem: int | None = None,
        sequence_loss: bool = False,
    ) -> None:
        super().__init__()
        self.c = c
        self.d_mem = d_mem if d_mem is not None else c.d_model
        self.sequence_loss = sequence_loss

        # Shared embedding (tied input/output)
        self._emb = nn.Parameter(torch.randn(c.vocab_size, c.d_model) * (c.d_model**-0.5))

        # Single-path SWA blocks (same as SimCoT's encoder)
        self.blocks = nn.ModuleList(Block(c, "swa") for _ in range(n_layers))

        # Per-position readout for sequence loss mode
        # Uses a small linear projection from d_model to d_model, then tied embedding
        self.seq_readout = nn.Linear(c.d_model, c.d_model, bias=False)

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

        for block in self.blocks:
            if use_checkpointing:
                x = torch.utils.checkpoint.checkpoint(
                    block, x, mask, doc, use_reentrant=False,
                    preserve_rng_state=False,
                )
            else:
                x = block(x, mask, doc)

        return x

    def generate_latents(
        self,
        h: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        """Update GRU memory from last hidden state.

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

        m = self._mem_buf.to(h.device).expand(h.shape[0], -1).to(h.dtype)
        m_new, h_out = self.gru(h, m)
        return h_out, m_new

    def body(
        self,
        idx: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Forward: encode → GRU → readout → norm.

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

    def seq_body(
        self,
        idx: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Forward: encode → seq_readout → norm.

        Uses the per-position readout trained with sequence loss.
        Returns normalized hidden state at last position [B, d_model].
        """
        doc = doc_ids(idx) if DOC_ISOLATION else None
        x = self._emb[idx]

        for block in self.blocks:
            if use_checkpointing:
                x = torch.utils.checkpoint.checkpoint(
                    block, x, mask, doc, use_reentrant=False,
                    preserve_rng_state=False,
                )
            else:
                x = block(x, mask, doc)  # [B, T, d]

        # Use per-position readout instead of GRU
        h_last = x[:, -1, :]  # [B, d]
        h_read = self.seq_readout(h_last)  # [B, d]

        # Residual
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
        """Cross-entropy loss.

        Uses last-position-only loss by default (same as SimCoT).
        Set sequence_loss=True in __init__ for full-sequence loss mode.

        Args:
            label_smoothing: Smoothing factor (0.0 = standard CE, 0.1 = smooth).
        """
        if self.sequence_loss:
            return self._full_sequence_loss(
                idx, tgt, mask, loss_mask, use_checkpointing, label_smoothing,
            )
        return self._last_position_loss(
            idx, tgt, mask, loss_mask, use_checkpointing, label_smoothing,
        )

    def _last_position_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        loss_mask: Optional[torch.Tensor],
        use_checkpointing: bool,
        label_smoothing: float,
    ) -> torch.Tensor:
        """Last-position-only loss (original FastSimCoT behavior)."""
        ls = label_smoothing if label_smoothing is not None else 0.0
        h = self.body(idx, mask, use_checkpointing=use_checkpointing)
        t = tgt[:, -1].reshape(-1)
        logits = self.tied_logits(h)

        if ls > 0.0:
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

    def _full_sequence_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        loss_mask: Optional[torch.Tensor],
        use_checkpointing: bool,
        label_smoothing: float,
    ) -> torch.Tensor:
        """Full-sequence loss over all positions.

        Uses encoder hidden states directly (bypassing GRU readout).
        Each position predicts the next token via per-position readout.
        This prevents last-position-only collapse.
        """
        ls = label_smoothing if label_smoothing is not None else 0.0
        doc = doc_ids(idx) if DOC_ISOLATION else None
        x = self._emb[idx]  # [B, T, d]

        # Run through SWA blocks to get per-position hidden states
        for block in self.blocks:
            if use_checkpointing:
                x = torch.utils.checkpoint.checkpoint(
                    block, x, mask, doc, use_reentrant=False,
                    preserve_rng_state=False,
                )
            else:
                x = block(x, mask, doc)  # [B, T, d]

        # Project each position to d_model, then to logits via tied embedding
        x_proj = self.seq_readout(x)  # [B, T, d]
        logits = x_proj @ self._emb.t()  # [B, T, vocab]

        # Shift targets: position i predicts token i+1
        targets = tgt[:, 1:]  # [B, T-1]
        logit_seq = logits[:, :-1]  # [B, T-1, vocab]

        # Shift loss_mask to match targets
        w = loss_mask[:, 1:].to(x.dtype) if loss_mask is not None else None

        if ls > 0.0:
            num_classes = logits.size(-1)
            # Reshape for sequence loss
            log_softmax = F.log_softmax(logit_seq.reshape(-1, num_classes), dim=-1)
            targets_flat = targets.reshape(-1)
            smooth_target = torch.full_like(log_softmax, ls / num_classes)
            smooth_target.scatter_(1, targets_flat.unsqueeze(1), 1.0 - ls)
            loss = -log_softmax.mul(smooth_target).sum(dim=-1)  # [B*(T-1)]

            if w is not None:
                w_flat = w.reshape(-1)
                return (loss * w_flat).sum() / w_flat.sum().clamp(min=1.0)
            else:
                return loss.mean()
        else:
            if w is None:
                return F.cross_entropy(
                    logit_seq.reshape(-1, logits.size(-1)), targets.reshape(-1),
                )
            else:
                nll = F.cross_entropy(
                    logit_seq.reshape(-1, logits.size(-1)), targets.reshape(-1),
                    reduction="none",
                )
                w_flat = w.reshape(-1)
                return (nll * w_flat).sum() / w_flat.sum().clamp(min=1.0)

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
        """Parameter count: embedding + blocks + seq_readout + GRU + readout + norm."""
        d = self.c.d_model
        vocab = self.c.vocab_size
        n = len(self.blocks)
        dm = self.d_mem
        h = self.c.q_heads
        hd = self.c.d_head
        kv = self.c.kv_heads
        d_ff = self.c.d_ff

        # Embedding
        emb = vocab * d

        # Norms: final norm only
        norms = d

        # SWA blocks (Block class: mixer + MLP + 2 norms)
        swa_cost = (
            d * h * hd  # wq
            + 2 * d * kv * hd  # wk, wv
            + h * hd * d  # wo
        )
        mlp_cost = 2 * d * d_ff  # gate + up + down (GLU)
        block_cost = 2 * d + swa_cost + mlp_cost  # 2 norms + mixer + mlp
        blocks = n * block_cost

        # Per-position readout for sequence loss: [d, d]
        seq_readout = d * d

        # GRU: 4 projections [d+dm, dm] + [dm, d]
        gru = 3 * (d + dm) * dm + dm * d

        # Readout: [d + dm, d]
        readout = (d + dm) * d

        return emb + norms + blocks + seq_readout + gru + readout
