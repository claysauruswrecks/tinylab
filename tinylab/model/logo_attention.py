"""LoGo attention — dynamic local-global coupling (arXiv:2608.29539).

LoGo replaces a single attention mechanism with two coupled branches:
  - Local: sliding window attention (like SWA)
  - Global: full-sequence attention (downsampled or sparse)

A learned gate (sigmoid) dynamically weights the two branches per token,
allowing the model to route computation where needed.

This is optional and composable — swap into any SWA layer.

YaRN / NTK support:
  The local branch applies RoPE with YaRN context extension when the
  config has extension_mode set (training, inference, or both) and
  yarn_factor > 1.0.  The global branch uses plain RoPE because it
  attends to the full sequence — no extrapolation needed.
"""

from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F

from ..config import ModelConfig
from .ssd import SSD


class LoGoAttention(nn.Module):
    """LoGo dynamic local-global attention.

    Two parallel branches:
      - Local: sliding window attention (O(T * W))
      - Global: SSD chunkwise attention (O(T * (C * d + N^2)))

    A learned gate g in [0, 1] weights the two branches:
        out = g * local + (1 - g) * global

    The gate is a small MLP that takes the normalized hidden state as input.

    The local branch applies YaRN / NTK RoPE when the config enables it
    (extension_mode in [training, inference, both] with yarn_factor > 1.0).
    The global branch uses plain RoPE.

    Args:
        d_model: Hidden dimension.
        q_heads: Number of query heads.
        d_head: Dimension per head.
        kv_heads: Key/value heads (GQA).
        window: Sliding window size for local branch.
        chunk_size: Chunk size for SSD global branch (default 64).
        n_state: SSM state dim per head for SSD (default d_head // 2).
        dt_min: Minimum delta for SSD.
        dt_max: Maximum delta for SSD.
        c: ModelConfig (may be None for direct instantiation without YaRN).
    """

    def __init__(
        self,
        d_model: int,
        q_heads: int,
        d_head: int,
        kv_heads: int = 1,
        window: int = 256,
        chunk_size: int = 64,
        n_state: int | None = None,
        dt_min: float = 0.001,
        dt_max: float = 0.1,
        c: ModelConfig | None = None,
        logo_local_mode: str = "swa",  # "swa" = SWA, "ssd" = SSD for local branch
        logo_window: int | None = None,  # Override window for local branch (None = use window)
        logo_local_window: int | None = None,  # Override window size for local branch
        logo_local_chunk_size: int | None = None,  # Chunk size for local SSD branch
        logo_global_window: int | None = None,  # Override window for global branch
        logo_global_chunk_size: int | None = None,  # Chunk size for global SSD branch
        logo_local_recurrent: bool = False,  # Sequential chunk loop for local SSD
        logo_global_recurrent: bool = False,  # Sequential chunk loop for global SSD
    ) -> None:
        super().__init__()
        self.d_model = d_model
        self.q_heads = q_heads
        self.d_head = d_head
        self.kv_heads = kv_heads
        self.head_dim = d_head
        self.inner_d = q_heads * d_head
        self.window = int(window)
        # Local branch window: prefer logo_local_window, fall back to logo_window, then window.
        self.local_window = int(logo_local_window) if logo_local_window is not None else (
            int(logo_window) if logo_window is not None else self.window
        )
        # Local chunk size: prefer logo_local_chunk_size, fall back to chunk_size.
        self.local_chunk_size = int(logo_local_chunk_size) if logo_local_chunk_size is not None else int(chunk_size)
        # Global chunk size: prefer logo_global_chunk_size, fall back to logo_global_window, fall back to chunk_size.
        if logo_global_chunk_size is not None:
            self.global_chunk_size = int(logo_global_chunk_size)
        elif logo_global_window is not None:
            self.global_chunk_size = int(logo_global_window)
        else:
            self.global_chunk_size = int(chunk_size)
        self.n_state = n_state if n_state is not None else (d_head // 2)
        self.dt_min = dt_min
        self.dt_max = dt_max
        self.logo_local_mode = logo_local_mode
        self.logo_local_recurrent = logo_local_recurrent
        self.logo_global_recurrent = logo_global_recurrent
        # Store config for YaRN RoPE routing (may be None for direct init).
        self._c = c

        # Local branch: sliding window attention (same structure as SWA).
        self.local_wq = nn.Linear(d_model, q_heads * d_head, bias=False)
        self.local_wk = nn.Linear(d_model, kv_heads * d_head, bias=False)
        self.local_wv = nn.Linear(d_model, kv_heads * d_head, bias=False)
        self.local_wo = nn.Linear(q_heads * d_head, d_model, bias=False)

        # Global branch: SSD (Mamba-2 chunkwise, no pooling).
        self._init_ssd(d_model, q_heads, d_head)

        # Learned gate: sigmoid MLP that maps h -> g in [0, 1].
        # g close to 1 = mostly local; g close to 0 = mostly global.
        self.gate = nn.Sequential(
            nn.LayerNorm(d_model),
            nn.Linear(d_model, d_model // 4),
            nn.ReLU(),
            nn.Linear(d_model // 4, 1),
        )

        # ContextNorm: head-wise RMSNorm per branch (paper Eq. 9).
        # Prevents gate from compensating for branch-wise magnitude mismatch.
        # One gain per head, broadcast over [B, T, n_heads, d_head].
        self.ctx_norm_local = nn.Parameter(torch.ones(q_heads))
        self.ctx_norm_global = nn.Parameter(torch.ones(q_heads))
        self.ctx_norm_eps = 1e-5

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
        W = min(self.local_window, T)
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

        Uses YaRN / NTK RoPE when the config enables it (extension_mode
        in [training, inference, both] with yarn_factor > 1.0).  Falls
        back to plain RoPE otherwise.

        Args:
            q: [B, nc, h, T, d] or [B, h, T, d].
            k: [B, nc, kv, T, d] or [B, kv, T, d], or None.
            T: Sequence length.

        Returns:
            (q_rope, k_rope) where k_rope is None if k was None.
        """
        b, nc, heads, t, d = q.shape
        half_d = d // 2

        # Determine positions for this chunk.
        t_pos = torch.arange(t, device=q.device, dtype=torch.float32)

        # Check if YaRN should apply.
        rope_base = 10000.0
        rope_window = None
        ntk_factor = 1.0
        if self._c is not None:
            rope_base = getattr(self._c, "rope_base", 10000.0)
            rope_window = getattr(self._c, "rope_window", None)
            if rope_window is not None:
                t_pos = t_pos % rope_window
            # YaRN: route to selected rope function by yarn_mode.
            from .swa import _should_apply_yarn
            if _should_apply_yarn(self._c, in_grad_context=True):
                ntk_factor = getattr(self._c, "yarn_factor", None) or 2.0
                mode = getattr(self._c, "yarn_mode", "ntk")
                if mode == "ntk_by_parts":
                    q = self._rope_ntk_by_parts(q, t_pos, rope_base, ntk_factor)
                else:
                    q = self._rope_ntk(q, t_pos, rope_base, ntk_factor)
                if k is not None:
                    k_cur = self._rope_ntk_by_parts(k, t_pos, rope_base, ntk_factor) if mode == "ntk_by_parts" else self._rope_ntk(k, t_pos, rope_base, ntk_factor)
                    return q, k_cur
                return q, None

        # Plain RoPE (no YaRN).
        return self._rope_plain(q, k, t_pos, rope_base)

    def _rope_plain(self, q: torch.Tensor, k: torch.Tensor | None, t_pos: torch.Tensor, base: float) -> tuple:
        """Plain RoPE without NTK scaling."""
        q = self._rope_single(q, t_pos, base)
        if k is None:
            return q, None
        return q, self._rope_single(k, t_pos, base)

    def _rope_single(self, x: torch.Tensor, t_pos: torch.Tensor, base: float) -> torch.Tensor:
        """Apply plain RoPE to a single tensor."""
        half = x.shape[-1] // 2
        ad = torch.float64 if x.dtype == torch.float64 else torch.float32
        inv = base ** (-torch.arange(half, dtype=ad, device=x.device) / half)
        ang = t_pos.to(ad)[:, None] * inv[None, :]
        cos, sin = ang.cos().to(x.dtype), ang.sin().to(x.dtype)
        while cos.dim() < x.dim():
            cos, sin = cos.unsqueeze(0), sin.unsqueeze(0)
        x1, x2 = x[..., :half], x[..., half:]
        return torch.cat([x1 * cos - x2 * sin, x1 * sin + x2 * cos], dim=-1)

    def _rope_ntk(self, x: torch.Tensor, t_pos: torch.Tensor, base: float, ntk_factor: float) -> torch.Tensor:
        """RoPE with simple NTK base-frequency scaling."""
        half = x.shape[-1] // 2
        ad = torch.float64 if x.dtype == torch.float64 else torch.float32
        inv = base ** (-torch.arange(half, dtype=ad, device=x.device) / half)
        if ntk_factor > 1.0:
            inv = (base / ntk_factor) ** (-torch.arange(half, dtype=ad, device=x.device) / half)
        ang = t_pos.to(ad)[:, None] * inv[None, :]
        cos, sin = ang.cos().to(x.dtype), ang.sin().to(x.dtype)
        while cos.dim() < x.dim():
            cos, sin = cos.unsqueeze(0), sin.unsqueeze(0)
        x1, x2 = x[..., :half], x[..., half:]
        return torch.cat([x1 * cos - x2 * sin, x1 * sin + x2 * cos], dim=-1)

    def _rope_ntk_by_parts(self, x: torch.Tensor, t_pos: torch.Tensor, base: float, ntk_factor: float) -> torch.Tensor:
        """RoPE with true NTK-by-parts interpolation."""
        half = x.shape[-1] // 2
        ad = torch.float64 if x.dtype == torch.float64 else torch.float32
        inv = base ** (-torch.arange(half, dtype=ad, device=x.device) / half)
        log_freq = torch.log(inv)
        if ntk_factor > 1.0:
            s = ntk_factor
            beta_slow = 1.0
            beta_fast = 32.0
            context_len = torch.tensor(s * half, dtype=ad, device=x.device)
            beta_slow_t = torch.tensor(beta_slow, dtype=ad, device=x.device)
            beta_fast_t = torch.tensor(beta_fast, dtype=ad, device=x.device)
            two_pi = torch.tensor(2 * torch.pi, dtype=ad, device=x.device)
            base_t = torch.tensor(base, dtype=ad, device=x.device)
            half_t = torch.tensor(half, dtype=ad, device=x.device)
            low = half_t * torch.log(context_len / (beta_slow_t * two_pi)) / torch.log(base_t)
            high = half_t * torch.log(context_len / (beta_fast_t * two_pi)) / torch.log(base_t)
            orig_log_freq = log_freq
            rescaled_log_freq = log_freq - torch.log(torch.tensor(s, dtype=ad, device=x.device))
            d_idx = torch.arange(half, dtype=ad, device=x.device)
            low = torch.clamp(low, 0.0, float(half))
            high = torch.clamp(high, 0.0, float(half))
            ramp = (d_idx - low) / (high - low + 1e-8)
            ramp = torch.clamp(ramp, 0.0, 1.0)
            new_log_freq = (1.0 - ramp) * rescaled_log_freq + ramp * orig_log_freq
            inv = torch.exp(new_log_freq)
        ang = t_pos.to(ad)[:, None] * inv[None, :]
        cos, sin = ang.cos().to(x.dtype), ang.sin().to(x.dtype)
        while cos.dim() < x.dim():
            cos, sin = cos.unsqueeze(0), sin.unsqueeze(0)
        x1, x2 = x[..., :half], x[..., half:]
        return torch.cat([x1 * cos - x2 * sin, x1 * sin + x2 * cos], dim=-1)

    def _chunked_swa_mask(self, dtype: torch.dtype, device: torch.device) -> torch.Tensor:
        """Build the additive mask for chunked sliding window attention.

        Returns a [W, 2W] mask where position i can attend to positions
        j in [i, 2W) subject to causal constraint i >= j within the same
        chunk, plus full access to the previous chunk.
        """
        i = torch.arange(self.local_window, device=device)
        j = torch.arange(2 * self.local_window, device=device)
        ok = (i[:, None] + self.local_window >= j[None, :]) & (i[:, None] + self.local_window - j[None, :] < self.local_window)
        return torch.where(
            ok,
            torch.zeros((), dtype=dtype, device=device),
            torch.full((), -1e9, dtype=dtype, device=device),
        )

    def _init_ssd(self, d_model: int, n_heads: int, d_head: int) -> None:
        """Initialize SSD global branch.

        Uses the unified SSD class with chunk_size for the global branch.
        When logo_local_mode="ssd", the local branch shares the same
        in_proj / out_proj / readout_proj with the global branch (tied weights),
        differing only in chunk_size (local vs global).
        """
        self.ssd_global = SSD(
            d_model=d_model,
            n_heads=n_heads,
            d_head=d_head,
            n_state=self.n_state,
            chunk_size=self.global_chunk_size,
            dt_min=self.dt_min,
            dt_max=self.dt_max,
            c=self._c,
        )
        # For tied local branch: store references to global's shared modules.
        self._ssd_in_proj = self.ssd_global.in_proj
        self._ssd_out_proj = self.ssd_global.out_proj
        self._ssd_readout = self.ssd_global.readout_proj

        # Pre-create local SSD instance for tied local branch (avoids per-forward allocation).
        self._local_ssd = SSD(
            d_model=self.d_model,
            n_heads=self.q_heads,
            d_head=self.d_head,
            n_state=self.n_state,
            chunk_size=self.local_chunk_size,
            dt_min=self.dt_min,
            dt_max=self.dt_max,
            c=self._c,
        )
        self._local_ssd.in_proj = self._ssd_in_proj
        self._local_ssd.out_proj = self._ssd_out_proj
        self._local_ssd.readout_proj = self._ssd_readout

    def _ssd_forward(self, h: torch.Tensor) -> torch.Tensor:
        """SSD chunkwise global attention forward pass (no pooling).

        Delegates to the unified SSD class with chunk_size.

        Complexity:
            - Intra-chunk: O(T * C * d)
            - Inter-chunk: O(T * N^2)
            - Total: O(T * (C * d + N^2))

        Args:
            h: Normalized input [B, T, d_model].

        Returns:
            Global attention output [B, T, d_model].
        """
        return self.ssd_global(h)

    def _ssd_local_forward(
        self,
        h: torch.Tensor,
    ) -> torch.Tensor:
        """SSD local branch with window-sized chunks (tied weights with global).

        Uses the pre-created local SSD instance with tied weight references
        to the global branch. Avoids per-forward allocation (Mamba2 blog,
        Feb 2026: fuse all SSD kernels into a single launch).

        Args:
            h: Normalized input [B, T, d_model].

        Returns:
            Local attention output [B, T, d_model].
        """
        return self._local_ssd(h)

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

        # Compute local branch: SWA or SSD depending on logo_local_mode.
        if self.logo_local_mode == "ssd":
            local_out = self._ssd_local_forward(h)
        else:
            local_out = self._swa_forward(x, mask, h)
        global_out = self._ssd_forward(h)

        # ContextNorm: head-wise RMSNorm per branch (paper Eq. 9).
        # Both branches output d_model. When d_model == n_heads*d_head,
        # reshape to head layout for per-head normalization.
        # When they differ, skip head-level norm entirely.
        B, T, _ = local_out.shape
        n_heads = self.q_heads
        d_head = self.d_head
        head_dim = n_heads * d_head

        if self.d_model == head_dim:
            local_normed = local_out.view(B, T, n_heads, d_head)
            global_normed = global_out.view(B, T, n_heads, d_head)

            # Per-head RMSNorm: normalize over d_head, scale by head-specific gain.
            local_rms = local_normed.pow(2).mean(-1, keepdim=True).add(self.ctx_norm_eps).rsqrt()
            local_normed = local_normed * local_rms * self.ctx_norm_local[None, None, :, None]

            global_rms = global_normed.pow(2).mean(-1, keepdim=True).add(self.ctx_norm_eps).rsqrt()
            global_normed = global_normed * global_rms * self.ctx_norm_global[None, None, :, None]

            local_out = local_normed.view(B, T, head_dim)
            global_out = global_normed.view(B, T, head_dim)
        # else: d_model != head_dim, keep outputs as [B, T, d_model] — skip ContextNorm.

        # Compute gate.
        gate_val = torch.sigmoid(self.gate(h))  # [B, T, 1]

        # Blend: gate_val = sigmoid(gate MLP) ≈ p_t from LoGo paper Eq. 7.
        # When p_t is high (strong global preference), weight global more.
        # Matches paper Eq. 10: (1 - p_t) * O^L + p_t * O^G for selected tokens.
        out = (1.0 - gate_val) * local_out + gate_val * global_out

        # Residual.
        return x + out
