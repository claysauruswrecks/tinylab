"""LotusModel — Long Output Thinking Using Latent Tokens (LOTUS).

Extends CoconutModel with multiple parallel latent token chains that
attend to each other via a shared attention pool.

Architecture:
    x → encoder[x_0...x_T] → h_T
    h_T → decoder_chains[chain_0...chain_{N-1}] → pooled latents
    pooled latents → pool_attention → aggregated state
    aggregated state → final norm → logits

Each chain has independent decoder weights. At every latent step,
all chains update, then a shared pool attention layer aggregates
all chain states.

Reference: "Long Output Thinking Using Latent Tokens" (LOTUS).
"""
from __future__ import annotations

from typing import List, Optional, Tuple

import torch
import torch.nn as nn
import torch.nn.functional as F

from ..config import ModelConfig
from ..model.core import Block
from ..model.mixin import TiedReadoutMixin
from ..model.mlp import RMSNorm
from ..model.swa import doc_ids, DOC_ISOLATION


class PoolAttention(nn.Module):
    """Self-attention over the pooled [B, n_chains, d_model] representation.

    Projects the concatenated chain states into Q/K/V space, runs
    standard self-attention, then projects back to d_model.

    Args:
        c: ModelConfig.
    """

    def __init__(self, c: ModelConfig) -> None:
        super().__init__()
        self.c = c
        self.d_model = c.d_model
        self.n_heads = c.q_heads
        self.d_head = c.d_head

        self.wq = nn.Linear(self.d_model, self.n_heads * self.d_head, bias=False)
        self.wk = nn.Linear(self.d_model, self.n_heads * self.d_head, bias=False)
        self.wv = nn.Linear(self.d_model, self.n_heads * self.d_head, bias=False)
        self.wo = nn.Linear(self.n_heads * self.d_head, self.d_model, bias=False)

        self.norm = RMSNorm(self.d_model, c.rms_eps)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """Pool attention over [B, n_chains, d_model].

        Args:
            x: Pooled chain states [B, n_chains, d_model].

        Returns:
            Attention output [B, d_model].
        """
        B, n_chains, d = x.shape
        h = self.norm(x)  # [B, n_chains, d]

        # Project to Q, K, V: [B, n_chains, n_heads*d_head]
        q = self.wq(h).view(B, n_chains, self.n_heads, self.d_head).transpose(1, 2)  # [B, h, n, d]
        k = self.wk(h).view(B, n_chains, self.n_heads, self.d_head).transpose(1, 2)
        v = self.wv(h).view(B, n_chains, self.n_heads, self.d_head).transpose(1, 2)

        # Scaled dot-product attention
        scores = torch.matmul(q, k.transpose(-2, -1)) / (self.d_head ** 0.5)  # [B, h, n, n]
        attn = F.softmax(scores, dim=-1)
        out = torch.matmul(attn, v)  # [B, h, n, d]

        # Project back to d_model
        out = out.transpose(1, 2).contiguous().view(B, n_chains, self.n_heads * self.d_head)  # [B, n, head_dim]
        return self.wo(out)  # [B, n, d_model]


class LotusModel(TiedReadoutMixin, nn.Module):
    """Lotus-style multi-chain latent token looping.

    Args:
        c: ModelConfig.
        n_layers: Number of decoder blocks per chain (default 6).
        n_chains: Number of parallel latent chains (default 4).
    """

    def __init__(
        self,
        c: ModelConfig,
        n_layers: int = 6,
        n_chains: int = 4,
    ) -> None:
        super().__init__()
        self.c = c
        self.n_chains = n_chains

        # Shared embedding
        self._emb = nn.Parameter(
            torch.randn(c.vocab_size, c.d_model) * (c.d_model ** -0.5)
        )

        # Encoder: shared SWA blocks
        self.encoder_blocks = nn.ModuleList(
            Block(c, "swa") for _ in range(n_layers)
        )

        # Decoder blocks: N independent chains, each with its own blocks
        self.decoder_blocks = nn.ModuleList([
            nn.ModuleList(Block(c, "swa") for _ in range(n_layers))
            for _ in range(n_chains)
        ])

        # Shared pool attention over all chain states
        self.pool_attn = PoolAttention(c)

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

    def generate_latents(
        self, h: torch.Tensor, mask: torch.Tensor, use_checkpointing: bool = False
    ) -> torch.Tensor:
        """Generate latent tokens through N parallel chains.

        Each chain independently processes the latent token. At each step,
        a pool attention layer aggregates states from all chains.

        Args:
            h: Initial hidden state [B, d_model] (from encode).
            mask: Attention mask.
            use_checkpointing: Whether to use gradient checkpointing.

        Returns:
            Final aggregated latent state [B, d_model].
        """
        # Gradient checkpointing (activation checkpointing) is currently disabled.
        # Per [[l3-cache-optimization]]: saves ~6x activation memory but costs ~2x
        # compute. At seq_len=4096 (default grid config) memory is already fine
        # (~127MB activations vs ~2GB at seq_len=16384). Enable when seq_len >= 8192
        # or when OOM is observed on limited-memory machines.
        # To enable: pass use_checkpointing=True from full_loss() and thread through
        # to each block call (see core.py for the pattern).
        n_chains = self.n_chains
        # Initialize one latent per chain from the encoded state
        states: List[torch.Tensor] = []
        for _ in range(n_chains):
            states.append(h.clone())

        for _ in range(1):  # Single pass through chains (1 latent step)
            # Each chain processes its own latent state
            pooled = torch.stack(states, dim=1)  # [B, n_chains, d]
            for i, chain_blocks in enumerate(self.decoder_blocks):
                x = states[i].unsqueeze(1)  # [B, 1, d]
                for block in chain_blocks:
                    if use_checkpointing:
                        x = torch.utils.checkpoint.checkpoint(block, x, mask, None, use_reentrant=False)
                    else:
                        x = block(x, mask, None)
                states[i] = x.squeeze(1)  # [B, d]

            # Pool attention aggregates all chain states
            pooled = torch.stack(states, dim=1)  # [B, n_chains, d]
            pooled_out = self.pool_attn(pooled)  # [B, n_chains, d]
            # Average across chains to get [B, d] for residual addition
            pooled_out = pooled_out.mean(dim=1)  # [B, d]

            # Residual: each chain gets pool feedback
            for i in range(n_chains):
                states[i] = states[i] + pooled_out

        # Average chain states for final output
        final = torch.stack(states, dim=1).mean(dim=1)  # [B, d]
        return final

    def body(
        self, idx: torch.Tensor, mask: torch.Tensor, use_checkpointing: bool = False
    ) -> torch.Tensor:
        """Forward: encode → latent generation → final norm."""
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
        """Exact softmax loss over vocabulary."""
        h = self.body(idx, mask, use_checkpointing=use_checkpointing)
        t = tgt[:, -1].reshape(-1)
        logits = self.tied_logits(h)
        if loss_mask is None:
            return F.cross_entropy(logits, t)
        w = loss_mask[:, -1].to(h.dtype)
        nll = F.cross_entropy(logits, t, reduction="none")
        return (nll * w).sum() / w.sum().clamp(min=1.0)

    # Alias for train.py compatibility (train.py calls model.loss(...))
    loss = full_loss

    def stored_params(self) -> int:
        """Parameter count: embedding + encoder + decoder chains + pool attn + final norm.

        Uses the same per-block arithmetic as Block:
            norms(2*d) + mixer(hd*h*d + 2*hd*kv*d) + mlp(3*d*d_ff)
        """
        d = self.c.d_model
        vocab = self.c.vocab_size
        n = self.encoder_blocks.__len__()
        nc = self.n_chains
        h = self.c.q_heads
        hd = self.c.d_head
        kv = self.c.kv_heads

        # Per-block cost (Block class: 2 norms + SWA mixer + GLU-MLP)
        block_norms = 2 * d
        swa_mixer = d * h * hd + 2 * d * kv * hd + h * hd * d
        mlp = 3 * d * self.c.d_ff
        per_block = block_norms + swa_mixer + mlp

        # Embedding
        emb = vocab * d

        # Encoder: n layers
        encoder = n * per_block

        # Decoder: nc chains × n layers
        decoder = nc * n * per_block

        # Pool attention: wq + wk + wv + wo + norm(d_model)
        head_dim = h * hd
        pool_attn = 3 * d * head_dim + head_dim * d + d

        # Final norm
        final_norm = d

        return emb + encoder + decoder + pool_attn + final_norm
