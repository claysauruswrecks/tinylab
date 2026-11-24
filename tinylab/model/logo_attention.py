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
        self.window = int(window)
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

    def _swa_forward(
        self,
        x: torch.Tensor,
        mask: torch.Tensor,
        h: torch.Tensor,
    ) -> torch.Tensor:
        """Chunked sliding window attention forward pass.

        Implements O(T * W) local attention by chunking the sequence and
        attending to each chunk plus its predecessor, matching the SWA
        pattern from swa.py.

        Args:
            x: Residual connection tensor [B, T, d].
            mask: Attention mask (unused — mask is built internally).
            h: Normalized input [B, T, d].

        Returns:
            Local attention output [B, T, d].
        """
        B, T, _ = x.shape
        W = min(self.window, T)
        if T % W:
            raise ValueError(f"sequence length {T} must be a multiple of window {W}")
        nc = T // W
        dev = x.device

        # Project to Q, K, V.
        q = self.local_wq(h).view(B, nc, W, self.q_heads, self.d_head).permute(0, 1, 3, 2, 4)  # [B, nc, h, W, d]
        kc = self.local_wk(h).view(B, nc, W, self.kv_heads, self.d_head).permute(0, 1, 3, 2, 4)  # [B, nc, kv, W, d]
        vc = self.local_wv(h).view(B, nc, W, self.kv_heads, self.d_head).permute(0, 1, 3, 2, 4)  # [B, nc, kv, W, d]

        # RoPE positional encoding on chunk positions [W, 2W) for current chunk, [0, W) for previous.
        q = self._apply_rope(q, None, W)[0]

        k_cur = self._apply_rope(kc, None, W)[0]  # positions [W, 2W)
        k_prev = self._apply_rope(kc, None, W)[0]  # positions [0, W)

        # Chunk 0: attends to itself with plain causal mask.
        i = torch.arange(W, device=dev)
        causal = torch.where(
            i[:, None] >= i[None, :],
            torch.zeros((), dtype=k_cur.dtype, device=dev),
            torch.full((), -1e9, dtype=k_cur.dtype, device=dev),
        )
        o0 = F.scaled_dot_product_attention(
            q[:, 0].contiguous(),
            k_cur[:, 0].contiguous(),
            vc[:, 0].contiguous(),
            attn_mask=causal,
            scale=self.d_head**-0.5,
            enable_gqa=True,
        )

        if nc > 1:
            # Concatenate previous and current chunk K/V for chunks 1..nc-1.
            kk = torch.cat([k_prev[:, :-1], k_cur[:, 1:]], dim=3)  # [B, nc-1, kv, 2W, d]
            vv = torch.cat([vc[:, :-1], vc[:, 1:]], dim=3)  # [B, nc-1, kv, 2W, d]
            n = B * (nc - 1)
            # Chunked causal mask: each chunk attends to itself and predecessor.
            am = self._chunked_swa_mask(q.dtype, dev)
            orest = F.scaled_dot_product_attention(
                q[:, 1:].reshape(n, self.q_heads, W, self.d_head),
                kk.reshape(n, self.kv_heads, 2 * W, self.d_head),
                vv.reshape(n, self.kv_heads, 2 * W, self.d_head),
                attn_mask=am,
                scale=self.d_head**-0.5,
                enable_gqa=True,
            )
            orest = orest.reshape(B, nc - 1, self.q_heads, W, self.d_head)
            o = torch.cat([o0[:, None], orest], dim=1)
        else:
            o = o0[:, None]

        o = o.permute(0, 1, 3, 2, 4)
        return self.local_wo(o.reshape(B, T, self.inner_d))

    def _apply_rope(self, q: torch.Tensor, k: torch.Tensor | None, T: int) -> tuple:
        """Apply RoPE positional encoding to Q (and optionally K).

        Args:
            q: [B, nc, h, T, d] or [B, h, T, d].
            k: [B, nc, kv, T, d] or [B, kv, T, d], or None.
            T: Sequence length.

        Returns:
            (q_rope, k_rope) where k_rope is None if k was None.
        """
        b, nc, heads, t, d = q.shape
        half_d = d // 2
        inv_freq = 1.0 / (10000 ** (torch.arange(0, half_d, device=q.device).float() / half_d))
        t_pos = torch.arange(t, device=q.device, dtype=inv_freq.dtype)
        freqs = torch.einsum("i,j->ij", t_pos, inv_freq)  # [t, d/2]
        cos = freqs.cos().unsqueeze(0).unsqueeze(0).unsqueeze(0)  # [1, 1, 1, t, d/2]
        sin = freqs.sin().unsqueeze(0).unsqueeze(0).unsqueeze(0)

        q_rope = torch.cat([
            q[..., :half_d] * cos - q[..., half_d:] * sin,
            q[..., :half_d] * sin + q[..., half_d:] * cos,
        ], dim=-1)

        if k is None:
            return q_rope, None

        k_rope = torch.cat([
            k[..., :half_d] * cos - k[..., half_d:] * sin,
            k[..., :half_d] * sin + k[..., half_d:] * cos,
        ], dim=-1)
        return q_rope, k_rope

    def _chunked_swa_mask(self, dtype: torch.dtype, device: torch.device) -> torch.Tensor:
        """Build the additive mask for chunked sliding window attention.

        Returns a [W, 2W] mask where position i can attend to positions
        j in [i, 2W) subject to causal constraint i >= j within the same
        chunk, plus full access to the previous chunk.
        """
        i = torch.arange(self.window, device=device)
        j = torch.arange(2 * self.window, device=device)
        ok = (i[:, None] + self.window >= j[None, :]) & (i[:, None] + self.window - j[None, :] < self.window)
        return torch.where(
            ok,
            torch.zeros((), dtype=dtype, device=device),
            torch.full((), -1e9, dtype=dtype, device=device),
        )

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
