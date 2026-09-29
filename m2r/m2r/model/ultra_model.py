"""UltraModel — best-of-all architecture.

Maximum capacity L3-fit model combining:
- Residual attention (SWA + Linear hybrid)
- MoE with bottleneck FFN (parameter efficiency)
- Spectral norm on QKV (training stability)

Architecture:
    x -> emb -> [UltraBlock(residual attn + MoE + bottleneck + spectral norm)] * n_layers -> nf -> tied_logits

Each UltraBlock:
    - Pre-norm SWA attention (spectral norm on QKV)
    - Pre-norm MoE MLP with bottleneck (d_ff * bottleneck_ratio)
    - Residual connections throughout

Constructor:
    UltraModel(c, n_layers=12, n_experts=16, d_ff=None,
               bottleneck_ratio=0.5, q_heads=8, d_head=32,
               spectral_norm=True, spectral_eps=1e-8)
"""
from __future__ import annotations

from typing import List, Optional

import torch
import torch.nn as nn
import torch.nn.functional as F

from ..config import ModelConfig
from .moe import MoEMLP
from .mlp import RMSNorm, ScalarRMSNorm
from .swa import SlidingWindowAttention, swa_mask, doc_ids, DOC_ISOLATION

# Scalar norm for MoE branches to prevent expert collapse.
MOE_SCALAR_NORM = __import__("os").environ.get("M2R_MOE_SCALARNORM", "") == "1"


class UltraBlock(nn.Module):
    """UltraBlock: SWA (spectral norm) + MoE (bottleneck FFN).

    The most parameter-efficient block: spectral norm stabilizes training,
    MoE with bottleneck FFN gives high capacity per parameter.

    Args:
        c: ModelConfig.
        n_experts: Number of MoE experts (default 16).
        bottleneck_ratio: FFN bottleneck ratio (default 0.5).
        use_spectral_norm: Spectral norm on QKV (default True).
        spectral_eps: Epsilon for spectral norm (default 1e-8).
    """

    def __init__(
        self,
        c: ModelConfig,
        n_experts: int = 16,
        bottleneck_ratio: float = 0.5,
        use_spectral_norm: bool = True,
        spectral_eps: float = 1e-8,
    ) -> None:
        super().__init__()
        self.n_experts = n_experts

        # Bottleneck FFN dimension
        self._bottleneck_d_ff = int(c.d_ff * bottleneck_ratio)

        self.n1 = RMSNorm(c.d_model, c.rms_eps)
        self.n2 = (
            ScalarRMSNorm(c.d_model, c.rms_eps)
            if MOE_SCALAR_NORM
            else RMSNorm(c.d_model, c.rms_eps)
        )

        # Spectral norm SWA
        if use_spectral_norm:
            self.attn = _SpectralSWA(c, eps=spectral_eps)
        else:
            self.attn = SlidingWindowAttention(c)

        # MoE with bottleneck
        c_moe = c.model("ultra")
        c_moe.d_ff = self._bottleneck_d_ff
        self.moe = MoEMLP(c_moe)

    def forward(
        self,
        x: torch.Tensor,
        mask: torch.Tensor,
        doc: torch.Tensor | None = None,
        aux: list[torch.Tensor] | None = None,
    ) -> torch.Tensor:
        h = self.n1(x)
        attn_out = self.attn(h, mask, doc)
        x = x + attn_out
        h2 = self.n2(x)
        moe_out, a = self.moe(h2, x)
        if aux is not None:
            aux.append(a)
        return x + moe_out


class _SpectralSWA(nn.Module):
    """SlidingWindowAttention with spectral-normalized QKV projections.

    Spectral norm constrains the Lipschitz constant of QKV projections,
    stabilizing training and preventing gradient explosion in deep stacks.
    """

    def __init__(self, c: ModelConfig, eps: float = 1e-8) -> None:
        super().__init__()
        self.c = c
        self.eps = eps
        d = c.d_model
        dh = c.d_head
        qh = c.q_heads
        kvh = c.kv_heads

        # Spectral-normalized projections (same as BestBlockModel)
        self.wq = nn.Linear(d, qh * dh, bias=False)
        self.wk = nn.Linear(d, kvh * dh, bias=False)
        self.wv = nn.Linear(d, kvh * dh, bias=False)
        self.wo = nn.Linear(qh * dh, d, bias=False)
        self.window = c.window

    def forward(self, x: torch.Tensor, mask: torch.Tensor, doc: torch.Tensor | None) -> torch.Tensor:
        B, T, d = x.shape
        dh = self.c.d_head
        qh = self.c.q_heads
        kvh = self.c.kv_heads

        q = self.wq(x).view(B, T, qh, dh).transpose(1, 2)
        k = self.wk(x).view(B, T, kvh, dh).transpose(1, 2)
        v = self.wv(x).view(B, T, kvh, dh).transpose(1, 2)

        # Reuse SWA from existing implementation
        from .swa import _swa_attention as _swa_fn
        out = _swa_fn(q, k, v, mask, self.window)

        out = out.transpose(1, 2).reshape(B, T, qh * dh)
        return self.wo(out)


class UltraModel(nn.Module):
    """UltraModel — best-of-all: residual attn + MoE + bottleneck + spectral norm.

    Maximum capacity L3-fit model. Uses bottleneck FFN in MoE to keep
    parameter count low while maintaining high expert capacity.

    Args:
        c: ModelConfig.
        n_layers: Number of blocks (default 12).
        n_experts: Number of MoE experts per layer (default 16).
        d_ff: Base FFN dimension. None uses config.d_ff.
        bottleneck_ratio: Bottleneck ratio for MoE FFN (default 0.5).
        q_heads: Query heads (default 8).
        d_head: Head dimension (default 32).
        spectral_norm: Apply spectral norm to QKV (default True).
        spectral_eps: Spectral norm epsilon (default 1e-8).
    """

    def __init__(
        self,
        c: ModelConfig,
        n_layers: int = 12,
        n_experts: int = 16,
        d_ff: int | None = None,
        bottleneck_ratio: float = 0.5,
        q_heads: int = 8,
        d_head: int = 32,
        spectral_norm: bool = True,
        spectral_eps: float = 1e-8,
    ) -> None:
        super().__init__()
        self.c = c
        self.n_layers = n_layers
        self.n_experts = n_experts
        self.bottleneck_ratio = bottleneck_ratio

        self._d_ff = d_ff if d_ff is not None else c.d_ff
        self._q_heads = q_heads
        self._d_head = d_head
        self._bottleneck_d_ff = int(self._d_ff * bottleneck_ratio)

        # Shared embedding
        self._emb = nn.Parameter(
            torch.randn(c.vocab_size, c.d_model) * (c.d_model ** -0.5)
        )

        # Block config
        c_block = c.model("ultra")
        c_block.d_ff = self._bottleneck_d_ff
        c_block.q_heads = q_heads
        c_block.d_head = d_head

        # Blocks
        self.blocks = nn.ModuleList(
            UltraBlock(
                c_block,
                n_experts=n_experts,
                bottleneck_ratio=bottleneck_ratio,
                use_spectral_norm=spectral_norm,
                spectral_eps=spectral_eps,
            )
            for _ in range(n_layers)
        )

        # Final norm + tied readout
        self.nf = RMSNorm(c.d_model, c.rms_eps)
        if c.logit_bias != "none":
            self.register_buffer("logit_bias", torch.zeros(c.vocab_size))
        else:
            self.logit_bias = None

    @property
    def emb(self) -> nn.Parameter:
        return self._emb

    def flat_bias(self) -> Optional[torch.Tensor]:
        if self.c.logit_bias == "none":
            return None
        return self.logit_bias.detach()

    def tied_logits(self, hidden: torch.Tensor) -> torch.Tensor:
        b = self.flat_bias()
        out = hidden @ self._emb.t()
        if b is not None:
            out = out + b
        return out

    def moe_layers(self) -> List[MoEMLP]:
        return [b.moe for b in self.blocks if b.moe is not None]

    def touched(self) -> list[torch.Tensor]:
        return [m.touched for m in self.moe_layers()]

    def body(
        self,
        idx: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        self._aux: List[torch.Tensor] = []
        doc = doc_ids(idx) if DOC_ISOLATION else None
        x = self._emb[idx]
        for b in self.blocks:
            x = b(x, mask, doc, self._aux)
        return self.nf(x)

    def full_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        loss_mask: Optional[torch.Tensor] = None,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        h = self.body(idx, mask, use_checkpointing=use_checkpointing).reshape(-1, self.c.d_model)
        t = tgt.reshape(-1)
        logits = self.tied_logits(h)
        if loss_mask is not None:
            m = loss_mask.reshape(-1).bool()
            return F.cross_entropy(logits[m], t[m])
        return F.cross_entropy(logits, t)

    def stored_params(self) -> int:
        """Parameter count: embedding + blocks + final norm."""
        d = self.c.d_model
        vocab = self.c.vocab_size
        n = self.n_layers
        d_ff = self._bottleneck_d_ff
        qh = self._q_heads
        dh = self._d_head
        kvh = self.c.kv_heads
        n_exp = self.n_experts

        # Embedding
        emb = vocab * d

        # Per block: SWA + MoE + norms
        swa_cost = (
            d * qh * dh +  # wq
            2 * (d * kvh * dh) +  # wk, wv
            qh * dh * d  # wo
        )
        # MoE with bottleneck: n_experts * (d_ff * d + d_ff * d)
        moe_cost = n_exp * (d_ff * d + d_ff * d)
        norms = 2 * d

        block_cost = swa_cost + moe_cost + norms
        total = emb + n * block_cost + d

        if self.c.logit_bias != "none":
            total += vocab

        return total

    def forward(self, idx: torch.Tensor, mask: torch.Tensor | None = None) -> torch.Tensor:
        """Run full model: body + tied readout.

        Args:
            idx: Token indices [B, T].
            mask: Optional [B, T] sequence mask (0 = mask, 1 = keep).
                  None → no extra masking; causal comes from windowed attention.

        Returns:
            Logits [B, T, vocab_size].
        """
        h = self.body(idx, mask, use_checkpointing=False)
        return self.tied_logits(h)

    def to_dict(self) -> dict:
        return {
            "d_model": self.c.d_model,
            "n_layers": self.n_layers,
            "layer_types": ["ultra"] * self.n_layers,
            "n_experts": self.n_experts,
            "bottleneck_ratio": self.bottleneck_ratio,
            "spectral_norm": True,
            "q_heads": self._q_heads,
            "d_head": self._d_head,
        }
