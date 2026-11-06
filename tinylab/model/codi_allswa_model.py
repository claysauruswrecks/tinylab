"""Codi-AllSWA — Single-path all-SWA with Chain-of-Discovery.

This is the all-SWA version of CodiModel. It merges the encoder/decoder
split into a single path of SWA blocks, keeping the discovery head
mechanism from Codi.

Architecture:
    x → SWA blocks (n_layers) → h_T
    h_T → GRU update → (h', m')
    (h', m') → discovery head → vocab_pred
    (h', m') → readout → logits

The discovery head predicts a vocabulary distribution at each latent step,
providing an auxiliary loss signal alongside the main token prediction.

Loss = CE(latent) + λ * CE(discovery)

Reference: "Chain-of-Discovery with Implicit reasoning" (CODI).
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


class CodiAllSWAModel(TiedReadoutMixin, nn.Module):
    """Single-path all-SWA Codi with discovery head.

    Args:
        c: ModelConfig.
        n_layers: Number of SWA blocks (default 6).
        latent_tokens: Number of latent steps with discovery (default 4).
        discovery_lambda: Weight for discovery loss (default 0.1).
    """

    def __init__(
        self,
        c: ModelConfig,
        n_layers: int = 1,
        latent_tokens: int = 4,
        discovery_lambda: float = 0.1,
    ) -> None:
        super().__init__()
        self.c = c
        self.latent_tokens = latent_tokens
        self.discovery_lambda = discovery_lambda

        # Shared embedding
        self._emb = nn.Parameter(torch.randn(c.vocab_size, c.d_model) * (c.d_model**-0.5))

        # Single path: shared SWA blocks (all-SWA, no encoder/decoder split)
        self.blocks = nn.ModuleList(Block(c, "swa") for _ in range(n_layers))

        # GRU cell for memory update: [2*d_model, d_mem] (concat h + prev_m)
        self.d_mem = c.d_model
        self.gru_wz = nn.Linear(c.d_model + self.d_mem, self.d_mem, bias=False)
        self.gru_wr = nn.Linear(c.d_model + self.d_mem, self.d_mem, bias=False)
        self.gru_wn = nn.Linear(c.d_model + self.d_mem, self.d_mem, bias=False)

        # Discovery head: [d_model, vocab]
        self.discovery_head = nn.Linear(c.d_model, c.vocab_size, bias=False)

        # Readout: direct from GRU output (no attention projection, like Codi)
        self.readout = nn.Linear(self.d_mem, c.d_model, bias=False)

        # Final norm + tied readout
        self.nf = RMSNorm(c.d_model, c.rms_eps)
        if c.logit_bias != "none":
            self.register_buffer("logit_bias", torch.zeros(c.vocab_size))
        else:
            self.logit_bias = None

    def forward(self, idx: torch.Tensor, mask: torch.Tensor) -> torch.Tensor:
        """Thin wrapper over body -> tied_logits -> logits."""
        h = self.body(idx, mask)
        return self.tied_logits(h)

    def body(self, idx: torch.Tensor, mask: torch.Tensor, use_checkpointing: bool = False) -> torch.Tensor:
        """Forward: SWA path -> GRU update -> discovery -> readout."""
        doc = doc_ids(idx) if DOC_ISOLATION else None
        x = self._emb[idx]
        for block in self.blocks:
            if use_checkpointing:
                x = torch.utils.checkpoint.checkpoint(block, x, mask, doc, use_reentrant=False)
            else:
                x = block(x, mask, doc)
        h = x[:, -1, :]  # [B, d]

        # GRU memory update
        m = torch.zeros(h.shape[0], self.d_mem, device=h.device, dtype=h.dtype)
        concat = torch.cat([h, m], dim=-1)
        z = torch.sigmoid(self.gru_wz(concat))
        r = torch.sigmoid(self.gru_wr(concat))
        r_exp = r.repeat_interleave(self.c.d_model // self.d_mem, dim=-1)
        n_cell = torch.tanh(self.gru_wn(torch.cat([r_exp * h, m], dim=-1)))
        m_new = (1 - z) * m + z * n_cell

        # Readout from GRU memory
        h_read = self.readout(m_new)
        return self.nf(h_read)

    def _encode(self, idx: torch.Tensor, mask: torch.Tensor, use_checkpointing: bool = False) -> torch.Tensor:
        """Encode input sequence -> last hidden state [B, d_model]."""
        doc = doc_ids(idx) if DOC_ISOLATION else None
        x = self._emb[idx]
        for block in self.blocks:
            if use_checkpointing:
                x = torch.utils.checkpoint.checkpoint(block, x, mask, doc, use_reentrant=False)
            else:
                x = block(x, mask, doc)
        return x[:, -1, :]

    def _gru_update(self, h: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        """GRU memory update.

        Returns:
            (m_new, h_read) where h_read = readout(m_new).
        """
        m = torch.zeros(h.shape[0], self.d_mem, device=h.device, dtype=h.dtype)
        concat = torch.cat([h, m], dim=-1)
        z = torch.sigmoid(self.gru_wz(concat))
        r = torch.sigmoid(self.gru_wr(concat))
        r_exp = r.repeat_interleave(self.c.d_model // self.d_mem, dim=-1)
        n_cell = torch.tanh(self.gru_wn(torch.cat([r_exp * h, m], dim=-1)))
        m_new = (1 - z) * m + z * n_cell
        h_read = self.readout(m_new)
        return m_new, h_read

    def full_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        loss_mask: Optional[torch.Tensor] = None,
        use_checkpointing: bool = False,
        label_smoothing: float = 0.0,
    ) -> torch.Tensor:
        """Loss = CE(latent) + lambda * CE(discovery).

        The target is the last token of the input. Discovery tokens
        are supervised against the same target (vocab prediction).

        Args:
            idx: Token indices [B, T].
            tgt: Target indices [B, T].
            mask: Attention mask.
            loss_mask: Optional per-token mask.
            use_checkpointing: Unused (placeholder for interface compatibility).
            label_smoothing: Unused (placeholder for interface compatibility).

        Returns:
            Combined loss scalar.
        """
        h = self._encode(idx, mask, use_checkpointing=use_checkpointing)

        # Main latent loss
        m_new, h_read = self._gru_update(h)
        h_final = self.nf(h_read)
        t = tgt[:, -1].reshape(-1)
        logits = self.tied_logits(h_final)

        if loss_mask is None:
            latent_loss = F.cross_entropy(logits, t)
        else:
            w = loss_mask[:, -1].to(h.dtype)
            nll = F.cross_entropy(logits, t, reduction="none")
            latent_loss = (nll * w).sum() / w.sum().clamp(min=1.0)

        # Discovery loss: vocab prediction from GRU memory
        disc_logits = self.discovery_head(m_new)
        if loss_mask is None:
            disc_loss = F.cross_entropy(disc_logits, t, ignore_index=-100)
        else:
            w = loss_mask[:, -1].to(h.dtype)
            nll_disc = F.cross_entropy(disc_logits, t, reduction="none", ignore_index=-100)
            disc_loss = (nll_disc * w).sum() / w.sum().clamp(min=1.0)

        loss = latent_loss + self.discovery_lambda * disc_loss
        return loss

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
        h = self._encode(idx, mask, use_checkpointing=use_checkpointing)
        m_new, h_read = self._gru_update(h)
        h_final = self.nf(h_read)
        t = tgt[:, -1].reshape(-1)
        logits = self.tied_logits(h_final)
        latent_loss = F.cross_entropy(logits, t)

        disc_logits = self.discovery_head(m_new)
        disc_loss = F.cross_entropy(disc_logits, t, ignore_index=-100)

        return latent_loss + self.discovery_lambda * disc_loss

    def stored_params(self) -> int:
        """Parameter count: embedding + blocks + GRU + discovery + readout + norm."""
        d = self.c.d_model
        vocab = self.c.vocab_size
        n = self.blocks.__len__()
        dm = self.d_mem

        # Embedding
        emb = vocab * d

        # Norms: final_norm only
        norms = d

        # MLP per block: W1, W2, W3 each [d, d_ff]
        mlp = 3 * d * self.c.d_ff

        # SWA body per block
        swa_cost = (
            d * self.c.q_heads * self.c.d_head
            + 2 * d * self.c.kv_heads * self.c.d_head
            + self.c.q_heads * self.c.d_head * d
        )
        body = n * (2 * d + swa_cost + mlp)

        # GRU: wz, wr, wn each [d+dm, dm]
        gru = 3 * (d + dm) * dm

        # Discovery head: [d, vocab]
        discovery = d * vocab

        # Readout: [dm, d]
        readout = dm * d

        return emb + norms + body + gru + discovery + readout
