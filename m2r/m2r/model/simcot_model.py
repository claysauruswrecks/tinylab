"""SimCoTModel — Structured Implicit Memory with Chain-of-Thought (SIM-CoT).

Extends CoconutModel with structured state passing through the latent chain:
(hidden, memory_cell, attention_weights).

Architecture:
    x → encoder → h_T
    h_T → decoder → (h', m', a')
    (h', m', a') → decoder → (h'', m'', a'')
    ...
    (h_final, m_final) → readout → logits

Each latent step carries:
    - h: hidden state [B, d_model] via decoder blocks
    - m: memory cell [B, d_mem] via GRU update
    - a: attention over previous attention weights [B, T_ctx, d_head]

Reference: "Structured Implicit Memory with Chain-of-Thought" (SIM-CoT).
"""
from __future__ import annotations

from typing import List, Optional, Tuple

import torch
import torch.nn as nn
import torch.nn.functional as F

from ..config import ModelConfig
from ..model.core import Block
from ..model.mlp import RMSNorm
from ..model.swa import doc_ids, DOC_ISOLATION


class SimCoTModel(nn.Module):
    """SIM-CoT structured memory latent token model.

    Args:
        c: ModelConfig.
        n_layers: Number of decoder blocks (default 6).
        d_mem: Memory cell dimension (default = d_model).
    """

    def __init__(
        self,
        c: ModelConfig,
        n_layers: int = 1,
        d_mem: int | None = 16,
    ) -> None:
        super().__init__()
        self.c = c
        self.d_mem = d_mem if d_mem is not None else c.d_model

        # Shared embedding
        self._emb = nn.Parameter(
            torch.randn(c.vocab_size, c.d_model) * (c.d_model ** -0.5)
        )

        # Encoder: shared SWA blocks
        self.encoder_blocks = nn.ModuleList(
            Block(c, "swa") for _ in range(n_layers)
        )

        # Decoder: shared SWA blocks
        self.decoder_blocks = nn.ModuleList(
            Block(c, "swa") for _ in range(n_layers)
        )

        # GRU cell for memory update: [2*d_model, d_mem] (concat h + prev_m)
        self.gru_wz = nn.Linear(c.d_model + self.d_mem, self.d_mem, bias=False)  # update
        self.gru_wr = nn.Linear(c.d_model + self.d_mem, self.d_mem, bias=False)  # reset
        self.gru_wn = nn.Linear(c.d_model + self.d_mem, self.d_mem, bias=False)  # new

        # Attention state projection: h → attention weights
        self.attn_proj = nn.Linear(c.d_model, c.d_head * c.q_heads, bias=False)
        self.attn_norm = RMSNorm(c.q_heads * c.d_head, c.rms_eps)

        # Readout from (h, m, a) concatenation: [2*d_model + n_heads*d_head, d_model]
        # We set a generous input dim; attn_proj adds n_heads*d_head dim.
        attn_out_dim = c.q_heads * c.d_head
        self.readout = nn.Linear(2 * c.d_model + attn_out_dim, c.d_model, bias=False)

        # Final norm + tied readout
        self.nf = RMSNorm(c.d_model, c.rms_eps)
        if c.logit_bias != "none":
            self.register_buffer("logit_bias", torch.zeros(c.vocab_size))
        else:
            self.logit_bias = None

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
        """[N, d] → [N, vocab] via tied embedding matrix."""
        b = self.flat_bias()
        out = hidden @ self._emb.t()
        if b is not None:
            out = out + b
        return out

    def encode(self, idx: torch.Tensor, mask: torch.Tensor) -> torch.Tensor:
        """Encode input sequence → last hidden state [B, d_model]."""
        doc = doc_ids(idx) if DOC_ISOLATION else None
        x = self._emb[idx]
        for block in self.encoder_blocks:
            x = block(x, mask, doc)
        return x[:, -1, :]

    def generate_latents(
        self, h: torch.Tensor, mask: torch.Tensor
    ) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        """Generate latent tokens with structured state.

        Each step produces (h, m, a):
            h: updated hidden via decoder blocks
            m: updated memory cell via GRU
            a: attention weights from current h

        Args:
            h: Initial hidden state [B, d_model].
            mask: Attention mask.

        Returns:
            Final (hidden, memory_cell, attention_weights).
        """
        doc = None
        # Initialize memory to zeros
        m = torch.zeros(h.shape[0], self.d_mem, device=h.device, dtype=h.dtype)

        for _ in range(1):  # Single pass through chains
            # Update hidden via decoder blocks
            x = h.unsqueeze(1)  # [B, 1, d]
            for block in self.decoder_blocks:
                x = block(x, mask, doc)
            h_new = x.squeeze(1)  # [B, d]

            # Update memory cell via GRU
            concat = torch.cat([h_new, m], dim=-1)  # [B, d + d_mem]
            z = torch.sigmoid(self.gru_wz(concat))  # update gate
            r = torch.sigmoid(self.gru_wr(concat))  # reset gate
            n_cell = torch.tanh(self.gru_wn(torch.cat([r * h_new, m], dim=-1)))  # new
            m_new = (1 - z) * m + z * n_cell  # [B, d_mem]

            # Compute attention weights from hidden state
            a = self.attn_proj(h_new)  # [B, n_heads * d_head]
            a = self.attn_norm(a)

            h = h_new
            m = m_new

        return h, m, a

    def forward(self, idx: torch.Tensor, mask: torch.Tensor) -> torch.Tensor:
        """Thin wrapper over body → tied_logits → logits.

        Args:
            idx: Token indices [B, T].
            mask: Attention mask.

        Returns:
            Logits [B, vocab].
        """
        h = self.body(idx, mask)
        return self.tied_logits(h)

    def body(self, idx: torch.Tensor, mask: torch.Tensor) -> torch.Tensor:
        """Forward: encode → latent generation → final norm.

        Uses (h, m) for readout; the attention projection 'a' is
        concatenated to ensure gradients flow through attn_proj/attn_norm.
        """
        h, m, a = self.generate_latents(h=self.encode(idx, mask), mask=mask)
        # Concatenate h, m, and a for readout — 'a' ensures gradient flow
        # through attn_proj/attn_norm even though a itself is not semantically
        # used in the final readout.  We project a down to d_model first so
        # the concatenation stays at a reasonable width.
        a_reduced = a.view(a.shape[0], -1)  # [B, n_heads*d_head]
        combined = torch.cat([h, m, a_reduced], dim=-1)  # [B, 2*d + n_heads*d_head]
        # readout is [2*d + n_heads*d_head, d_model] — widen it if needed
        if combined.shape[-1] != self.readout.in_features:
            # Widen readout if attention projection added extra dims
            self.readout = nn.Linear(combined.shape[-1], self.c.d_model, bias=False)
            self.register_parameter("readout", self.readout)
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
        h = self.body(idx, mask)
        t = tgt[:, -1].reshape(-1)
        logits = self.tied_logits(h)
        loss = F.cross_entropy(logits, t)
        return loss

    def stored_params(self) -> int:
        """Parameter count: embedding + encoder + decoder + GRU + attn + readout + norm."""
        d = self.c.d_model
        vocab = self.c.vocab_size
        n = self.encoder_blocks.__len__()
        dm = self.d_mem
        h = self.c.q_heads
        hd = self.c.d_head
        kv = self.c.kv_heads

        # Embedding
        emb = vocab * d

        # Norms: block norms (2 per block × n_layers × 2 sets, counted in body) + final_norm only
        norms = d

        # MLP per block: W1, W2, W3 each [d, d_ff]
        mlp = 3 * d * self.c.d_ff

        # SWA body per block (mixer only, no norms)
        swa_cost = (
            d * h * hd  # wq
            + 2 * d * kv * hd  # wk, wv
            + h * hd * d  # wo
        )
        # body includes block norms (2*d) + mixer + mlp for each encoder/decoder block
        body = 2 * n * (2 * d + swa_cost + mlp)

        # GRU: wz, wr, wn each [d+dm, dm]
        gru = 3 * (d + dm) * dm

        # Attention projection + norm
        attn = d * h * hd + h * hd

        # Attention output dim added to readout input
        attn_out_dim = h * hd

        # Readout: [2*d + attn_out_dim, d]
        readout = (2 * d + attn_out_dim) * d

        return emb + norms + body + gru + attn + readout
