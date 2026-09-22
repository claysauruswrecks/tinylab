"""Normalization layers used in M2R blocks.

RMSNorm and ScalarRMSNorm are used as pre-activation normalizations in the
Block. RMSNorm applies per-channel gains while ScalarRMSNorm uses a single
scalar gain for all channels — this is used in MoE layers to prevent expert
collapse to rank one.
"""
from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F


class RMSNorm(nn.Module):
    """Root mean square normalization.

    Normalizes the last dimension of the input using per-channel gains.
    This is the standard RMSNorm used before attention and MLP projections.

    Args:
        d: Hidden dimension.
        eps: Epsilon for numerical stability.
    """

    def __init__(self, d: int, eps: float) -> None:
        super().__init__()
        self.weight = nn.Parameter(torch.ones(d))
        self.eps = eps

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return F.rms_norm(
            x, (x.shape[-1],), self.weight.to(x.dtype), self.eps
        )


class ScalarRMSNorm(nn.Module):
    """RMSNorm with ONE gain for all d_model channels.

    Deletes the degree of freedom that expert collapse to 1 travels down.
    Measured on the trained MoE runs, the per-channel gain in front of every
    MoE branch goes rank one -- participation ratio 1.0 of 384, one channel at
    99.9% -- so the branch is projected to a line and all n_experts experts
    see the same input and learn the same function.

    Note the collapse is NOT about magnitude: the participation ratio is
    scale-invariant, so constraining the gain's norm would not have prevented
    it. The network has to lose the per-channel freedom itself. It keeps the
    legitimate half of the job -- "how much does this branch matter" is still
    one learnable number -- and loses "which 1 of 384 channels does it see".
    """

    def __init__(self, d: int, eps: float) -> None:
        super().__init__()
        self.weight = nn.Parameter(torch.ones(1))
        self.eps = eps

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return F.rms_norm(x, (x.shape[-1],), None, self.eps) * self.weight.to(
            x.dtype
        )
