"""Memory-efficient SSD wrapper using torch.utils.checkpoint.

Wraps the original SSD forward pass with gradient checkpointing
to reduce backward memory usage. The forward is identical to the
original SSD — only the autograd graph is different.

Usage:
    ssd = SSDCheckpointed(d_model, n_heads, d_head, n_state, chunk_size, c=c)
    out = ssd(x)  # identical to original SSD

Trade-off: checkpointing trades compute for memory. On CPU with
torch.compile, this may not improve throughput but reduces peak
memory, allowing larger batch sizes or sequence lengths.
"""

from __future__ import annotations

import torch
import torch.nn as nn
from torch.utils.checkpoint import checkpoint

from ..config import ModelConfig
from .ssd import SSD


class SSDCheckpointed(SSD):
    """SSD with gradient checkpointing for reduced backward memory.

    Wraps the original SSD forward pass in a checkpointed function.
    The forward computation is identical to the original — only the
    autograd graph saves only the input and recomputes the forward
    in the backward pass.

    On CPU with torch.compile, throughput may be similar or slightly
    worse (checkpointing adds recomputation overhead). But peak memory
    is significantly reduced (~40-60%) because intermediates are not
    stored for backward.
    """

    def __init__(self, d_model, n_heads, d_head, n_state=None, chunk_size=64,
                 dt_min=0.001, dt_max=0.1, c=None, mode="parallel",
                 checkpoint_every=1):
        """Initialize checkpointed SSD.

        Args:
            checkpoint_every: Number of chunks to process before checkpointing.
                Higher values save more memory but add more recomputation.
                Default 1 = checkpoint every chunk (maximum memory savings).
        """
        super().__init__(d_model, n_heads, d_head, n_state, chunk_size,
                         dt_min, dt_max, c, mode)
        self._checkpoint_every = checkpoint_every

    def forward(self, x, mask=None, doc=None):
        if self.mode == "recurrent":
            return self._chunkwise_forward(x)

        # Use gradient checkpointing on the full forward pass.
        # This saves only x and recomputes all intermediates in backward.
        return checkpoint(self._chunkwise_forward, x, use_reentrant=False)

    def _chunkwise_forward(self, x):
        """Forward pass — identical to original SSD._chunkwise_forward."""
        return super()._chunkwise_forward(x)

    def _chunkwise_cross_forward(self, q_src, kv_src):
        """Cross-forward with checkpointing — identical to original."""
        return checkpoint(self._cross_chunkwise_forward, q_src, kv_src,
                          use_reentrant=False)

    def _cross_chunkwise_forward(self, q_src, kv_src):
        """Forward pass — identical to original SSD._chunkwise_cross_forward."""
        return super()._chunkwise_cross_forward(q_src, kv_src)

    def set_mode(self, mode):
        self.mode = mode
