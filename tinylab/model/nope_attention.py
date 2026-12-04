"""NoPE attention — full attention without positional encoding.

SWAN (EMNLP 2025) interleaves NoPE layers with SWA-RoPE layers. NoPE layers
provide unrestricted global attention across the entire context without any
positional encoding. They develop implicit positional awareness through the
causal mask alone.

Logarithmic scaling: during inference at extended lengths, apply a log scaling
function log_a(a + n) to the attention logits where a ≈ 362. This is
superior to YaRN scaling for NoPE layers.
"""

from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F

from ..config import ModelConfig
from .swa import _attn_mask_value


class NoPEAttention(nn.Module):
    """Full attention without RoPE or window constraints.

    Unlike SlidingWindowAttention (which caps attention to `window` size and
    applies RoPE), NoPEAttention attends to all previous positions with no
    positional encoding. This gives the layer unrestricted global context
    access — the key property that makes NoPE effective for length
    extrapolation in SWAN.

    Args:
        c: ModelConfig with q_heads, d_head, kv_heads, d_model parameters.
        rope_base: RoPE base frequency (unused here — kept for API compat).
        log_a: Log scaling factor for NoPE inference.
    """

    def __init__(self, c: ModelConfig, log_a: float = 362.0) -> None:
        super().__init__()
        self.c = c
        self.log_a = log_a
        self.wq = nn.Linear(c.d_model, c.q_heads * c.d_head, bias=False)
        self.wk = nn.Linear(c.d_model, c.kv_heads * c.d_head, bias=False)
        self.wv = nn.Linear(c.d_model, c.kv_heads * c.d_head, bias=False)
        self.wo = nn.Linear(c.q_heads * c.d_head, c.d_model, bias=False)

    def forward(
        self,
        x: torch.Tensor,
        mask: torch.Tensor | None = None,
        doc: torch.Tensor | None = None,
    ) -> torch.Tensor:
        """Forward pass — full causal attention, no RoPE, no window.

        Args:
            x: Input tensor [B, T, d_model].
            mask: Attention mask [B, T] or None.
            doc: Document IDs [B, T] for document isolation.

        Returns:
            Output tensor [B, T, d_model].
        """
        B, T, _ = x.shape
        dev = x.device

        # Project to Q, K, V
        q = self.wq(x).view(B, T, self.c.q_heads, self.c.d_head).transpose(1, 2)  # [B, h, T, dh]
        k = self.wk(x).view(B, T, self.c.kv_heads, self.c.d_head).transpose(1, 2)  # [B, kh, T, dh]
        v = self.wv(x).view(B, T, self.c.kv_heads, self.c.d_head).transpose(1, 2)  # [B, kh, T, dh]

        # Build causal mask: [T, T] where 1=keep, 0=mask
        j = torch.arange(T, device=dev)
        i = torch.arange(T, device=dev)
        causal = (j[None, :] <= i[:, None])  # [T, T]
        causal_f = causal.float()  # [T, T]

        # Broadcast to [B, T, T] and combine with optional mask
        attn_mask = causal_f[None, :, :]  # [1, T, T]
        if mask is not None:
            attn_mask = torch.logical_and(attn_mask.bool(), mask[:, None, :].bool())  # [B, T, T]

        # Document isolation: mask across document boundaries
        if doc is not None:
            d = doc[:, None, :]  # [B, 1, T]
            d_t = doc[:, :, None]  # [B, T, 1]
            same_doc = (d == d_t)  # [B, T, T]
            attn_mask = torch.logical_and(attn_mask, same_doc)

        # Full attention with SDPA (GQA enabled).
        # Logarithmic scaling for length extrapolation (SWAN, EMNLP 2025):
        # during inference at extended lengths, scale attention logits by
        # log_a / log(a + n) where a ≈ 362. This is superior to YaRN scaling.
        scale = self.c.d_head**-0.5
        if not torch.is_grad_enabled() and getattr(self.c, "rope_window", 0) is not None and T > (self.c.rope_window or 0):
            # Manual attention with log scaling
            logits = (q @ k.transpose(-2, -1)) * scale  # [B, h, T, T]
            n = torch.arange(T, device=dev).float().unsqueeze(1)  # [T, 1]
            log_scale = self.log_a / (self.log_a + n).log().clamp(min=1.0)  # [T, 1]
            logits = logits * log_scale.unsqueeze(0).unsqueeze(0)  # [B, h, T, T]
            # Convert boolean mask to additive mask
            attn_add = torch.where(
                attn_mask,
                torch.zeros((), dtype=logits.dtype, device=dev),
                _attn_mask_value(logits.dtype, dev),
            )
            logits = logits + attn_add[None, :, :, :]
            attn = F.softmax(logits, dim=-1)
            out = attn @ v
        else:
            # Standard SDPA path
            out = F.scaled_dot_product_attention(
                q,
                k,
                v,
                attn_mask=attn_mask if attn_mask is not None else None,
                scale=scale,
                enable_gqa=True,
            )  # [B, h, T, dh]

        out = out.transpose(1, 2).reshape(B, T, self.c.q_heads * self.c.d_head)
        return self.wo(out)
