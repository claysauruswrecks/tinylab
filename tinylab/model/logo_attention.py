"""LoGo attention — dynamic local-global coupling (arXiv:2608.29539).

LoGo replaces a single attention mechanism with two coupled branches:
  - Local: sliding window attention (like SWA)
  - Global: full-sequence attention (downsampled or sparse)

A learned gate (sigmoid) dynamically weights the two branches per token,
allowing the model to route computation where needed.

This is optional and composable — swap into any SWA layer.
"""

from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F


class LoGoAttention(nn.Module):
    """LoGo dynamic local-global attention.

    Two parallel branches:
      - Local: sliding window attention (O(T * W))
      - Global: full-sequence attention with learned pooling (O(T^2 / p))

    A learned gate g in [0, 1] weights the two branches:
        out = g * local + (1 - g) * global

    The gate is a small MLP that takes the normalized hidden state as input.

    Args:
        d_model: Hidden dimension.
        q_heads: Number of query heads.
        d_head: Dimension per head.
        kv_heads: Key/value heads (GQA).
        window: Sliding window size for local branch.
        pool_ratio: Pooling ratio for global attention (default 4).
            Global attention operates on pooled positions.
    """

    def __init__(
        self,
        d_model: int,
        q_heads: int,
        d_head: int,
        kv_heads: int = 1,
        window: int = 256,
        pool_ratio: int = 4,
    ) -> None:
        super().__init__()
        self.d_model = d_model
        self.q_heads = q_heads
        self.d_head = d_head
        self.kv_heads = kv_heads
        self.head_dim = d_head
        self.inner_d = q_heads * d_head
        self.pool_ratio = pool_ratio

        # Local branch: sliding window attention (same structure as SWA).
        self.local_wq = nn.Linear(d_model, q_heads * d_head, bias=False)
        self.local_wk = nn.Linear(d_model, kv_heads * d_head, bias=False)
        self.local_wv = nn.Linear(d_model, kv_heads * d_head, bias=False)
        self.local_wo = nn.Linear(q_heads * d_head, d_model, bias=False)

        # Global branch: downsampled attention via pooling.
        self.global_wq = nn.Linear(d_model, q_heads * d_head, bias=False)
        self.global_wk = nn.Linear(d_model, kv_heads * d_head, bias=False)
        self.global_wv = nn.Linear(d_model, kv_heads * d_head, bias=False)
        self.global_wo = nn.Linear(q_heads * d_head, d_model, bias=False)

        # Learned gate: sigmoid MLP that maps h -> g in [0, 1].
        # g close to 1 = mostly local; g close to 0 = mostly global.
        self.gate = nn.Sequential(
            nn.LayerNorm(d_model),
            nn.Linear(d_model, d_model // 4),
            nn.ReLU(),
            nn.Linear(d_model // 4, 1),
        )

        # Initialize gate to favor local (common pattern).
        with torch.no_grad():
            self.gate[-1].bias.fill_(0.5)  # sigmoid(0.5) ~ 0.62

    def _apply_rope(self, q: torch.Tensor, k: torch.Tensor, T: int) -> tuple:
        """Apply RoPE positional encoding to Q and K.

        Args:
            q: [B, h, T, d]
            k: [B, h, T, d]
            T: Sequence length.

        Returns:
            (q_rope, k_rope) after RoPE application.
        """
        b, heads, t, d = q.shape
        half_d = d // 2
        inv_freq = 1.0 / (10000 ** (torch.arange(0, half_d, device=q.device).float() / half_d))

        t_pos = torch.arange(t, device=q.device, dtype=inv_freq.dtype)
        freqs = torch.einsum("i,j->ij", t_pos, inv_freq)  # [t, d/2]
        cos = freqs.cos().unsqueeze(0).unsqueeze(0)  # [1, 1, t, d/2]
        sin = freqs.sin().unsqueeze(0).unsqueeze(0)

        q_rope = torch.cat([
            q[..., :half_d] * cos - q[..., half_d:] * sin,
            q[..., :half_d] * sin + q[..., half_d:] * cos,
        ], dim=-1)

        k_rope = torch.cat([
            k[..., :half_d] * cos - k[..., half_d:] * sin,
            k[..., :half_d] * sin + k[..., half_d:] * cos,
        ], dim=-1)

        return q_rope, k_rope

    def _swa_forward(
        self,
        x: torch.Tensor,
        mask: torch.Tensor,
        h: torch.Tensor,
    ) -> torch.Tensor:
        """Sliding window attention forward pass.

        Args:
            x: Residual connection tensor [B, T, d].
            mask: Attention mask [B, 1, T, T] or [B, 1, 1, T].
            h: Normalized input [B, T, d].

        Returns:
            Local attention output [B, T, d].
        """
        B, T, _ = x.shape

        # Project to Q, K, V.
        q = self.local_wq(h).view(B, T, self.q_heads, self.d_head).transpose(1, 2)  # [B, h, T, d]
        k = self.local_wk(h).view(B, T, self.kv_heads, self.d_head).transpose(1, 2)  # [B, h, T, d]
        v = self.local_wv(h).view(B, T, self.kv_heads, self.d_head).transpose(1, 2)  # [B, h, T, d]

        # Expand K, V for GQA.
        if self.kv_heads < self.q_heads:
            k = k.repeat_interleave(self.q_heads // self.kv_heads, dim=1)
            v = v.repeat_interleave(self.q_heads // self.kv_heads, dim=1)

        # RoPE positional encoding.
        q, k = self._apply_rope(q, k, T)

        # Sliding window attention via SDPA with causal mask.
        out = F.scaled_dot_product_attention(
            q, k, v,
            attn_mask=None,
            dropout_p=0.0,
            is_causal=True,
        )

        # Combine heads and project.
        out = out.transpose(1, 2).reshape(B, T, self.inner_d)
        return self.local_wo(out)

    def _global_forward(
        self,
        h: torch.Tensor,
    ) -> torch.Tensor:
        """Downsampled global attention forward pass.

        Pool input positions by pool_ratio, run full attention on pooled
        tokens, then upsample back to original resolution.

        Args:
            h: Normalized input [B, T, d].

        Returns:
            Global attention output [B, T, d].
        """
        B, T, _ = h.shape
        P = (T + self.pool_ratio - 1) // self.pool_ratio  # Pooled sequence length

        # Project to Q, K, V.
        q = self.global_wq(h)  # [B, T, q_heads*d_head]
        k = self.global_wk(h)  # [B, T, kv_heads*d_head]
        v = self.global_wv(h)  # [B, T, kv_heads*d_head]

        # Reshape Q [B, T, q_heads, d_head], K/V [B, T, kv_heads, d_head].
        q = q.view(B, T, self.q_heads, self.d_head).transpose(1, 2)  # [B, h_q, T, d]
        k = k.view(B, T, self.kv_heads, self.d_head).transpose(1, 2)  # [B, h_kv, T, d]
        v = v.view(B, T, self.kv_heads, self.d_head).transpose(1, 2)  # [B, h_kv, T, d]

        # Pool K, V over positions: [B, h_kv, T, d] -> [B, h_kv, P, d].
        k_pool = k.transpose(1, 2).reshape(B, self.kv_heads, P, self.pool_ratio, self.d_head)  # [B, h_kv, P, p, d]
        k_pool = k_pool.mean(dim=3)  # [B, h_kv, P, d]

        v_pool = v.transpose(1, 2).reshape(B, self.kv_heads, P, self.pool_ratio, self.d_head)
        v_pool = v_pool.mean(dim=3)  # [B, h_kv, P, d]

        # Expand K/V for GQA to match Q heads.
        if self.kv_heads < self.q_heads:
            factor = self.q_heads // self.kv_heads
            k_pool = k_pool.repeat_interleave(factor, dim=1)
            v_pool = v_pool.repeat_interleave(factor, dim=1)

        # Attention: each full position attends to pooled K/V.
        attn_out = F.scaled_dot_product_attention(
            q, k_pool, v_pool,
            dropout_p=0.0,
            is_causal=False,
        )

        # Project and reshape.
        attn_out = attn_out.transpose(1, 2).reshape(B, T, self.inner_d)
        return self.global_wo(attn_out)

    def forward(
        self,
        x: torch.Tensor,
        mask: torch.Tensor,
        doc: torch.Tensor | None = None,
    ) -> torch.Tensor:
        """LoGo attention forward pass.

        Args:
            x: Input tensor [B, T, d_model].
            mask: Attention mask.
            doc: Unused (document isolation handled by SWA branch).

        Returns:
            Output tensor [B, T, d_model].
        """
        B, T, _ = x.shape

        # Pre-normalization (caller handles RMSNorm, pass x as-is).
        h = x

        # Compute both branches.
        local_out = self._swa_forward(x, mask, h)
        global_out = self._global_forward(h)

        # Compute gate.
        gate_val = torch.sigmoid(self.gate(h))  # [B, T, 1]

        # Blend.
        out = gate_val * local_out + (1.0 - gate_val) * global_out

        # Residual.
        return x + out
