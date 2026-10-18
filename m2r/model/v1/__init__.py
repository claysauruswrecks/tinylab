"""M2R v1 improvements — banded SWA, vectorized LIN, bottleneck FFN, QK norm."""

from .banded_swa import BandedSlidingWindowAttention
from .vectorized_lin import VectorizedLinearAttention
from .bottleneck_ffn import BottleneckFFN, CastedLinear
from .qk_norm import QKNorm
from .spectral_norm import spectral_normed_linear

__all__ = [
    "BandedSlidingWindowAttention",
    "VectorizedLinearAttention",
    "BottleneckFFN",
    "CastedLinear",
    "QKNorm",
    "spectral_normed_linear",
]
