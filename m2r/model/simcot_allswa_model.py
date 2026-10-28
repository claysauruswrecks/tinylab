"""SimCoT-AllSWA — Single-path all-SWA with SimCoT structured memory.

This is the all-SWA version of SimCoTModel. It merges the encoder/decoder
split into a single path of SWA blocks, keeping the GRU memory and
attention-projection readout from SimCoT.

Architecture:
    x → SWA blocks (n_layers) → h_T
    h_T → GRU update → (h', m')
    (h', m') → attention projection → (h, m, a)
    (h, m, a) → readout → logits

Each latent step carries:
    - h: hidden state [B, d_model] via SWA blocks
    - m: memory cell [B, d_mem] via GRU update
    - a: attention over previous attention weights [B, T_ctx, d_head]

Reference: \"Structured Implicit Memory with Chain-of-Thought\" (SIM-CoT).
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


class SimCoTAllSWAModel(TiedReadoutMixin, nn.Module):
    """Single-path all-SWA SimCoT with structured memory.

    Args:
        c: ModelConfig.
        n_layers: Number of SWA blocks (default 6).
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

        # Single path: shared SWA blocks (all-SWA, no encoder/decoder split)
        self.blocks = nn.ModuleList(Block(c, "swa") for _ in range(n_layers))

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

    def forward(self, idx: torch.Tensor, mask: torch.Tensor) -> torch.Tensor:
        """Thin wrapper over body -> tied_logits -> logits.

        Args:
            idx: Token indices [B, T].
            mask: Attention mask.

        Returns:
            Logits [B, vocab].
        """
        h = self.body(idx, mask)
        return self.tied_logits(h)

    def body(self, idx: torch.Tensor, mask: torch.Tensor, use_checkpointing: bool = False) -> torch.Tensor:
        """Forward: SWA path -> latent generation -> final norm."""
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
        concat = torch.cat([h, m], dim=-1)  # [B, d + d_mem]
        z = torch.sigmoid(self.gru_wz(concat))  # update gate
        r = torch.sigmoid(self.gru_wr(concat))  # reset gate
        r_exp = r.repeat_interleave(self.c.d_model // self.d_mem, dim=-1)  # [B, d_model]
        n_cell = torch.tanh(self.gru_wn(torch.cat([r_exp * h, m], dim=-1)))  # new
        m_new = (1 - z) * m + z * n_cell  # [B, d_mem]

        # Attention weights
        a = self.attn_proj(h)  # [B, n_heads * d_head]
        a = self.attn_norm(a)

        # Concatenate h, m, and a for readout
        a_reduced = a.view(a.shape[0], -1)  # [B, n_heads*d_head]
        combined = torch.cat([h, m_new, a_reduced], dim=-1)  # [B, d + d_mem + n_heads*d_head]
        h_read = self.readout(combined)  # [B, d_model]
        return self.nf(h_read)

    def full_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        loss_mask: Optional[torch.Tensor] = None,
        use_checkpointing: bool = False,
        label_smoothing: float = 0.0,
    ) -> torch.Tensor:
        """Exact softmax loss over vocabulary."""
        ls = label_smoothing if label_smoothing is not None else 0.0
        h = self.body(idx, mask, use_checkpointing=use_checkpointing)
        t = tgt[:, -1].reshape(-1)
        logits = self.tied_logits(h)
        if ls > 0.0:
            num_classes = logits.size(-1)
            smooth_target = torch.full_like(logits, ls / num_classes)
            smooth_target.scatter_(1, t.unsqueeze(1), 1.0 - ls)
            loss = -F.log_softmax(logits, dim=-1).mul(smooth_target).sum(dim=-1)
            if loss_mask is None:
                return loss.mean()
            w = loss_mask[:, -1].to(h.dtype)
            return (loss * w).sum() / w.sum().clamp(min=1.0)
        if loss_mask is None:
            return F.cross_entropy(logits, t)
        w = loss_mask[:, -1].to(h.dtype)  # [B]
        nll = F.cross_entropy(logits, t, reduction="none")  # [B]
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
        h = self.body(idx, mask, use_checkpointing=use_checkpointing)
        t = tgt[:, -1].reshape(-1)
        logits = self.tied_logits(h)
        return F.cross_entropy(logits, t)

    def stored_params(self) -> int:
        """Parameter count: embedding + blocks + GRU + attn + readout + norm."""
        d = self.c.d_model
        vocab = self.c.vocab_size
        n = self.blocks.__len__()
        dm = self.d_mem
        h = self.c.q_heads
        hd = self.c.d_head

        # Embedding
        emb = vocab * d

        # Norms: final_norm only
        norms = d

        # MLP per block: W1, W2, W3 each [d, d_ff]
        mlp = 3 * d * self.c.d_ff

        # SWA body per block (mixer only, no norms)
        swa_cost = (
            d * h * hd  # wq
            + 2 * d * self.c.kv_heads * hd  # wk, wv
            + h * hd * d  # wo
        )
        # body includes block norms (2*d) + mixer + mlp for each block
        body = n * (2 * d + swa_cost + mlp)

        # GRU: wz, wr, wn each [d+dm, dm]
        gru = 3 * (d + dm) * dm

        # Attention projection + norm
        attn = d * h * hd + h * hd

        # Readout: [d + dm + h*hd, d]
        readout = (d + dm + h * hd) * d

        return emb + norms + body + gru + attn + readout
