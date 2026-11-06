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

from typing import Optional, Tuple

import torch
import torch.nn as nn
import torch.nn.functional as F

from ..config import ModelConfig
from .core import Block
from .mixin import TiedReadoutMixin
from .mlp import RMSNorm
from .swa import doc_ids, DOC_ISOLATION


class SimCoTModel(TiedReadoutMixin, nn.Module):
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

        # GRU cell for memory update: [2*d_model, d_mem] (concat h + prev_m)
        self.gru_wz = nn.Linear(c.d_model + self.d_mem, self.d_mem, bias=False)  # update
        self.gru_wr = nn.Linear(c.d_model + self.d_mem, self.d_mem, bias=False)  # reset
        self.gru_wn = nn.Linear(c.d_model + self.d_mem, self.d_mem, bias=False)  # new

        # Attention state projection: h → attention weights
        self.attn_proj = nn.Linear(c.d_model, c.d_head * c.q_heads, bias=False)
        self.attn_norm = RMSNorm(c.q_heads * c.d_head, c.rms_eps)

        # Readout from (h, m, a) concatenation: [d_model + d_mem + n_heads*d_head, d_model]
        attn_out_dim = c.q_heads * c.d_head
        readout_in = c.d_model + self.d_mem + attn_out_dim
        self.readout = nn.Linear(readout_in, c.d_model, bias=False)
        self._readout_in_features = readout_in  # for dynamic widening check

        # Final norm + tied readout
        self.nf = RMSNorm(c.d_model, c.rms_eps)
        if c.logit_bias != "none":
            self.register_buffer("logit_bias", torch.zeros(c.vocab_size))
        else:
            self.logit_bias = None

        # Separate BCE head: d_model → vocab_size (independent of tied embeddings)
        self.bce_head = nn.Linear(c.d_model, c.vocab_size, bias=False)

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
        self, h: torch.Tensor, mask: torch.Tensor, use_checkpointing: bool = False
    ) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        """Generate latent tokens with structured state.

        Each step produces (h, m, a):
            h: updated hidden via decoder blocks
            m: updated memory cell via GRU
            a: attention weights from current h

        Args:
            h: Initial hidden state [B, d_model].
            mask: Attention mask.
            use_checkpointing: Whether to use gradient checkpointing.

        Returns:
            Final (hidden, memory_cell, attention_weights).
        """
        # Gradient checkpointing (activation checkpointing) is currently disabled.
        # Per [[l3-cache-optimization]]: saves ~6x activation memory but costs ~2x
        # compute. At seq_len=4096 (default grid config) memory is already fine
        # (~127MB activations vs ~2GB at seq_len=16384). Enable when seq_len >= 8192
        # or when OOM is observed on limited-memory machines.
        # To enable: pass use_checkpointing=True from full_loss() and thread through
        # to each block call (see core.py for the pattern).
        doc = None
        # Initialize memory to zeros
        m = torch.zeros(h.shape[0], self.d_mem, device=h.device, dtype=h.dtype)

        for _ in range(1):  # Single pass through chains
            # Update hidden via decoder blocks
            x = h.unsqueeze(1)  # [B, 1, d]
            for block in self.decoder_blocks:
                if use_checkpointing:
                    x = torch.utils.checkpoint.checkpoint(block, x, mask, doc, use_reentrant=False)
                else:
                    x = block(x, mask, doc)
            h_new = x.squeeze(1)  # [B, d]

            # Update memory cell via GRU
            concat = torch.cat([h_new, m], dim=-1)  # [B, d + d_mem]
            z = torch.sigmoid(self.gru_wz(concat))  # update gate
            r = torch.sigmoid(self.gru_wr(concat))  # reset gate
            # r is [B, d_mem]; expand to [B, d_model] so it can gate h_new
            r_exp = r.repeat_interleave(self.c.d_model // self.d_mem, dim=-1)  # [B, d_model]
            n_cell = torch.tanh(self.gru_wn(torch.cat([r_exp * h_new, m], dim=-1)))  # new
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

    def body(self, idx: torch.Tensor, mask: torch.Tensor, use_checkpointing: bool = False) -> torch.Tensor:
        """Forward: encode → latent generation → final norm.

        Uses (h, m) for readout; the attention projection 'a' is
        concatenated to ensure gradients flow through attn_proj/attn_norm.
        """
        h, m, a = self.generate_latents(
            h=self.encode(idx, mask, use_checkpointing=use_checkpointing),
            mask=mask,
            use_checkpointing=use_checkpointing,
        )
        # Concatenate h, m, and a for readout — 'a' ensures gradient flow
        # through attn_proj/attn_norm even though a itself is not semantically
        # used in the final readout.  We project a down to d_model first so
        # the concatenation stays at a reasonable width.
        a_reduced = a.view(a.shape[0], -1)  # [B, n_heads*d_head]
        combined = torch.cat([h, m, a_reduced], dim=-1)  # [B, d + d_mem + n_heads*d_head]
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
        h = self.body(idx, mask, use_checkpointing=use_checkpointing)
        t = tgt[:, -1].reshape(-1)
        logits = self.tied_logits(h)
        if loss_mask is None:
            return F.cross_entropy(logits, t)
        w = loss_mask[:, -1].to(h.dtype)  # [B]
        nll = F.cross_entropy(logits, t, reduction="none")  # [B]
        return (nll * w).sum() / w.sum().clamp(min=1.0)

    # Alias for train.py compatibility (train.py calls model.loss(...))
    loss = full_loss

    def bce_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        loss_mask: Optional[torch.Tensor] = None,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Binary cross-entropy loss over vocabulary dimension.

        Uses a separate linear head (bce_head: d_model → vocab_size) so it
        does not interfere with the tied-embedding readout used by full_loss().

        Args:
            idx: Token indices [B, T].
            tgt: Target token indices [B, T].
            mask: Attention mask.
            loss_mask: Optional per-sample mask [B].
            use_checkpointing: Whether to use gradient checkpointing.

        Returns:
            Scalar BCE loss.
        """
        h = self.body(idx, mask, use_checkpointing=use_checkpointing)
        t = tgt[:, -1].reshape(-1)  # [B]

        # BCE head produces logits [B, vocab_size]
        bce_logits = self.bce_head(h)  # [B, vocab_size]

        # Build binary target vector: 1-hot at target position
        B = t.shape[0]
        targets = torch.zeros(B, self.c.vocab_size, dtype=h.dtype, device=h.device)
        targets.scatter_(1, t.unsqueeze(1), 1.0)  # [B, vocab_size]

        # BCE with logits (numerically stable)
        bce = F.binary_cross_entropy_with_logits(bce_logits, targets, reduction="none")  # [B, vocab_size]

        if loss_mask is None:
            return bce.mean()
        w = loss_mask[:, -1].to(h.dtype)  # [B]
        per_sample = bce.sum(dim=1)  # [B]
        return (per_sample * w).sum() / w.sum().clamp(min=1.0)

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
        """Parameter count: embedding + encoder + decoder + GRU + attn + readout + norm + bce_head."""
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

        # BCE head: [d_model, vocab_size]
        bce_head = d * vocab

        return emb + norms + body + gru + attn + readout + bce_head
