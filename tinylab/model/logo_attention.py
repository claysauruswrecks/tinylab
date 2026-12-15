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
from .swa import _attn_mask_value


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

    Recurrent mode:
      When logo_local_recurrent=True, the local SSD branch uses step()
      for O(1) decoding. The SWA local branch caches KV pairs for
      autoregressive decode.
      When logo_global_recurrent=True, the global SSD branch uses step()
      for O(1) decoding with cached SSM state.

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
        logo_local_mode: "swa" or "ssd" for local branch.
        logo_window: Override window for local branch (None = use window).
        logo_local_window: Override window size for local branch.
        logo_local_chunk_size: Chunk size for local SSD branch.
        logo_global_window: Override window for global branch.
        logo_global_chunk_size: Chunk size for global SSD branch.
        logo_local_recurrent: Use recurrent mode for local SSD branch.
        logo_global_recurrent: Use recurrent mode for global SSD branch.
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
        logo_local_mode: str = "swa",  # DEPRECATED: use logo_anchor_local_mode + logo_looped_local_mode
        logo_anchor_local_mode: str = "swa",  # "swa" or "ssd" for layer0 (anchor) local branch
        logo_looped_local_mode: str = "ssd",  # "swa" or "ssd" for looped blocks local branch
        logo_window: int | None = None,  # Override window for local branch (None = use window)
        logo_local_window: int | None = None,  # Override window size for local branch
        logo_local_chunk_size: int | None = None,  # Chunk size for local SSD branch
        logo_global_window: int | None = None,  # Override window for global branch
        logo_global_chunk_size: int | None = None,  # Chunk size for global SSD branch
        logo_local_recurrent: bool = False,  # Sequential chunk loop for local SSD
        logo_global_recurrent: bool = False,  # Sequential chunk loop for global SSD
        logo_shared_ssd: SSD | None = None,  # Shared SSD instance for cross-block weight tying
        logo_mode: str = "full",  # "full" = layer 0 (gate+blend+SWA-aug), "local" = layers 1-4 (SSD only)
        logo_gate: bool = False,  # Enable learned gate MLP
        logo_ctx_norm: bool = False,  # Enable ContextNorm head-wise RMSNorm
        logo_hymba: bool = False,  # Enable Hymba-style per-channel blending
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
        # Per-layer local mode: anchor (layer0) vs looped blocks.
        # logo_local_mode is kept for backward compat (deprecated).
        self.logo_anchor_local_mode = logo_anchor_local_mode
        self.logo_looped_local_mode = logo_looped_local_mode
        self.logo_local_mode = logo_local_mode  # deprecated, kept for compat
        self.logo_local_recurrent = logo_local_recurrent
        self.logo_global_recurrent = logo_global_recurrent
        # Mode: "full" (layer 0) or "local" (layers 1-4).
        # "local" strips dead components: gate, blend, SWA-aug, ctx_norm, local attention.
        self.logo_mode = logo_mode
        # Shared SSD for cross-block weight tying (may be None for non-composition use).
        self._logo_shared_ssd = logo_shared_ssd
        # Store config for YaRN RoPE routing (may be None for direct init).
        self._c = c

        # --- Local branch: sliding window attention (same structure as SWA). ---
        # Only active in "full" mode (layer 0). In "local" mode (layers 1-4),
        # the local SSD branch runs standalone — no SWA, no blending.
        if self.logo_mode == "full":
            self.local_wq = nn.Linear(d_model, q_heads * d_head, bias=False)
            self.local_wk = nn.Linear(d_model, kv_heads * d_head, bias=False)
            self.local_wv = nn.Linear(d_model, kv_heads * d_head, bias=False)
            self.local_wo = nn.Linear(q_heads * d_head, d_model, bias=False)

        # Global branch: SSD (Mamba-3 chunkwise, no pooling).
        self._init_ssd(d_model, q_heads, d_head)

        # --- Experimental component flags (Change 3, 7, 8: enabled via config) ---
        # All implemented components stay in codebase, controlled via config flags.
        self.logo_gate = logo_gate       # Gate MLP (Change 8: direct blend when False)
        self.logo_ctx_norm = logo_ctx_norm   # ContextNorm (Change 3: disabled when False)
        self.logo_hymba = logo_hymba      # Hymba blending (Change 3: disabled when False)
        self.logo_kv_aug = False     # KV augmentation (Change 7: removed)

        # --- Learned gate: sigmoid MLP that maps h -> g in [0, 1]. ---
        # Only active in "full" mode. Controlled by `logo_gate` config flag.
        if self.logo_mode == "full":
            self._logo_gate_mlp = nn.Sequential(
                nn.LayerNorm(d_model),
                nn.Linear(d_model, d_model // 4),
                nn.LeakyReLU(0.1),
                nn.Linear(d_model // 4, 1),
            )
            # Initialize gate to favor local (common pattern).
            with torch.no_grad():
                self._logo_gate_mlp[-1].bias.fill_(0.5)  # sigmoid(0.5) ~ 0.62

        # --- ContextNorm: head-wise RMSNorm per branch (paper Eq. 9). ---
        # Only active in "full" mode. Controlled by `logo_ctx_norm` config flag.
        if self.logo_mode == "full":
            self._logo_ctx_norm_local = nn.Parameter(torch.ones(q_heads))
            self._logo_ctx_norm_global = nn.Parameter(torch.ones(q_heads))
            self._logo_ctx_norm_eps = 1e-5

        # --- Hymba-style learnable blending ---
        # Only active in "full" mode. Controlled by `logo_hymba` config flag (default False).
        if self.logo_mode == "full":
            self._logo_blend_beta1 = nn.Parameter(torch.ones(q_heads, d_head))  # [n_heads, d_head]
            self._logo_blend_beta2 = nn.Parameter(torch.ones(q_heads, d_head))  # [n_heads, d_head]
            with torch.no_grad():
                self._logo_blend_beta1.fill_(1.0)
                self._logo_blend_beta2.fill_(1.0)

        # --- SISA-style: global SSD state → local SWA KV augmentation ---
        # Only active in "full" mode. Disabled by default (Change 7: removed).
        # Enable via config flag `enable_logo_kv_aug` for experiments on other architectures.
        if self.logo_mode == "full":
            self._logo_global_to_local_k_proj = nn.Linear(d_model, kv_heads * d_head, bias=False)
            self._logo_global_to_local_v_proj = nn.Linear(d_model, kv_heads * d_head, bias=False)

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
            _attn_mask_value(k_cur.dtype, dev),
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
            _attn_mask_value(dtype, device),
        )

    def _swa_forward_with_global_kv(
        self,
        x: torch.Tensor,
        mask: torch.Tensor,
        h: torch.Tensor,
        gkv_k: torch.Tensor,
        gkv_v: torch.Tensor,
    ) -> torch.Tensor:
        """Chunked sliding window attention with global SSD KV augmentation.

        Re-runs the local SWA forward pass, but injects the global SSD's
        projected K/V tokens into every chunk's KV cache. This lets the
        local window attend to global context without expanding its
        receptive field.

        The global K/V tokens are already projected from global SSD output.

        Args:
            x: Residual connection tensor [B, T, d].
            mask: Attention mask (unused — mask is built internally).
            h: Normalized input [B, T, d].
            gkv_k: Pre-projected global K tokens [B, T, kv_heads * d_head].
            gkv_v: Pre-projected global V tokens [B, T, kv_heads * d_head].

        Returns:
            Local attention output with global KV augmentation [B, T, d].
        """
        B, T, _ = x.shape
        W = min(self.local_window, T)
        if T % W:
            raise ValueError(f"sequence length {T} must be a multiple of window {W}")
        nc = T // W
        dev = x.device

        # Project to Q, K, V for local SWA.
        q = self.local_wq(h).view(B, nc, W, self.q_heads, self.d_head).permute(0, 1, 3, 2, 4)  # [B, nc, h, W, d]
        kc = self.local_wk(h).view(B, nc, W, self.kv_heads, self.d_head).permute(0, 1, 3, 2, 4)  # [B, nc, kv, W, d]
        vc = self.local_wv(h).view(B, nc, W, self.kv_heads, self.d_head).permute(0, 1, 3, 2, 4)  # [B, nc, kv, W, d]

        # Reshape pre-projected global K/V to chunk layout.
        gkv_k = gkv_k.view(B, nc, W, self.kv_heads, self.d_head).permute(0, 1, 3, 2, 4)  # [B, nc, kv, W, d]
        gkv_v = gkv_v.view(B, nc, W, self.kv_heads, self.d_head).permute(0, 1, 3, 2, 4)  # [B, nc, kv, W, d]

        # RoPE positional encoding on chunk positions.
        q = self._apply_rope(q, None, W)[0]

        k_cur = self._apply_rope(kc, None, W)[0]  # positions [W, 2W)
        k_prev = self._apply_rope(kc, None, W)[0]  # positions [0, W)

        # Chunk 0: attends to itself + global KV with causal mask.
        # Global KV tokens are fully visible (unmasked) — they represent
        # global context that the local window should attend to.
        i = torch.arange(W, device=dev)
        causal = torch.where(
            i[:, None] >= i[None, :],
            torch.zeros((), dtype=k_cur.dtype, device=dev),
            _attn_mask_value(k_cur.dtype, dev),
        )
        # Prepend global KV to local KV for chunk 0.
        kk0 = torch.cat([gkv_k[:, 0], k_cur[:, 0]], dim=2)  # [B, kv, W+W, d]
        vv0 = torch.cat([gkv_v[:, 0], vc[:, 0]], dim=2)  # [B, kv, W+W, d]
        # Augmented mask: global KV fully visible (all zeros = no penalty),
        # local KV causal.
        causal_aug = torch.cat([
            torch.zeros((W, W), dtype=causal.dtype, device=dev),  # global KV: all visible
            causal,  # local KV: causal
        ], dim=1)
        o0 = F.scaled_dot_product_attention(
            q[:, 0].contiguous(),
            kk0.contiguous(),
            vv0.contiguous(),
            attn_mask=causal_aug,
            scale=self.d_head**-0.5,
            enable_gqa=True,
        )

        if nc > 1:
            # Concatenate previous + global KV + current chunk K/V for chunks 1..nc-1.
            kk = torch.cat([gkv_k[:, :-1], k_prev[:, :-1], k_cur[:, 1:]], dim=3)  # [B, nc-1, kv, 2W+W, d]
            vv = torch.cat([gkv_v[:, :-1], vc[:, :-1], vc[:, 1:]], dim=3)  # [B, nc-1, kv, 2W+W, d]
            n = B * (nc - 1)
            # Build augmented mask: global KV fully visible (all zeros),
            # then previous chunk fully visible, then causal for current.
            # [3W] columns: [global W, prev W, cur W]
            am_rows = []
            for wi in range(W):
                row = []
                for wj in range(W):
                    row.append(torch.zeros((), dtype=k_cur.dtype, device=dev))  # global KV: fully visible
                for wj in range(W):
                    row.append(torch.zeros((), dtype=k_cur.dtype, device=dev) if wi + W >= wj else _attn_mask_value(k_cur.dtype, dev))  # prev: full access
                for wj in range(W):
                    row.append(torch.zeros((), dtype=k_cur.dtype, device=dev) if wi + 2 * W >= wj + W else _attn_mask_value(k_cur.dtype, dev))  # cur: causal
                am_rows.append(torch.tensor(row, dtype=k_cur.dtype, device=dev))
            am = torch.stack(am_rows)
            orest = F.scaled_dot_product_attention(
                q[:, 1:].reshape(n, self.q_heads, W, self.d_head),
                kk.reshape(n, self.kv_heads, 3 * W, self.d_head),
                vv.reshape(n, self.kv_heads, 3 * W, self.d_head),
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

    def _init_ssd(self, d_model: int, n_heads: int, d_head: int) -> None:
        """Initialize SSD global branch.

        Uses the unified SSD class with chunk_size for the global branch.
        When logo_local_mode="ssd", the local branch shares the same
        in_proj / out_proj / readout_proj with the global branch (tied weights),
        differing only in chunk_size (local vs global).

        When logo_shared_ssd is provided (cross-block weight tying), the SSD
        instances are created fresh but their projection weights are replaced
        with the shared SSD's projections.

        Both SSD instances are created in "parallel" mode; mode switching
        happens at inference time via set_mode().
        """
        if self._logo_shared_ssd is not None:
            # Cross-block weight tying: each block gets its own in_proj
            # (per-layer expressivity for selective scan gating), but shares
            # out_proj / readout_proj (tied output, like the vocab readout).
            self.ssd_global = SSD(
                d_model=d_model,
                n_heads=n_heads,
                d_head=d_head,
                n_state=self.n_state,
                chunk_size=self.global_chunk_size,
                dt_min=self.dt_min,
                dt_max=self.dt_max,
                c=self._c,
                mode="parallel",
            )
            self._local_ssd = SSD(
                d_model=self.d_model,
                n_heads=self.q_heads,
                d_head=self.d_head,
                n_state=self.n_state,
                chunk_size=self.local_chunk_size,
                dt_min=self.dt_min,
                dt_max=self.dt_max,
                c=self._c,
                mode="parallel",
            )
            # Per-block in_proj (untied) — each block learns its own
            # selective-scan gating.
            # Shared out_proj / readout_proj (tied) — same output projection
            # across all blocks, like tied vocab embeddings.
            self.ssd_global.out_proj = self._logo_shared_ssd.out_proj
            self.ssd_global.readout_proj = self._logo_shared_ssd.readout_proj
            self._local_ssd.out_proj = self._logo_shared_ssd.out_proj
            self._local_ssd.readout_proj = self._logo_shared_ssd.readout_proj
        else:
            # Original behavior: create ssd_global, then tie _local_ssd to it.
            self.ssd_global = SSD(
                d_model=d_model,
                n_heads=n_heads,
                d_head=d_head,
                n_state=self.n_state,
                chunk_size=self.global_chunk_size,
                dt_min=self.dt_min,
                dt_max=self.dt_max,
                c=self._c,
                mode="parallel",  # Mode set at inference time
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
                mode="parallel",  # Mode set at inference time
            )
            self._local_ssd.in_proj = self._ssd_in_proj
            self._local_ssd.out_proj = self._ssd_out_proj
            self._local_ssd.readout_proj = self._ssd_readout

    def _ssd_forward(self, h: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor | None]:
        """SSD chunkwise global attention forward pass (no pooling).

        Returns both the output and the final chunk state for state resumption.

        Complexity:
            - Intra-chunk: O(T * C * d)
            - Inter-chunk: O(T * N^2)
            - Total: O(T * (C * d + N^2))

        Args:
            h: Normalized input [B, T, d_model].

        Returns:
            (global_output, final_state) where:
              - global_output: [B, T, d_model]
              - final_state: [B, n_heads, n_state, d_head] or None
        """
        out = self.ssd_global(h)
        # Extract final state for resumption into local SSD.
        # The SSD state shape is [B, n_heads, n_state, d_head].
        # ssd_global.states holds the inter-chunk states.
        # final state = states[:, -1] if nc > 1, else states[:, 0].
        states = getattr(self.ssd_global, "states", None)
        if states is not None and states.numel() > 0:
            final_state = states[:, -1]
        else:
            final_state = None
        return out, final_state

    def _ssd_local_forward(
        self,
        h: torch.Tensor,
        global_final_state: torch.Tensor | None = None,
    ) -> torch.Tensor:
        """SSD local branch with window-sized chunks (tied weights with global).

        If global_final_state is provided, initializes local SSD state from
        it (state resumption — Option B). The global SSD's final state at
        the sequence boundary becomes the local SSD's initial state.

        Args:
            h: Normalized input [B, T, d_model].
            global_final_state: Optional state from global SSD for resumption.

        Returns:
            Local attention output [B, T, d_model].
        """
        if global_final_state is not None:
            # State resumption: initialize local SSD with global's final state.
            # This is MARCH-style cumulative checkpointing — the global state
            # captures evolving memory across the full sequence, and the local
            # branch inherits it at the window boundary.
            # Copy the state tensor into local SSD's state buffer.
            if self._local_ssd.states is not None:
                # Set the initial state for the local SSD.
                # The SSD's state transition starts from states[:, 0] for the
                # first chunk, so we seed it with the global final state.
                self._local_ssd.states = global_final_state.unsqueeze(1).expand(
                    -1, self._local_ssd.states.shape[1], -1, -1, -1
                ).contiguous()
        return self._local_ssd(h)

    def set_mode(self, mode: str) -> None:
        """Switch between parallel and recurrent modes for both SSD branches.

        Args:
            mode: "parallel" for full-sequence processing,
                  "recurrent" for single-token decode via step().
        """
        if hasattr(self, 'ssd_global'):
            self.ssd_global.set_mode(mode)
        if hasattr(self, '_local_ssd'):
            self._local_ssd.set_mode(mode)

    def reset_ssd_state(self, B: int, device: torch.device) -> tuple:
        """Reset SSM state for both SSD branches.

        Args:
            B: Batch size.
            device: Device for the state tensors.

        Returns:
            (global_state, local_state) tuples ready for step().
        """
        global_state = self.ssd_global.reset_state(B, device) if hasattr(self, 'ssd_global') else None
        # Use the correct local mode based on logo_mode (layer0 vs looped).
        if hasattr(self, '_local_ssd'):
            if self.logo_mode == "local":
                use_local = self.logo_looped_local_mode == "ssd"
            else:
                use_local = self.logo_anchor_local_mode == "ssd"
        else:
            use_local = False
        local_state = self._local_ssd.reset_state(B, device) if use_local else None
        return global_state, local_state

    def step_ssd(
        self,
        h: torch.Tensor,
        global_state: torch.Tensor,
        local_state: torch.Tensor | None = None,
    ) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor | None, torch.Tensor | None]:
        """Single-token recurrent decode step for SSD branches.

        Args:
            h: Input tensor [B, 1, d_model].
            global_state: Global SSD state [B, n_heads, n_state, d_head].
            local_state: Local SSD state (if logo_local_mode == "ssd").

        Returns:
            (global_out, new_global_state, local_out_or_None, new_local_state_or_None)
        """
        # Global branch
        global_out, new_global_state = self.ssd_global.step(h, global_state)

        # Local branch (only if SSD mode)
        local_out = None
        new_local_state = None
        # Determine local mode based on logo_mode (layer0 vs looped).
        if self.logo_mode == "local":
            local_ssd_active = self.logo_looped_local_mode == "ssd"
        else:
            local_ssd_active = self.logo_anchor_local_mode == "ssd"
        if local_ssd_active and local_state is not None:
            local_out, new_local_state = self._local_ssd.step(h, local_state)

        return global_out, new_global_state, local_out, new_local_state

    def forward(
        self,
        x: torch.Tensor,
        mask: torch.Tensor,
        doc: torch.Tensor | None = None,
    ) -> torch.Tensor:
        """LoGo attention forward pass with hybrid SSM-Attention fusion.

        In parallel mode: processes the full sequence at once.
        In recurrent mode: falls back to parallel for full-sequence
        processing (recurrent mode uses step() instead).

        Hybrid fusion (2026-12-08):
          1. Global SSD state → Local SSD state resumption (Option B, MARCH-style).
          2. Global SSD output → Local SWA KV augmentation (MemMamba-style).
          3. Global SSD output → Local SWA score bias (SISA-style).
          4. Hymba-style per-channel β1, β2 blending.

        Local mode (layers 1-4):
          Simplified forward — local SSD only, no gate, no blend, no SWA-aug.
          This is the simplified path for looped blocks where only the local
          SSD branch is active.

        Args:
            x: Input tensor [B, T, d_model].
            mask: Attention mask.
            doc: Unused (document isolation handled by SWA branch).

        Returns:
            Output tensor [B, T, d_model].
        """
        # Local mode: simplified forward for layers 1-4.
        if self.logo_mode == "local":
            h = x
            # Use the looped local mode for layers 1+
            local_mode = self.logo_looped_local_mode
            if local_mode == "ssd":
                local_out = self._local_ssd(h)
            else:
                local_out = self._swa_forward(x, mask, h)
            return x + local_out

        B, T, _ = x.shape

        # Pre-normalization (caller handles RMSNorm, pass x as-is).
        h = x

        # --- Global SSD branch ---
        # Returns (global_output, global_final_state).
        global_out, global_final_state = self._ssd_forward(h)

        # --- Local branch (layer 0 "full" mode) ---
        # Use the anchor local mode for layer 0.
        local_mode = self.logo_anchor_local_mode
        if local_mode == "ssd":
            # State resumption: pass global final state to local SSD.
            local_ssd_out = self._ssd_local_forward(h, global_final_state)
            local_out = local_ssd_out
        else:
            local_out = self._swa_forward(x, mask, h)

        # --- SISA-style: Global SSD → Local SWA KV augmentation ---
        # Disabled by default (Change 7: removed). Gate via config flag `enable_logo_kv_aug`.
        if getattr(self, 'logo_kv_aug', False):
            global_kv_k = self._logo_global_to_local_k_proj(global_out)  # [B, T, kvh*hd]
            global_kv_v = self._logo_global_to_local_v_proj(global_out)  # [B, T, kvh*hd]
            if local_mode == "ssd":
                local_swa_aug = self._swa_forward_with_global_kv(x, mask, h, global_kv_k, global_kv_v)
                local_out = 0.5 * local_ssd_out + 0.5 * local_swa_aug
            else:
                local_out = self._swa_forward_with_global_kv(x, mask, h, global_kv_k, global_kv_v)
        elif local_mode == "ssd":
            # SSD local only (no KV augmentation).
            local_out = local_ssd_out
        else:
            # SWA local only (no KV augmentation).
            local_out = self._swa_forward(x, mask, h)

        # ContextNorm: head-wise RMSNorm per branch (paper Eq. 9).
        # Disabled by default (Change 3: removed). Enable via config flag `enable_logo_ctx_norm`.
        if getattr(self, 'logo_ctx_norm', False):
            B, T, _ = local_out.shape
            n_heads = self.q_heads
            d_head = self.d_head
            head_dim = n_heads * d_head

            if self.d_model == head_dim:
                local_normed = local_out.view(B, T, n_heads, d_head)
                global_normed = global_out.view(B, T, n_heads, d_head)

                local_rms = local_normed.pow(2).mean(-1, keepdim=True).add(self._logo_ctx_norm_eps).rsqrt()
                local_normed = local_normed * local_rms * self._logo_ctx_norm_local[None, None, :, None]

                global_rms = global_normed.pow(2).mean(-1, keepdim=True).add(self._logo_ctx_norm_eps).rsqrt()
                global_normed = global_normed * global_rms * self._logo_ctx_norm_global[None, None, :, None]

                local_out = local_normed.view(B, T, head_dim)
                global_out = global_normed.view(B, T, head_dim)
            else:
                local_mean_gain = self._logo_ctx_norm_local.mean()
                global_mean_gain = self._logo_ctx_norm_global.mean()
                local_rms = local_out.pow(2).mean(-1, keepdim=True).add(self._logo_ctx_norm_eps).rsqrt()
                local_out = local_out * local_rms * local_mean_gain
                global_rms = global_out.pow(2).mean(-1, keepdim=True).add(self._logo_ctx_norm_eps).rsqrt()
                global_out = global_out * global_rms * global_mean_gain

        # --- Hymba-style: Per-channel β1, β2 blending ---
        # Disabled by default (Change 3: removed). Enable via config flag `enable_logo_hymba`.
        if getattr(self, 'logo_hymba', False):
            if self.d_model == self.q_heads * self.d_head:
                local_scaled = local_out.view(B, T, n_heads, d_head) * self._logo_blend_beta1[None, None, :, :]
                global_scaled = global_out.view(B, T, n_heads, d_head) * self._logo_blend_beta2[None, None, :, :]
                local_scaled = local_scaled.view(B, T, head_dim)
                global_scaled = global_scaled.view(B, T, head_dim)
            else:
                local_beta = self._logo_blend_beta1.mean(dim=0)  # [d_head]
                global_beta = self._logo_blend_beta2.mean(dim=0)  # [d_head]
                repeat_factor = self.d_model // self.d_head
                local_beta = local_beta.repeat(repeat_factor)  # [d_model]
                global_beta = global_beta.repeat(repeat_factor)  # [d_model]
                local_scaled = local_out * local_beta[None, None, :]
                global_scaled = global_out * global_beta[None, None, :]
        else:
            # No Hymba blending (Change 3): pass through as-is.
            local_scaled = local_out
            global_scaled = global_out

        # --- Direct 50/50 blend (Change 8, 10) ---
        # No gate MLP, no ContextNorm, no Hymba blending.
        # Simple: out = 0.5 * global + 0.5 * local.
        # Gate MLP is disabled by default (Change 8). Enable via config flag `enable_logo_gate`.
        if getattr(self, 'logo_gate', False):
            gate_val = torch.sigmoid(self._logo_gate_mlp(h))  # [B, T, 1]
            out = (1.0 - gate_val) * local_scaled + gate_val * global_scaled
        else:
            # Direct 50/50 blend.
            out = 0.5 * global_scaled + 0.5 * local_scaled

        # Residual.
        return x + out

    def step(
        self,
        h: torch.Tensor,
        **cache,
    ) -> tuple:
        """Single-token recurrent decode step for LoGoAttention.

        Handles both SWA (KV cache) and SSD (SSM state) branches.

        Args:
            h: Normalized input [B, 1, d_model].
            **cache: KV cache (for SWA) and/or SSM states (for SSD).

        Returns:
            Tuple of (output, new_cache_dict).
            For LoGo: (global_out, new_global_state, local_out, new_local_state)
            where local_out may be None if SWA branch.
        """
        B = h.shape[0]

        # Determine branch types based on logo_mode (layer0 vs looped).
        if self.logo_mode == "local":
            anchor_local_mode = None  # not used in local mode
            local_mode = self.logo_looped_local_mode
        else:
            anchor_local_mode = self.logo_anchor_local_mode
            local_mode = self.logo_anchor_local_mode

        is_local_swa = local_mode == "swa"
        is_local_ssd = local_mode == "ssd"

        # --- Global SSD branch ---
        global_state = cache.get("global_state")
        if global_state is not None:
            global_out, new_global_state = self.ssd_global.step(h, global_state)
        else:
            # First step: run parallel forward to init state
            global_out, new_global_state = self.ssd_global.step(h, self.ssd_global.reset_state(B, h.device))

        # --- Local branch ---
        local_out = None
        new_local_state = None

        if is_local_swa:
            # SWA: cache KV pairs
            local_q = self.local_wq(h)  # [B, 1, d_model]
            local_k = self.local_wk(h)  # [B, 1, kv_heads*d_head]
            local_v = self.local_wv(h)  # [B, 1, kv_heads*d_head]

            # Get cached KV
            cached_k = cache.get("local_k")
            cached_v = cache.get("local_v")

            if cached_k is not None and cached_v is not None:
                # Append to cache
                k_cat = torch.cat([cached_k, local_k], dim=1)
                v_cat = torch.cat([cached_v, local_v], dim=1)
            else:
                k_cat = local_k
                v_cat = local_v

            # Apply RoPE
            local_q_rope, _ = self._rope_plain(
                local_q.view(B, 1, self.q_heads, self.d_head).transpose(1, 2),
                None,
                torch.tensor([0], device=h.device, dtype=torch.float32),
                10000.0,
            )
            local_q_rope = local_q_rope.transpose(1, 2).view(B, 1, self.q_heads * self.d_head)

            # Attention over cached + new
            k_rope, _ = self._rope_plain(
                k_cat.view(B, k_cat.shape[1], self.kv_heads, self.d_head).transpose(1, 2),
                None,
                torch.arange(k_cat.shape[1], device=h.device, dtype=torch.float32),
                10000.0,
            )
            k_rope = k_rope.transpose(1, 2).view(B, k_cat.shape[1], self.kv_heads * self.d_head)

            # Simple attention (causal over all cached tokens)
            scale = self.d_head**-0.5
            attn_scores = torch.matmul(local_q_rope, k_rope.transpose(1, 2)) * scale
            T_k = k_cat.shape[1]
            causal_mask = torch.tril(torch.ones(T_k, T_k, device=h.device, dtype=torch.bool))
            attn_scores = attn_scores.masked_fill(~causal_mask[None, None, :, :], float("-inf"))
            attn_weights = torch.softmax(attn_scores, dim=-1)
            local_out = torch.matmul(attn_weights, v_cat)

            new_local_state = {"local_k": k_cat, "local_v": v_cat}

        elif is_local_ssd:
            # SSD local branch
            local_state = cache.get("local_state")
            if local_state is not None:
                local_out, new_local_state = self._local_ssd.step(h, local_state)
            else:
                local_out, new_local_state = self._local_ssd.step(h, self._local_ssd.reset_state(B, h.device))

        return global_out, new_global_state, local_out, new_local_state
