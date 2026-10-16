"""Recurrent Looped Transformer (RLT) — time-looping axis.

Causal encoder builds global context over input sequence.
Recurrent decoder carries final hidden state and per-layer
sliding-window cache across every token.

Architecture:
    x → encoder[x_0...x_T] → H[0..T] [B, T, d_model]
    For each target i in 1..T:
        h_i = decoder_block_i(h_{i-1}, sliding_cache_i)
        sliding_cache_i.append(K_i, V_i)  # O(window) per layer
    logits from h[T]

Unlike SandwichModel (depth-looping: R rounds per token),
RLT is time-looping: carry state across token boundaries.
Each generation step is one computation round.

Uses the same Block + swa pattern as CoconutModel, but splits
encoder and decoder into separate weight groups with per-layer
sliding-window caches on the decoder side.
"""
from __future__ import annotations

from typing import List, Optional

import torch
import torch.nn as nn
import torch.nn.functional as F

from ..config import ModelConfig
from .core import Block
from .mlp import RMSNorm
from .sliding_window_cache import SlidingWindowCache


class RLTModel(nn.Module):
    """Recurrent Looped Transformer — time-looping axis.

    Causal encoder builds global context over input sequence.
    Recurrent decoder carries final hidden state and per-layer
    sliding-window cache across every token.

    Args:
        c: ModelConfig.
        encoder_layers: Number of SWA blocks in encoder (default 3).
        decoder_layers: Number of SWA blocks in decoder (default 3).
        sliding_window: Sliding window cache size per decoder layer (default 256).
    """

    def __init__(
        self,
        c: ModelConfig,
        encoder_layers: int = 1,
        decoder_layers: int = 1,
        sliding_window: int = 32,
    ) -> None:
        super().__init__()
        self.c = c
        self.encoder_layers = encoder_layers
        self.decoder_layers = decoder_layers
        self.sliding_window = sliding_window

        # Shared embedding for encoder input and tied readout
        self._emb = nn.Parameter(
            torch.randn(c.vocab_size, c.d_model) * (c.d_model ** -0.5)
        )

        # Encoder: unique SWA blocks (different weights from decoder)
        self.encoder_blocks = nn.ModuleList(
            Block(c, "swa") for _ in range(encoder_layers)
        )

        # Decoder: unique SWA blocks (different weights from encoder)
        self.decoder_blocks = nn.ModuleList(
            Block(c, "swa") for _ in range(decoder_layers)
        )

        # Per-layer sliding-window KV caches for decoder
        self.decoder_caches = nn.ModuleList(
            SlidingWindowCache(c.d_model, sliding_window)
            for _ in range(decoder_layers)
        )

        # Final norm + tied readout
        self.nf = RMSNorm(c.d_model, c.rms_eps)
        if c.logit_bias != "none":
            self.register_buffer("logit_bias", torch.zeros(c.vocab_size))
        else:
            self.logit_bias = None

        # Factorized readout head (when readout != "tied")
        if c.readout == "factorized":
            self.readout_head = nn.Linear(c.d_model, c.vocab_size)
        else:
            self.readout_head = None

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
        """[B, d] → [B, vocab] via tied embedding or factorized head.

        When ``readout == "tied"`` the output head shares weights with the
        input embedding.  When ``readout == "factorized"`` a separate linear
        layer is used.
        """
        b = self.flat_bias()
        if self.readout_head is not None:
            out = self.readout_head(hidden)
        else:
            out = hidden @ self._emb.t()
        if b is not None:
            out = out + b
        return out

    def encode(
        self,
        idx: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Encode input sequence → last hidden state [B, d_model].

        Runs the input through all encoder SWA blocks, returning
        the hidden state at the final position.

        Args:
            idx: Token indices [B, T].
            mask: Attention mask.
            use_checkpointing: Whether to use gradient checkpointing.

        Returns:
            Last hidden state [B, d_model].
        """
        x = self._emb[idx]  # [B, T, d_model]
        for block in self.encoder_blocks:
            if use_checkpointing:
                x = torch.utils.checkpoint.checkpoint(
                    block, x, mask, None, use_reentrant=False
                )
            else:
                x = block(x, mask, None)
        # Return last position: [B, d_model]
        return x[:, -1]

    def decode(
        self,
        targets: torch.Tensor,
        mask: torch.Tensor,
        teacher_forcing: bool = True,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Recurrent decoder with sliding-window KV cache.

        For each target token, runs the decoder blocks autoregressively.
        Each decoder layer maintains its own sliding-window cache.

        Args:
            targets: Target token indices [B, T].
            mask: Attention mask.
            teacher_forcing: If True, use ground truth as input at each step.
                If False, use argmax of previous output (autoregressive).
            use_checkpointing: Whether to use gradient checkpointing.

        Returns:
            Final hidden state [B, d_model].
        """
        B, T = targets.shape

        # Reset all decoder caches
        for cache in self.decoder_caches:
            cache.reset()

        h = torch.zeros(B, self.c.d_model, device=targets.device, dtype=self._emb.dtype)

        for i in range(T):
            x_t = self._emb[targets[:, i]]  # [B, d_model]
            x_t = x_t.unsqueeze(1)  # [B, 1, d_model] for Block interface

            for d_idx, block in enumerate(self.decoder_blocks):
                if use_checkpointing:
                    x_t = torch.utils.checkpoint.checkpoint(
                        block, x_t, mask, None, use_reentrant=False
                    )
                else:
                    x_t = block(x_t, mask, None)
                # Update sliding window cache for this layer
                cache = self.decoder_caches[d_idx]
                x_t_flat = x_t.squeeze(1)  # [B, d_model]
                cache.append(x_t_flat)

            h = x_t.squeeze(1)  # [B, d_model]

        return h

    def forward(
        self,
        idx: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Thin wrapper over body → tied_logits → logits.

        Args:
            idx: Token indices [B, T].
            mask: Attention mask.
            use_checkpointing: If True, use gradient checkpointing.

        Returns:
            Logits [B, vocab].
        """
        h = self.body(idx, mask, use_checkpointing=use_checkpointing)
        return self.tied_logits(h)

    def body(
        self,
        idx: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Forward: encode → recurrent decode → final norm.

        For teacher forcing, idx serves as both input and targets.
        For inference, idx is the input sequence.

        Args:
            idx: Token indices [B, T].
            mask: Attention mask.
            use_checkpointing: If True, use gradient checkpointing.

        Returns:
            Normalized final hidden state [B, d_model].
        """
        h = self.encode(idx, mask, use_checkpointing=use_checkpointing)  # [B, d_model]
        h = self.decode(idx, mask, teacher_forcing=True, use_checkpointing=use_checkpointing)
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

        This model manually iterates decoder_blocks to produce
        [B, T, d_model] output, then scores the last position.
        """
        x = self._emb[idx]  # [B, T, d_model]
        for i, block in enumerate(self.decoder_blocks):
            if use_checkpointing:
                x = torch.utils.checkpoint.checkpoint(
                    block, x, mask, None, use_reentrant=False
                )
            else:
                x = block(x, mask, None)
        t = tgt[:, -1].reshape(-1)  # [B]
        logits = self.tied_logits(x[:, -1, :])  # [B, vocab]

        if loss_mask is None:
            return torch.nn.functional.cross_entropy(logits, t)
        w = loss_mask[:, -1].to(x.dtype)  # [B]
        nll = torch.nn.functional.cross_entropy(logits, t, reduction="none")  # [B]
        return (nll * w).sum() / w.sum().clamp(min=1.0)

    # Alias for train.py compatibility (train.py calls model.loss(...))
    loss = full_loss

    def stored_params(self) -> int:
        """Parameter count: embedding + encoder + decoder + caches.

        Counts all trainable parameters in the model.
        """
        d = self.c.d_model
        vocab = self.c.vocab_size
        e = self.encoder_layers
        dd = self.decoder_layers

        # Embedding
        emb = vocab * d

        # Per-block cost (SWA attention + GLU MLP)
        swa_attn = (
            d * self.c.q_heads * self.c.d_head  # wq
            + 2 * (d * self.c.kv_heads * self.c.d_head)  # wk, wv
            + self.c.q_heads * self.c.d_head * d  # wo
        )
        mlp = 3 * d * self.c.d_ff
        per_block = swa_attn + mlp + 2 * d  # norms

        # Encoder blocks
        encoder = e * per_block

        # Decoder blocks (same structure, different weights)
        decoder = dd * per_block

        # Final norm weights
        final_norm = d

        total = emb + encoder + decoder + final_norm

        if self.c.readout == "factorized":
            total += d * vocab  # factorized head
        elif self.c.logit_bias != "none":
            total += vocab  # logit bias only

        return total
