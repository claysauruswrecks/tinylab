"""V1 model — mirrors v0 Model but uses v1 components.

Architecture: d_model=256, 6 layers, layer_types=[banded_swa, vectorized_lin,
banded_swa, vectorized_lin, banded_swa, vectorized_lin].
Built for single-core AMX training via PyTorch + oneDNN.

V1 uses:
- BandedSlidingWindowAttention (with optional QKNorm) instead of Swa.
- VectorizedLinearAttention (linear, no dot product) instead of Lin.
- BottleneckFFN instead of dense GLU-MLP.
- Same tied embedding readout, same sampled/full loss.

Inherits loss functions from v0 Model, overrides __init__ and body to use
V1Block internally.
"""

from __future__ import annotations

import math
from typing import List, Optional

import torch
import torch.nn as nn
import torch.nn.functional as F

from ..core import Model, _label_smooth_ce, doc_ids, DOC_ISOLATION
from ..mlp import RMSNorm
from .block import V1Block
from .config import V1Config


class V1Model(Model):
    """V1 model — same interface as v0 Model but with v1 components.

    Inherits body-agnostic methods (tied_logits, sampled_loss)
    from v0 Model, overrides __init__, body, and full_loss to use V1Block.

    Supports last-position-only loss for autoregressive generation.
    """

    def __init__(self, c: V1Config) -> None:
        # Skip Model.__init__ (it creates v0 Blocks); set up manually
        # with V1Blocks instead.
        nn.Module.__init__(self)
        if c.readout != "tied":
            raise ValueError(
                f"v1 supports readout: tied, not {c.readout!r}. The "
                "sampled loss with the log q correction is defined on the flat "
                "softmax over the embedding; there is no factorized equivalent."
            )
        self.c = c
        # Xavier-ish init: std = d_model^{-0.5}
        self.emb = nn.Parameter(torch.randn(c.vocab_size, c.d_model) * (c.d_model**-0.5))
        self.blocks = nn.ModuleList(V1Block(c, k) for k in c.layer_types)
        self._aux: List[torch.Tensor] = []
        self.nf = RMSNorm(c.d_model, c.rms_eps)
        if c.logit_bias != "none":
            self.register_buffer("logit_bias", torch.zeros(c.vocab_size))
        else:
            self.logit_bias = None

    def moe_layers(self) -> List[nn.Module]:
        """V1 has no MoE layers — always returns empty list."""
        return []

    def touched(self) -> list[torch.Tensor]:
        """No MoE in v1 — always returns empty list."""
        return []

    def full_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        loss_mask: Optional[torch.Tensor] = None,
        use_checkpointing: bool = False,
        label_smoothing: float | None = None,
    ) -> torch.Tensor:
        """Next-token cross-entropy loss over all positions.

        Body returns [B, T, d_model] (3D), matching next-token training.
        """
        h = self.body(idx, mask, use_checkpointing=use_checkpointing)
        lp = []
        for i in range(0, h.shape[0], 512):
            z = self.tied_logits(h[i : i + 512]).float()
            lp.append(F.log_softmax(z, -1))
        lp = torch.cat(lp)  # [B, T, vocab]
        # tgt is already shifted: tgt[:, i] = labels[:, i+1] (next-token mode)
        # lp[:, :-1] has shape [B, T-1, vocab], tgt[:, :-1] has shape [B, T-1]
        t = tgt[:, :-1].reshape(-1)
        if loss_mask is None:
            if label_smoothing is not None and label_smoothing > 0:
                ce = F.cross_entropy(lp[:, :-1].reshape(-1, self.c.vocab_size), t)
                uniform = math.log(1.0 / self.c.vocab_size)
                return (1.0 - label_smoothing) * ce + label_smoothing * uniform
            return F.cross_entropy(lp[:, :-1].reshape(-1, self.c.vocab_size), t)
        w = loss_mask[:, :-1].to(lp.dtype)  # [B, T-1]
        nll = F.cross_entropy(lp[:, :-1].reshape(-1, self.c.vocab_size), t, reduction="none").reshape(w.shape)
        return (nll * w).sum() / w.sum().clamp(min=1.0)

    # ------------------------------------------------------------------
    # Override: v0 body uses Block; v1 uses V1Block
    # ------------------------------------------------------------------

    def forward(
        self,
        idx: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Thin wrapper over body -> tied_logits -> logits.

        Args:
            idx: Token indices [B, T].
            mask: Attention mask.
            use_checkpointing: If True, wraps each V1Block in checkpoint.

        Returns:
            Logits [B, vocab].
        """
        h = self.body(idx, mask, use_checkpointing)
        return self.tied_logits(h[:, -1, :])

    def body(
        self,
        idx: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Forward pass through embedding + V1 blocks + final norm.

        Returns full sequence hidden state [B, T, d_model] for 3D-body inference.
        This matches the next-token training procedure.

        V1Block.forward signature: (x, mask=None, doc=None, aux=None)
        V1Block returns tensor directly (no tuple).

        Args:
            idx: Token indices [B, T].
            mask: Attention mask (passed for interface compat;
                  banded_swa computes it internally).
            use_checkpointing: If True, wraps each V1Block in
                ``torch.utils.checkpoint.checkpoint`` to save activation memory
                at the cost of ~2x forward compute (recompute during backward).
                Defaults to False for safety.

        Returns:
            Normalized hidden state at all positions [B, T, d_model].
        """
        self._aux = []
        doc = doc_ids(idx) if DOC_ISOLATION else None
        x = self.emb[idx]
        for b in self.blocks:
            if use_checkpointing:
                x = torch.utils.checkpoint.checkpoint(
                    b,
                    x,
                    mask,
                    doc,
                    self._aux,
                    use_reentrant=False,
                )
            else:
                x = b(x, mask, doc, self._aux)
        return self.nf(x)
