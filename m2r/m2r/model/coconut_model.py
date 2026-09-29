"""CoconutModel — latent token looping (Hao et al. Meta FAIR, arXiv:2412.06769).

Encodes input through an encoder body to get the last hidden state h_T,
then autoregressively generates L_latent latent tokens through a decoder body.
Each latent token is a continuous thought (not forced through vocabulary).
Final latent state feeds into coda → logits.

Architecture:
    x → encoder[x_0...x_T] → h_T
    h_T → decoder[h_T] → latent_1
    latent_1 → decoder[latent_1] → latent_2
    ...
    latent_{L-1} → decoder[latent_{L-1}] → latent_L
    latent_L → coda → logits
"""
from __future__ import annotations

from typing import Optional

import torch
import torch.nn as nn

from ..config import ModelConfig
from .core import Block
from .mlp import RMSNorm
from .swa import doc_ids, DOC_ISOLATION


class CoconutModel(nn.Module):
    """Coconut-style latent token looping.

    Args:
        c: ModelConfig.
        n_layers: Number of shared SWA blocks for encoder/decoder (default 6).
        latent_tokens: Number of latent tokens to generate (default 4).
    """

    def __init__(
        self,
        c: ModelConfig,
        n_layers: int = 1,
        latent_tokens: int = 1,
    ) -> None:
        super().__init__()
        self.c = c
        self.latent_tokens = latent_tokens

        # Embedding: shared for input and latent (vocabulary space)
        self._emb = nn.Parameter(
            torch.randn(c.vocab_size, c.d_model) * (c.d_model ** -0.5)
        )

        # Encoder: shared SWA blocks
        self.encoder_blocks = nn.ModuleList(
            Block(c, "swa") for _ in range(n_layers)
        )

        # Decoder: shared SWA blocks (different weights from encoder)
        self.decoder_blocks = nn.ModuleList(
            Block(c, "swa") for _ in range(n_layers)
        )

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
        """Encode input sequence → last hidden state [B, d_model].

        Args:
            idx: Token indices [B, T].
            mask: Attention mask.

        Returns:
            Last hidden state [B, d_model].
        """
        doc = doc_ids(idx) if DOC_ISOLATION else None
        x = self._emb[idx]
        for block in self.encoder_blocks:
            x = block(x, mask, doc)
        return x[:, -1, :]

    def generate_latents(self, h: torch.Tensor, mask: torch.Tensor) -> torch.Tensor:
        """Generate L_latent latent tokens autoregressively.

        Each latent is a single-position sequence processed by the decoder body.

        Args:
            h: Initial hidden state [B, d_model] (from encode).
            mask: Attention mask (used by SWA blocks).

        Returns:
            Final latent state [B, d_model].
        """
        doc = None  # No document isolation for latent tokens
        for _ in range(self.latent_tokens):
            x = h.unsqueeze(1)  # [B, 1, d_model]
            for block in self.decoder_blocks:
                x = block(x, mask, doc)
            h = x.squeeze(1)  # [B, d_model]
        return h

    def forward(self, idx: torch.Tensor, mask: torch.Tensor) -> torch.Tensor:
        """Thin wrapper over body → tied_logits → logits.

        Args:
            idx: Token indices [B, T].
            mask: Attention mask from swa_mask().

        Returns:
            Logits [B, vocab].
        """
        h = self.body(idx, mask)
        return self.tied_logits(h)

    def body(self, idx: torch.Tensor, mask: torch.Tensor) -> torch.Tensor:
        """Forward: encode → latent generation → final norm.

        Args:
            idx: Token indices [B, T].
            mask: Attention mask from swa_mask().

        Returns:
            Normalized final latent state [B, d_model].
        """
        h = self.encode(idx, mask)
        h = self.generate_latents(h, mask)
        return self.nf(h)

    def full_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        loss_mask: Optional[torch.Tensor] = None,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Exact softmax loss over vocabulary.

        The target is the last token of the input (next-token prediction).
        The model produces [B, d_model] from the latent loop,
        then computes loss against tgt[:, -1] (last position target).
        """
        h = self.body(idx, mask)  # [B, d_model]
        t = tgt[:, -1].reshape(-1)  # [B]
        logits = self.tied_logits(h)  # [B, vocab]
        loss = torch.nn.functional.cross_entropy(logits, t)
        return loss

    # Alias for train.py compatibility (train.py calls model.loss(...))
    loss = full_loss

    def stored_params(self) -> int:
        """Parameter count: embedding + encoder + decoder + final norm.

        Matches LoopBlock / SandwichModel stored_params accounting.
        """
        d = self.c.d_model
        vocab = self.c.vocab_size
        n = self.encoder_blocks.__len__()

        # Embedding
        emb = vocab * d

        # Norms: 2 (attn+mlp) per block × 2 sets (encoder + decoder) + final norm
        norms = 2 * 2 * n + d

        # MLP per block: W1, W2, W3 each [d, d_ff]
        mlp = 3 * d * self.c.d_ff

        # SWA body per block: wq, wk, wv, wo (times 2 sets)
        swa_cost = (
            d * self.c.q_heads * self.c.d_head  # wq
            + 2 * (d * self.c.kv_heads * self.c.d_head)  # wk, wv
            + self.c.q_heads * self.c.d_head * d  # wo
        )
        body = 2 * n * (swa_cost + mlp)

        return emb + norms + body
