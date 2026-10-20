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
import torch.nn.functional as F

from ..config import ModelConfig
from .core import Block
from .mixin import TiedReadoutMixin
from .mlp import RMSNorm
from .swa import doc_ids, DOC_ISOLATION


class CoconutModel(TiedReadoutMixin, nn.Module):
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
        self._emb = nn.Parameter(torch.randn(c.vocab_size, c.d_model) * (c.d_model**-0.5))

        # Encoder: shared SWA blocks
        self.encoder_blocks = nn.ModuleList(Block(c, "swa") for _ in range(n_layers))

        # Decoder: shared SWA blocks (different weights from encoder)
        self.decoder_blocks = nn.ModuleList(Block(c, "swa") for _ in range(n_layers))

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
        for block in self.encoder_blocks:
            if use_checkpointing:
                x = torch.utils.checkpoint.checkpoint(block, x, mask, doc, use_reentrant=False)
            else:
                x = block(x, mask, doc)
        return x[:, -1, :]

    def generate_latents(self, h: torch.Tensor, mask: torch.Tensor, use_checkpointing: bool = False) -> torch.Tensor:
        """Generate L_latent latent tokens autoregressively.

        Each latent is a single-position sequence processed by the decoder body.

        Args:
            h: Initial hidden state [B, d_model] (from encode).
            mask: Attention mask (used by SWA blocks).
            use_checkpointing: Whether to use gradient checkpointing.

        Returns:
            Final latent state [B, d_model].
        """
        # Gradient checkpointing (activation checkpointing) is currently disabled.
        # Per [[l3-cache-optimization]]: saves ~6x activation memory but costs ~2x
        # compute. At seq_len=4096 (default grid config) memory is already fine
        # (~127MB activations vs ~2GB at seq_len=16384). Enable when seq_len >= 8192
        # or when OOM is observed on limited-memory machines.
        # To enable: pass use_checkpointing=True from full_loss() and thread through
        # to each block call (see core.py for the pattern).
        doc = None  # No document isolation for latent tokens
        for _ in range(self.latent_tokens):
            x = h.unsqueeze(1)  # [B, 1, d_model]
            for block in self.decoder_blocks:
                if use_checkpointing:
                    x = torch.utils.checkpoint.checkpoint(block, x, mask, doc, use_reentrant=False)
                else:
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

    def body(self, idx: torch.Tensor, mask: torch.Tensor, use_checkpointing: bool = False) -> torch.Tensor:
        """Forward: encode → latent generation → final norm.

        Args:
            idx: Token indices [B, T].
            mask: Attention mask from swa_mask().
            use_checkpointing: Whether to use gradient checkpointing.

        Returns:
            Normalized final latent state [B, d_model].
        """
        h = self.encode(idx, mask, use_checkpointing=use_checkpointing)
        h = self.generate_latents(h, mask, use_checkpointing=use_checkpointing)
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
        h = self.body(idx, mask, use_checkpointing=use_checkpointing)  # [B, d_model]
        t = tgt[:, -1].reshape(-1)  # [B]
        logits = self.tied_logits(h)  # [B, vocab]
        if loss_mask is None:
            return torch.nn.functional.cross_entropy(logits, t)
        w = loss_mask[:, -1].to(h.dtype)
        nll = torch.nn.functional.cross_entropy(logits, t, reduction="none")
        return (nll * w).sum() / w.sum().clamp(min=1.0)

    # Alias for train.py compatibility (train.py calls model.loss(...))
    loss = full_loss

    def compiled_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Compiled loss function for torch.compile.

        Wraps full_loss logic in a method that Dynamo can trace. The body,
        tied logit readout, and loss computation all run inside a single
        compiled graph, so both forward and backward benefit.

        Args:
            idx: Token indices [1, T].
            tgt: Target indices [1, T] (used to gather per-token loss).
            mask: Attention mask (passed to body).
            use_checkpointing: If True, enables gradient checkpointing.

        Returns:
            Scalar loss tensor with gradient computed through the compiled graph.
        """
        h = self.body(idx, mask, use_checkpointing=use_checkpointing).reshape(-1, self.c.d_model)
        t = tgt.reshape(-1)
        lp = []
        for i in range(0, h.shape[0], 512):
            z = self.tied_logits(h[i : i + 512]).float()
            lp.append(F.log_softmax(z, -1).gather(1, t[i : i + 512, None])[:, 0])
        lp = torch.cat(lp)
        return -lp.mean()

    def enable_compile(self, mode: str = "reduce-overhead") -> None:
        """Compile the forward+loss path with torch.compile.

        Wraps compiled_loss in a torch.compile'd version for the training loop.
        Must be called after model is on device and has been initialized.

        Args:
            mode: torch.compile mode. "reduce-overhead" is recommended for
                  large batch-like workloads (fewer kernel launches, cached
                  autograd engine).
        """
        self._compiled_loss_fn = torch.compile(
            self.compiled_loss,
            mode=mode,
            dynamic=False,
        )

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
