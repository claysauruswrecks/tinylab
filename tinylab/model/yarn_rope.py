"""YaRN RoPE: Simplified NTK frequency rescaling for RoPE.

Wraps the ``rope_with_ntk`` function from ``model.rope`` as a module
that can be applied to Q/K tensors before attention computation.

Usage in attention:
    from model.yarn_rope import YaRNRoPE
    rope = YaRNRoPE(d_head=64, ntk_factor=8.0)
    q_emb, k_emb = rope(q, k, seq_len)

Reference: Su et al., "RoPE: Rotary Position Embedding" (2021)
           Liu et al., "YaRN: Your Attention Scrolls Through the Years" (2024)
"""

from __future__ import annotations

import torch

from .rope import rope_with_ntk


class YaRNRoPE:
    """YaRN RoPE wrapper: applies NTK frequency rescaling to Q/K.

    Args:
        d_head: Head dimension (must be even).
        base: Base frequency for RoPE. Default 10000.0.
        ntk_factor: NTK scaling factor. 1.0 = no scaling, >1.0 = extended.
    """

    def __init__(self, d_head: int, base: float = 10000.0, ntk_factor: float = 1.0) -> None:
        self.d_head = d_head
        self.base = base
        self.ntk_factor = ntk_factor
        assert d_head % 2 == 0, "d_head must be even for RoPE"

    def __call__(
        self,
        q: torch.Tensor,
        k: torch.Tensor,
        seq_len: int | None = None,
    ) -> tuple[torch.Tensor, torch.Tensor]:
        """Apply YaRN RoPE to Q and K.

        Args:
            q: Query tensor of shape [batch, n_heads, seq_len, d_head].
            k: Key tensor of shape [batch, n_kv_heads, seq_len, d_head].
            seq_len: Sequence length (defaults to q.shape[-2]).

        Returns:
            (q_rotated, k_rotated) with same shapes as inputs.
        """
        if seq_len is None:
            seq_len = q.shape[-2]

        # Build position tensor
        pos = torch.arange(seq_len, device=q.device).unsqueeze(0).expand(q.shape[0], seq_len)

        # Reshape to [..., d_head] for rope_with_ntk
        q_flat = q.reshape(*q.shape[:-1], -1)
        k_flat = k.reshape(*k.shape[:-1], -1)

        q_rot = rope_with_ntk(
            q_flat, pos, base=self.base, rope_window=None, ntk_factor=self.ntk_factor
        )
        k_rot = rope_with_ntk(
            k_flat, pos, base=self.base, rope_window=None, ntk_factor=self.ntk_factor
        )

        return q_rot.reshape_as(q), k_rot.reshape_as(k)
