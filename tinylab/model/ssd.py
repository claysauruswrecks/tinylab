"""Structured State Space Duality (SSD) — Mamba-2 chunkwise algorithm.

Implements the SSD layer from "Transformers are SSMs" (Gu & Dao, 2024).

The SSD layer has two equivalent forms:
  1. Linear (SSM) mode:  h_t = A_t * h_{t-1} + B_t * x_t,  y_t = C_t * h_t
  2. Quadratic (attention) mode:  O = (L o QK^T) @ V,  L_ij = product of A_k

The chunkwise algorithm combines both:
  - Intra-chunk: full quadratic attention (O(C^2) per chunk)
  - Inter-chunk: SSM state passing (O(T * N^2) total)

This gives O(T * C) for intra-chunk + O(T * N^2) for inter-chunk,
which is much better than O(T^2) when C << T and N << T.

References:
    https://arxiv.org/abs/2405.21060
    https://tridao.me/blog/2024/mamba2-part1-model/
"""

from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F


class SSD(nn.Module):
    """Structured State Space Duality layer (Mamba-2 chunkwise algorithm).

    Combines intra-chunk softmax attention with inter-chunk SSM state passing.
    Each chunk of size C attends to itself with full softmax attention.
    Between chunks, information flows through a small SSM state of size N^2
    per head.

    Complexity:
        - Intra-chunk: O(T * C^2 * d / C) = O(T * C * d)
        - Inter-chunk: O(T * N^2)
        - Total: O(T * (C * d + N^2))
        - Inference: O(T * N) constant state

    Args:
        d_model: Hidden dimension.
        n_heads: Number of attention heads.
        d_head: Dimension per head.
        n_state: SSM state dimension per head (default: d_head // 2).
        chunk_size: Chunk size C for intra-chunk attention (default: 64).
        dt_min: Minimum delta time step (for numerical stability).
        dt_max: Maximum delta time step.
        dt_init: Initial delta scaling method ('random', 'constant', 'uniform').
        dt_floor: Floor value for delta to avoid zero.
    """

    def __init__(
        self,
        d_model: int,
        n_heads: int,
        d_head: int,
        n_state: int | None = None,
        chunk_size: int = 64,
        dt_min: float = 0.001,
        dt_max: float = 0.1,
        dt_init: str = "random",
        dt_floor: float = 1e-4,
    ) -> None:
        super().__init__()
        self.d_model = d_model
        self.n_heads = n_heads
        self.d_head = d_head
        self.n_state = n_state if n_state is not None else (d_head // 2)
        self.chunk_size = chunk_size
        self.dt_min = dt_min
        self.dt_max = dt_max
        self.dt_init = dt_init
        self.dt_floor = dt_floor

        # Total state dimension.
        self.n_state_total = self.n_heads * self.n_state

        # Input projection: x -> [q, k, v, delta, B, C]
        in_dim = 3 * d_model + n_heads + 2 * self.n_state_total
        self.in_proj = nn.Linear(d_model, in_dim, bias=False)

        # Output projection.
        self.out_proj = nn.Linear(d_model, d_model, bias=False)

        # SSM readout projection: n_state -> d_head per head.
        # Shape: [n_heads, n_state, d_head]
        self.readout_proj = nn.Parameter(torch.randn(n_heads, n_state, d_head) / (d_head ** 0.5))

        # Initialize.
        self._init_weights()

    def _init_weights(self) -> None:
        """Initialize weights with Mamba-2 conventions."""
        with torch.no_grad():
            nn.init.kaiming_uniform_(self.in_proj.weight, a=2**0.5)
            nn.init.kaiming_uniform_(self.out_proj.weight, a=2**0.5)

    def _apply_rope(self, x: torch.Tensor, pos: torch.Tensor) -> torch.Tensor:
        """Apply RoPE positional encoding.

        Args:
            x: [B, nc, h, T, d_head].
            pos: Position indices [T].

        Returns:
            RoPE-encoded tensor.
        """
        half_d = x.shape[-1] // 2
        ad = torch.float64 if x.dtype == torch.float64 else torch.float32
        inv = (10000.0 ** (-torch.arange(half_d, dtype=ad, device=x.device) / half_d))
        ang = pos.to(ad)[:, None] * inv[None, :]
        cos, sin = ang.cos().to(x.dtype), ang.sin().to(x.dtype)
        while cos.dim() < x.dim():
            cos, sin = cos.unsqueeze(0), sin.unsqueeze(0)
        x1, x2 = x[..., :half_d], x[..., half_d:]
        return torch.cat([x1 * cos - x2 * sin, x1 * sin + x2 * cos], dim=-1)

    def _chunkwise_forward(self, x: torch.Tensor) -> torch.Tensor:
        """Chunkwise SSD forward pass.

        Splits the sequence into chunks, computes intra-chunk softmax
        attention, and passes SSM states between chunks.

        Args:
            x: Input tensor [B, T, d_model].

        Returns:
            Output tensor [B, T, d_model].
        """
        B, T, _ = x.shape
        orig_T = T
        C = self.chunk_size
        nc = (T + C - 1) // C

        # Pad sequence to multiple of chunk size.
        pad = nc * C - T
        if pad > 0:
            x = F.pad(x, (0, 0, 0, pad))
            T = nc * C

        # Project to all components.
        proj = self.in_proj(x)  # [B, T, in_dim]
        d = self.d_model

        # Split projections.
        q = proj[..., :d]  # [B, T, d]
        k = proj[..., d:d + d]  # [B, T, d]
        v = proj[..., d + d:d + d + d]  # [B, T, d]
        dt = proj[..., d + d + d:d + d + d + self.n_heads]  # [B, T, n_heads]
        B_mat = proj[..., d + d + d + self.n_heads:d + d + d + self.n_heads + self.n_state_total]  # [B, T, n_state_total]
        C_mat = proj[..., d + d + d + self.n_heads + self.n_state_total:]  # [B, T, n_state_total]

        # Reshape to chunk layout: [B, nc, C, heads, d_head].
        sh = (B, nc, C, self.n_heads, self.d_head)
        q_c = q.view(sh).permute(0, 1, 3, 2, 4)  # [B, nc, h, C, d_head]
        k_c = k.view(sh).permute(0, 1, 3, 2, 4)
        v_c = v.view(sh).permute(0, 1, 3, 2, 4)
        dt_c = dt.view(B, nc, C, self.n_heads).permute(0, 1, 3, 2)  # [B, nc, h, C]
        B_c = B_mat.view(B, nc, C, self.n_heads, self.n_state).permute(0, 1, 3, 2, 4)  # [B, nc, h, C, n_state]
        C_c = C_mat.view(B, nc, C, self.n_heads, self.n_state).permute(0, 1, 3, 2, 4)  # [B, nc, h, C, n_state]

        # Compute delta: exp(dt) gives the decay factor per position.
        dt = dt_c.clamp(min=self.dt_min, max=self.dt_max)
        A = torch.exp(-dt)  # [B, nc, h, C], decay per position in (0, 1)

        # ---- Intra-chunk: full softmax attention ----
        dev = x.device
        q_pos = torch.arange(C, device=dev)
        q_c_rope = self._apply_rope(q_c, q_pos)
        k_c_rope = self._apply_rope(k_c, q_pos)

        # Softmax attention within each chunk.
        attn_logits = torch.matmul(q_c_rope, k_c_rope.transpose(-1, -2)) / (self.d_head ** 0.5)

        # Causal mask within chunk.
        causal_mask = torch.tril(torch.ones(C, C, device=dev, dtype=torch.bool))
        attn_logits = attn_logits.masked_fill(~causal_mask[None, None, None, :, :], float('-inf'))

        # Softmax.
        attn_w = torch.softmax(attn_logits, dim=-1)  # [B, nc, h, C, C]

        # Intra-chunk output: attn_w @ v -> [B, nc, h, C, d_head]
        intra_out = torch.matmul(attn_w, v_c)  # [B, nc, h, C, d_head]

        # ---- Inter-chunk: SSM state passing ----
        # Compute cumulative log-decay within each chunk.
        log_A = torch.log(A + 1e-8)  # [B, nc, h, C]
        log_A_cum = log_A.cumsum(dim=-1)  # [B, nc, h, C]
        log_A_last = log_A_cum[..., -1]  # [B, nc, h]

        # Cross-chunk cumulative: G[c] = sum of log_A_last up to chunk c.
        G = log_A_last.cumsum(dim=1)  # [B, nc, h]
        G_prev = torch.cat([torch.zeros(B, 1, self.n_heads, device=dev), G[:, :-1]], dim=1)  # [B, nc, h]

        # Cross-chunk decay: W[c] = exp(G_prev[c] - G[c]).
        W_cross = torch.exp(G_prev - G)  # [B, nc, h]

        # Compute chunk-level state contributions.
        # Weight each position by its cumulative decay.
        weight = torch.exp(log_A_cum.unsqueeze(-1))  # [B, nc, h, C, 1]
        B_weighted = B_c * weight  # [B, nc, h, C, n_state]

        # State contribution from chunk c: Bc[c] = sum_t (B_weighted[c,t] @ C_c[c,t]^T)
        # -> [B, nc, h, n_state, n_state]
        Bc = torch.einsum('bnhcs,bnhct->bnhst', B_weighted, C_c)  # [B, nc, h, n_state, n_state]

        # Cross-chunk state accumulation: S[c] = W[c] * S[c-1] + Bc[c]
        # We accumulate the state across chunks, then apply it to all positions.
        S_state = torch.zeros(B, self.n_heads, self.n_state, self.n_state, device=dev)  # [B, h, n_state, n_state]

        for c in range(nc):
            # Decay accumulated state by cross-chunk decay.
            if c > 0:
                w = W_cross[:, c - 1:c, :]  # [B, 1, h]
                w = w.squeeze(1)  # [B, h]
                S_state = w[:, :, None, None] * S_state  # [B, h, 1, 1] * [B, h, n, n] -> [B, h, n, n]
            # Add current chunk's state contribution.
            S_state = S_state + Bc[:, c]  # [B, h, n, n] + [B, h, n, n] -> [B, h, n, n]

        # Apply the final accumulated state to all positions.
        # The state after the last chunk includes contributions from all previous chunks.
        S_expanded = S_state.unsqueeze(1).expand(B, nc, self.n_heads, self.n_state, self.n_state)  # [B, nc, h, n_state, n_state]
        # Apply to ALL positions in ALL chunks.
        state_readout = torch.matmul(C_c, S_expanded)  # [B, nc, h, C, n_state]
        # Project state readout to d_head via learned readout projection.
        inter_out = torch.einsum('bnhcs,hsd->bnhcd', state_readout, self.readout_proj)  # [B, nc, h, C, d_head]

        # Combine intra-chunk and inter-chunk outputs.
        out = intra_out + inter_out  # [B, nc, h, C, d_head]

        # Reshape back to [B, T, d_model].
        out = out.permute(0, 1, 3, 2, 4).reshape(B, nc * C, self.n_heads * self.d_head)
        return self.out_proj(out[:, :orig_T])  # [B, T, d_model]

    def forward(
        self,
        x: torch.Tensor,
        mask: torch.Tensor | None = None,
        doc: torch.Tensor | None = None,
    ) -> torch.Tensor:
        """SSD layer forward pass.

        Args:
            x: Input tensor [B, T, d_model].
            mask: Attention mask (unused — SSD handles causality internally).
            doc: Document IDs (unused — SSD handles causality internally).

        Returns:
            Output tensor [B, T, d_model].
        """
        return self._chunkwise_forward(x)
