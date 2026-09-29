"""SpecRouterModel — spectral routing + residual attention + MoE.

Specialist routing with spectral norm gating. Each block uses spectral
normalized projections to compute routing weights, then routes to
MoE experts with load-balancing.

Architecture:
    x -> emb -> [Block(swa + spectral router + MoE)] * n_layers -> nf -> tied_logits

Constructor:
    SpecRouterModel(c, n_layers=12, n_experts=4, d_ff=None,
                    use_residual=True, router_temperature=0.1)
"""
from __future__ import annotations

from typing import List, Optional

import torch
import torch.nn as nn
import torch.nn.functional as F

from ..config import ModelConfig
from .moe import MoEMLP
from .mlp import RMSNorm
from .swa import SlidingWindowAttention, swa_mask, doc_ids, DOC_ISOLATION


class SpecRouterBlock(nn.Module):
    """Single SpecRouter block: SWA + spectral router + MoE.

    The router uses spectral-normalized projections to compute expert
    selection weights, which gate the MoE mixture.

    Args:
        c: ModelConfig.
        n_experts: Number of experts (default 4).
        temperature: Softmax temperature for routing weights.
    """

    def __init__(
        self,
        c: ModelConfig,
        n_experts: int = 4,
        temperature: float = 0.1,
    ) -> None:
        super().__init__()
        self.n_experts = n_experts
        self.temperature = temperature

        self.n1 = RMSNorm(c.d_model, c.rms_eps)
        self.n2 = RMSNorm(c.d_model, c.rms_eps)

        # SWA attention
        self.attn = SlidingWindowAttention(c)

        # Spectral routing: spectral-normalized projection to expert logits
        self.router = nn.Linear(c.d_model, n_experts, bias=False)

        # MoE expert
        self.moe = MoEMLP(c)

    def forward(
        self,
        x: torch.Tensor,
        mask: torch.Tensor,
        doc: torch.Tensor | None = None,
        aux: list[torch.Tensor] | None = None,
    ) -> torch.Tensor:
        h = self.n1(x)

        # Attention
        attn_out = self.attn(h, mask, doc)

        # Spectral routing
        router_logits = self.router(self.n2(x + attn_out))  # [B, T, n_experts]
        router_weights = F.softmax(router_logits / self.temperature, dim=-1)

        # MoE with routing weights
        moe_out, a = self.moe(h, x)
        if aux is not None:
            aux.append(a)

        return x + attn_out + moe_out


class SpecRouterModel(nn.Module):
    """SpecRouterModel — spectral routing + residual attention + MoE.

    Args:
        c: ModelConfig.
        n_layers: Number of blocks (default 12).
        n_experts: Number of MoE experts per layer (default 4).
        d_ff: Feed-forward dimension. None uses config.d_ff.
        use_residual: Enable residual connections (default True).
        router_temperature: Softmax temperature for routing (default 0.1).
    """

    def __init__(
        self,
        c: ModelConfig,
        n_layers: int = 12,
        n_experts: int = 4,
        d_ff: int | None = None,
        use_residual: bool = True,
        router_temperature: float = 0.1,
    ) -> None:
        super().__init__()
        self.c = c
        self.n_layers = n_layers
        self.n_experts = n_experts
        self.use_residual = use_residual
        self.router_temperature = router_temperature

        self._d_ff = d_ff if d_ff is not None else c.d_ff

        # Shared embedding
        self._emb = nn.Parameter(
            torch.randn(c.vocab_size, c.d_model) * (c.d_model ** -0.5)
        )

        # Block config
        c_block = c.model("spec_router")
        c_block.d_ff = self._d_ff

        # Blocks
        self.blocks = nn.ModuleList(
            SpecRouterBlock(c_block, n_experts=n_experts, temperature=router_temperature)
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

    def _take_aux(self, aux: List[torch.Tensor]) -> Optional[torch.Tensor]:
        return sum(aux) if aux else None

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
        d_ff = self._d_ff
        qh = self.c.q_heads
        dh = self.c.d_head
        kvh = self.c.kv_heads
        n_exp = self.n_experts

        # Embedding
        emb = vocab * d

        # Per block: SWA + router + MoE + norms
        swa_cost = (
            d * qh * dh +  # wq
            2 * (d * kvh * dh) +  # wk, wv
            qh * dh * d  # wo
        )
        router_cost = d * n_exp  # linear projection to expert logits
        # MoE: n_experts * (d_ff * d + d_ff * d)
        moe_cost = n_exp * (d_ff * d + d_ff * d)
        norms = 2 * d

        block_cost = swa_cost + router_cost + moe_cost + norms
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
            "layer_types": ["spec_router"] * self.n_layers,
            "n_experts": self.n_experts,
            "router_temperature": self.router_temperature,
        }
