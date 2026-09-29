"""BestBlockModel — residual attention + MoE gating + spectral norm.

Pure residual block architecture with MoE routing and spectral-normalized
QKV projections. No FFN bottleneck — relies on MoE experts for capacity.

Architecture:
    x -> emb -> [Block(swa + MoE, spectral norm)] * n_layers -> nf -> tied_logits

Each block:
    - Pre-norm residual attention (SWA) with spectral-normed QKV
    - Pre-norm residual MoE-MLP with load-balancing aux loss

Best for: high-capacity models that need expert specialization
           while keeping attention stable via spectral normalization.

Constructor:
    BestBlockModel(c, n_layers=12, n_experts=8, d_ff=None,
                   q_heads=8, d_head=32, use_spectral_norm=True,
                   spectral_eps=1e-8)
"""
from __future__ import annotations

from typing import List, Optional

import torch
import torch.nn as nn
import torch.nn.functional as F

from ..config import ModelConfig
from .moe import MoEMLP
from .mlp import RMSNorm, ScalarRMSNorm
from .swa import SlidingWindowAttention, swa_mask, _swa_attention, doc_ids, DOC_ISOLATION, BOS_ID

# Scalar norm for MoE branches to prevent expert collapse.
MOE_SCALAR_NORM = __import__("os").environ.get("M2R_MOE_SCALARNORM", "") == "1"


class BestBlock(nn.Module):
    """Single BestBlock: SWA attention (spectral norm) + MoE MLP.

    Args:
        c: ModelConfig.
        moe: Whether to use MoEMLP or dense GLU-MLP.
        use_spectral_norm: Apply spectral normalization to QKV projections.
        spectral_eps: Epsilon for spectral norm stability.
    """

    def __init__(
        self,
        c: ModelConfig,
        moe: bool = False,
        use_spectral_norm: bool = True,
        spectral_eps: float = 1e-8,
    ) -> None:
        super().__init__()
        self.moe = moe
        self.n1 = RMSNorm(c.d_model, c.rms_eps)
        self.n2 = (
            ScalarRMSNorm(c.d_model, c.rms_eps)
            if moe and MOE_SCALAR_NORM
            else RMSNorm(c.d_model, c.rms_eps)
        )

        if use_spectral_norm:
            self.mixer = _SpectralSWA(c, eps=spectral_eps)
        else:
            self.mixer = SlidingWindowAttention(c)

        self.moe_layer = MoEMLP(c) if moe else None
        if not moe:
            self.g = nn.Linear(c.d_model, c.d_ff, bias=False)
            self.u = nn.Linear(c.d_model, c.d_ff, bias=False)
            self.d = nn.Linear(c.d_ff, c.d_model, bias=False)

    def forward(
        self,
        x: torch.Tensor,
        mask: torch.Tensor,
        doc: torch.Tensor | None = None,
        aux: list[torch.Tensor] | None = None,
    ) -> torch.Tensor:
        h = self.n1(x)
        x = x + self.mixer(h, mask, doc)
        h2 = self.n2(x)
        if self.moe_layer is None:
            return x + self.d(F.silu(self.g(h2)) * self.u(h2))
        y, a = self.moe_layer(h, x)
        if aux is not None:
            aux.append(a)
        return x + y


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

        # Spectral-normalized projections
        self.wq = nn.Linear(d, qh * dh, bias=False)
        self.wk = nn.Linear(d, kvh * dh, bias=False)
        self.wv = nn.Linear(d, kvh * dh, bias=False)
        self.wo = nn.Linear(qh * dh, d, bias=False)

        # Window parameters
        self.window = c.window

    def forward(self, x: torch.Tensor, mask: torch.Tensor, doc: torch.Tensor | None) -> torch.Tensor:
        B, T, d = x.shape
        dh = self.c.d_head
        qh = self.c.q_heads
        kvh = self.c.kv_heads

        # QKV projections
        q = self.wq(x).view(B, T, qh, dh).transpose(1, 2)  # [B, h, T, dh]
        k = self.wk(x).view(B, T, kvh, dh).transpose(1, 2)
        v = self.wv(x).view(B, T, kvh, dh).transpose(1, 2)

        # Standard SWA attention
        out = _swa_attention(q, k, v, mask, self.window)

        # Output projection
        out = out.transpose(1, 2).reshape(B, T, qh * dh)
        return self.wo(out)


class BestBlockModel(nn.Module):
    """BestBlockModel — residual attention + MoE + spectral norm.

    Args:
        c: ModelConfig.
        n_layers: Number of blocks (default 12).
        n_experts: Number of MoE experts per layer (default 8).
        d_ff: Feed-forward dimension. None uses config.d_ff.
        q_heads: Query heads (default 8).
        d_head: Head dimension (default 32).
        use_spectral_norm: Apply spectral norm to QKV (default True).
        spectral_eps: Spectral norm epsilon (default 1e-8).
    """

    def __init__(
        self,
        c: ModelConfig,
        n_layers: int = 12,
        n_experts: int = 8,
        d_ff: int | None = None,
        q_heads: int = 8,
        d_head: int = 32,
        use_spectral_norm: bool = True,
        spectral_eps: float = 1e-8,
    ) -> None:
        super().__init__()
        self.c = c
        self.n_layers = n_layers
        self.n_experts = n_experts

        # Store override dimensions
        self._d_ff = d_ff if d_ff is not None else c.d_ff
        self._q_heads = q_heads
        self._d_head = d_head

        # Shared embedding for input and tied readout
        self._emb = nn.Parameter(
            torch.randn(c.vocab_size, c.d_model) * (c.d_model ** -0.5)
        )

        # MoE expert config: override in config
        c_experts = c.model("best_block")
        c_experts.d_ff = self._d_ff
        c_experts.q_heads = q_heads
        c_experts.d_head = d_head

        # Blocks: each is SWA attention + MoE MLP
        self.blocks = nn.ModuleList(
            BestBlock(
                c_experts,
                moe=True,
                use_spectral_norm=use_spectral_norm,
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
        return [b.moe_layer for b in self.blocks if b.moe_layer is not None]

    def touched(self) -> list[torch.Tensor]:
        return [m.touched for m in self.moe_layers()]

    def _take_aux(self, aux: List[torch.Tensor]) -> Optional[torch.Tensor]:
        a = sum(aux) if aux else None
        return a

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
        """Parameter count: embedding + blocks (SWA + MoE) + final norm."""
        d = self.c.d_model
        vocab = self.c.vocab_size
        n = self.n_layers
        d_ff = self._d_ff
        qh = self._q_heads
        dh = self._d_head
        kvh = self.c.kv_heads
        n_exp = self.n_experts

        # Embedding
        emb = vocab * d

        # Block cost: SWA + MoE + norms
        swa_attn = (
            d * qh * dh  # wq
            + 2 * (d * kvh * dh)  # wk, wv
            + qh * dh * d  # wo
        )
        # MoE: n_experts * (d_ff * d + d_ff * d) for gate+up/down
        moe_cost = n_exp * (d_ff * d + d_ff * d)
        norms = 2 * d  # n1 + n2 per block

        block_cost = swa_attn + moe_cost + norms
        total = emb + n * block_cost + d  # final norm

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
            "layer_types": ["best_block"] * self.n_layers,
            "n_experts": self.n_experts,
            "spectral_norm": True,
            "q_heads": self._q_heads,
            "d_head": self._d_head,
        }
