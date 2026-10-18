"""Shared mixin for models with tied embedding readout."""

from __future__ import annotations

from typing import Optional

import torch


class TiedReadoutMixin:
    """Provides emb, flat_bias, and tied_logits for tied-embedding models.

    Models that use a shared embedding matrix for both input encoding
    and output readout inherit this mixin.
    """

    @property
    def emb(self) -> torch.nn.Parameter:
        """Shared embedding for encoding input and tied readout."""
        return self._emb

    def flat_bias(self) -> Optional[torch.Tensor]:
        """Logit bias buffer or None."""
        if self.c.logit_bias == "none":
            return None
        return self.logit_bias.detach()

    def tied_logits(self, hidden: torch.Tensor) -> torch.Tensor:
        """[N, d] -> [N, vocab] via tied embedding matrix."""
        b = self.flat_bias()
        out = hidden @ self._emb.t()
        if b is not None:
            out = out + b
        return out
