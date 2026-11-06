"""CodiModel — Chain-of-Discovery with Implicit reasoning (CODI).

Extends CoconutModel with an additional "discovery head" that predicts
a vocabulary distribution at each latent step, alongside the standard
latent continuation.

Architecture:
    x → encoder → h_T
    h_T → decoder → latent_1 → discovery_head → vocab_pred_1
    latent_1 → decoder → latent_2 → discovery_head → vocab_pred_2
    ...
    latent_L → (no discovery) → final state → tied_logits

Loss = CE(latent) + λ * CE(discovery)

Reference: "Chain-of-Discovery with Implicit reasoning" (CODI).
"""

from __future__ import annotations

from typing import List, Optional, Tuple

import torch
import torch.nn as nn
import torch.nn.functional as F

from ..config import ModelConfig
from .core import Block
from .mixin import TiedReadoutMixin
from .mlp import RMSNorm
from .swa import doc_ids, DOC_ISOLATION


class CodiModel(TiedReadoutMixin, nn.Module):
    """CODI-style latent token chain with discovery head.

    Args:
        c: ModelConfig.
        n_layers: Number of decoder blocks (default 6).
        latent_tokens: Number of latent tokens to generate (default 4).
        discovery_lambda: Weight for discovery loss (default 0.1).
    """

    def __init__(
        self,
        c: ModelConfig,
        n_layers: int = 1,
        latent_tokens: int = 1,
        discovery_lambda: float = 1.0,
    ) -> None:
        super().__init__()
        self.c = c
        self.latent_tokens = latent_tokens
        self.discovery_lambda = discovery_lambda

        # Shared embedding
        self._emb = nn.Parameter(torch.randn(c.vocab_size, c.d_model) * (c.d_model**-0.5))

        # Build layer types: NoPE layers first (if enabled), then swa.
        nope_count = 0
        if c.nope_layers > 0:
            nope_count = c.nope_layers
        effective_types: list[str] = []
        if nope_count > 0:
            effective_types.extend(["nope"] * nope_count)
        base_count = n_layers - nope_count
        effective_types.extend(["swa"] * base_count)
        assert len(effective_types) == n_layers

        # Encoder: NoPE + SWA blocks
        self.encoder_blocks = nn.ModuleList(
            Block(c, k, nope_log_a=c.nope_log_a) for k in effective_types
        )

        # Decoder: NoPE + SWA blocks
        self.decoder_blocks = nn.ModuleList(
            Block(c, k, nope_log_a=c.nope_log_a) for k in effective_types
        )

        # Discovery head: [d_model, vocab]
        self.discovery_head = nn.Linear(c.d_model, c.vocab_size, bias=False)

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
        for block in self.encoder_blocks:
            if use_checkpointing:
                x = torch.utils.checkpoint.checkpoint(block, x, mask, doc, use_reentrant=False)
            else:
                x = block(x, mask, doc)
        return x[:, -1, :]

    def generate_latents(
        self,
        h: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> Tuple[torch.Tensor, List[torch.Tensor]]:
        """Generate L_latent latent tokens autoregressively with discovery.

        Each latent token also produces a discovery vocabulary prediction.

        Args:
            h: Initial hidden state [B, d_model].
            mask: Attention mask.
            use_checkpointing: Unused (placeholder for interface compatibility).

        Returns:
            Final latent state [B, d_model] and list of discovery states.
        """
        # Gradient checkpointing (activation checkpointing) is currently disabled.
        # Per [[l3-cache-optimization]]: saves ~6x activation memory but costs ~2x
        # compute. At seq_len=4096 (default grid config) memory is already fine
        # (~127MB activations vs ~2GB at seq_len=16384). Enable when seq_len >= 8192
        # or when OOM is observed on limited-memory machines.
        # To enable: pass use_checkpointing=True from full_loss() and thread through
        # to each block call (see core.py for the pattern).
        doc = None
        discovery_states: List[torch.Tensor] = []
        for step in range(self.latent_tokens):
            x = h.unsqueeze(1)  # [B, 1, d]
            for block in self.decoder_blocks:
                if use_checkpointing:
                    x = torch.utils.checkpoint.checkpoint(block, x, mask, doc, use_reentrant=False)
                else:
                    x = block(x, mask, doc)
            h = x.squeeze(1)  # [B, d]

            # Store discovery state at every step except the last
            if step < self.latent_tokens - 1:
                discovery_states.append(h)

        return h, discovery_states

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

    def body(
        self,
        idx: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Forward: encode → latent generation → final norm."""
        h = self.encode(idx, mask, use_checkpointing=use_checkpointing)
        h, _ = self.generate_latents(h, mask, use_checkpointing=use_checkpointing)
        return self.nf(h)

    def full_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        loss_mask: Optional[torch.Tensor] = None,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Loss = CE(latent) + λ * CE(discovery).

        The target is the last token of the input. Discovery tokens
        are supervised against the same target (vocab prediction).

        Args:
            idx: Token indices [B, T].
            tgt: Target indices [B, T].
            mask: Attention mask.
            loss_mask: Optional per-token mask.
            use_checkpointing: Unused (placeholder for interface compatibility).

        Returns:
            Combined loss scalar.
        """
        h = self.encode(idx, mask, use_checkpointing=use_checkpointing)
        _, discovery_states = self.generate_latents(h, mask, use_checkpointing=use_checkpointing)

        # Latent loss: cross-entropy on final latent state
        h_final = self.nf(h)
        t = tgt[:, -1].reshape(-1)  # [B]
        logits = self.tied_logits(h_final)  # [B, vocab]

        if loss_mask is None:
            latent_loss = F.cross_entropy(logits, t)
        else:
            w = loss_mask[:, -1].to(h.dtype)  # [B]
            nll = F.cross_entropy(logits, t, reduction="none")  # [B]
            latent_loss = (nll * w).sum() / w.sum().clamp(min=1.0)

        # Discovery loss: average CE over all discovery steps
        if discovery_states:
            disc_logits_list = []
            for ds in discovery_states:
                dl = self.discovery_head(ds)  # [B, vocab]
                disc_logits_list.append(dl)

            # Stack: [n_disc_steps, B, vocab]
            disc_logits_stack = torch.stack(disc_logits_list)

            # Repeat target: [n_disc_steps, B]
            t_expanded = t.unsqueeze(0).expand(disc_logits_stack.shape[0], -1)

            if loss_mask is None:
                disc_loss = F.cross_entropy(
                    disc_logits_stack.reshape(-1, self.c.vocab_size),
                    t_expanded.reshape(-1),
                    ignore_index=-100,
                )
            else:
                # Repeat mask across discovery steps: [n_disc_steps, B]
                w = loss_mask[:, -1].to(h.dtype)  # [B]
                w_expanded = w.unsqueeze(0).expand(disc_logits_stack.shape[0], -1)
                nll_disc = F.cross_entropy(
                    disc_logits_stack.reshape(-1, self.c.vocab_size),
                    t_expanded.reshape(-1),
                    reduction="none",
                    ignore_index=-100,
                )
                # nll_disc is [n_disc_steps * B]; reshape and weight
                nll_disc = nll_disc.reshape(disc_logits_stack.shape[0], -1)
                w_expanded_2d = w.unsqueeze(0).expand(nll_disc.shape[0], -1)
                disc_loss = (nll_disc * w_expanded_2d).sum() / w_expanded_2d.sum().clamp(min=1.0)

            loss = latent_loss + self.discovery_lambda * disc_loss
        else:
            loss = latent_loss

        return loss

    # Alias for train.py compatibility (train.py calls model.loss(...))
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

        Latent loss + discovery loss, both targeting last token.
        """
        h = self.encode(idx, mask, use_checkpointing=use_checkpointing)
        _, discovery_states = self.generate_latents(h, mask, use_checkpointing=use_checkpointing)

        h_final = self.nf(h)
        t = tgt[:, -1].reshape(-1)  # [B]
        logits = self.tied_logits(h_final)  # [B, vocab]

        latent_loss = F.cross_entropy(logits, t)

        if discovery_states:
            disc_logits_list = []
            for ds in discovery_states:
                dl = self.discovery_head(ds)
                disc_logits_list.append(dl)

            disc_logits_stack = torch.stack(disc_logits_list)  # [n_disc, B, vocab]
            t_expanded = t.unsqueeze(0).expand(disc_logits_stack.shape[0], -1)

            disc_loss = F.cross_entropy(
                disc_logits_stack.reshape(-1, self.c.vocab_size),
                t_expanded.reshape(-1),
                ignore_index=-100,
            )

            loss = latent_loss + self.discovery_lambda * disc_loss
        else:
            loss = latent_loss

        return loss

    def stored_params(self) -> int:
        """Parameter count: embedding + encoder + decoder + discovery head + final norm."""
        d = self.c.d_model
        vocab = self.c.vocab_size
        n = self.encoder_blocks.__len__()
        h = self.c.q_heads
        hd = self.c.d_head
        kv = self.c.kv_heads

        # Embedding
        emb = vocab * d

        # Norms: 2 per block × n_layers × 2 sets (encoder + decoder) + final norm
        norms = 4 * d * n + d

        # MLP per block: W1, W2, W3 each [d, d_ff]
        mlp = 3 * d * self.c.d_ff

        # SWA body per block
        swa_cost = (
            d * h * hd  # wq
            + 2 * d * kv * hd  # wk, wv
            + h * hd * d  # wo
        )
        # 2 sets: encoder + decoder
        body = 2 * n * (swa_cost + mlp)

        # Discovery head: [d, vocab]
        discovery = d * vocab

        return emb + norms + body + discovery
