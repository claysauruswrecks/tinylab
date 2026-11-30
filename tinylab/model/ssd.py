"""Structured State Space Duality (SSD) — Mamba-2 chunkwise algorithm.

Implements the SSD layer from "Transformers are SSMs" (Gu & Dao, 2024).

The chunkwise algorithm combines both (Paper Section 6, Listing 1):
  Step 1  Diagonal blocks (intra-chunk):  Y_diag = einsum(C, B, L, X)
          where L = exp(segsum(A)) is the linear attention kernel.
  Step 2  Right factors (inputs -> chunk state):
          states = einsum(B, decay_states, X)
  Step 3  Center factors (chunk state -> chunk state):
          new_states = einsum(decay_chunk, states)  via scalar scan
  Step 4  Left factors (chunk state -> outputs):
          Y_off = einsum(C, states, state_decay_out)

  Output: Y = Y_diag + Y_off

This gives O(T * C * d) for intra-chunk + O(T * N^2) for inter-chunk,
which is much better than O(T^2) when C << T and N << T.

References:
    https://arxiv.org/abs/2405.21060
    https://tridao.me/blog/2024/mamba2-part1-model/
"""

from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F

from ..config import ModelConfig
from .rope import rope


class SSD(nn.Module):
    """Structured State Space Duality layer (Mamba-2 chunkwise algorithm).

    Combines intra-chunk softmax attention with inter-chunk SSM state passing.
    Each chunk of size C attends to itself with softmax attention.
    Between chunks, information flows through a small SSM state of size N
    per head.

    Complexity:
        - Intra-chunk: O(T * C * d)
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
        c: ModelConfig for rope_base (plain RoPE on QK intra-chunk only).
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
        c: ModelConfig | None = None,
    ) -> None:
        super().__init__()
        self.d_model = d_model
        self.n_heads = n_heads
        self.d_head = d_head
        self.n_state = n_state if n_state is not None else (d_head // 2)
        self.chunk_size = chunk_size
        self.dt_min = dt_min
        self.dt_max = dt_max
        self._c = c

        # Total state dimension.
        self.n_state_total = self.n_heads * self.n_state

        # Input projection: x -> [q, k, v, delta, B, C]
        # Q/K/V project to head-dim, not d_model, so d_model can differ from n_heads*d_head.
        q_dim = n_heads * d_head
        kv_dim = n_heads * d_head  # SSD uses same heads for K/V as Q (GQA not needed for SSD)
        in_dim = q_dim + kv_dim + kv_dim + n_heads + 2 * self.n_state_total
        self.in_proj = nn.Linear(d_model, in_dim, bias=False)

        # Output projection.
        self.out_proj = nn.Linear(d_model, d_model, bias=False)
        # When n_heads*d_head != d_model, we need a mixer projection.
        head_dim_total = n_heads * d_head
        if head_dim_total != d_model:
            self._out_mixer = nn.Linear(head_dim_total, d_model, bias=False)
            with torch.no_grad():
                nn.init.kaiming_uniform_(self._out_mixer.weight, a=2**0.5)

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

    def _chunkwise_forward(self, x: torch.Tensor) -> torch.Tensor:
        """Chunkwise SSD forward pass (Mamba-2 paper Section 6, Listing 1).

        Four steps:
          1. Diagonal blocks: intra-chunk softmax attention (Y_diag)
          2. Right factors: per-chunk state from inputs (states)
          3. Center factors: scalar scan across chunks (new_states)
          4. Left factors: state -> output per chunk (Y_off)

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

        # Project to all components: [B, T, d] -> [B, T, in_dim].
        proj = self.in_proj(x)  # [B, T, in_dim]
        d = self.d_model
        n_heads = self.n_heads
        d_head = self.d_head
        n_state = self.n_state
        n_state_total = n_heads * n_state

        # Split projections.
        q_dim = n_heads * d_head
        kv_dim = n_heads * d_head
        q = proj[..., :q_dim]  # [B, T, q_dim]
        k = proj[..., q_dim:q_dim + kv_dim]  # [B, T, kv_dim]
        v = proj[..., q_dim + kv_dim:q_dim + kv_dim + kv_dim]  # [B, T, kv_dim]
        dt = proj[..., q_dim + kv_dim + kv_dim:q_dim + kv_dim + kv_dim + n_heads]  # [B, T, n_heads]
        B_mat = proj[..., q_dim + kv_dim + kv_dim + n_heads:q_dim + kv_dim + kv_dim + n_heads + n_state_total]  # [B, T, n_state_total]
        C_mat = proj[..., q_dim + kv_dim + kv_dim + n_heads + n_state_total:]  # [B, T, n_state_total]

        # Reshape to chunk layout: [B, nc, C, heads, d_head].
        sh = (B, nc, C, n_heads, d_head)
        q_c = q.view(sh).permute(0, 1, 3, 2, 4)  # [B, nc, h, C, d_head]
        k_c = k.view(sh).permute(0, 1, 3, 2, 4)
        v_c = v.view(sh).permute(0, 1, 3, 2, 4)
        dt_c = dt.view(B, nc, C, n_heads).permute(0, 1, 3, 2)  # [B, nc, h, C]
        B_c = B_mat.view(B, nc, C, n_heads, n_state).permute(0, 1, 3, 2, 4)  # [B, nc, h, C, n_state]
        C_c = C_mat.view(B, nc, C, n_heads, n_state).permute(0, 1, 3, 2, 4)  # [B, nc, h, C, n_state]

        # Compute delta: clamp then exp gives decay A in (0, 1).
        dt = dt_c.clamp(min=self.dt_min, max=self.dt_max)
        A = torch.exp(-dt)  # [B, nc, h, C], decay per position in (0, 1)

        # Cumulative log-decay within each chunk.
        log_A = torch.log(A + 1e-8)  # [B, nc, h, C]
        log_A_cum = log_A.cumsum(dim=-1)  # [B, nc, h, C]

        dev = x.device

        # =========================================================
        # Step 1: Diagonal blocks — intra-chunk softmax attention
        # =========================================================
        rope_base = 10000.0
        if self._c is not None:
            rope_base = getattr(self._c, "rope_base", 10000.0)
        q_c_rope = rope(q_c, torch.arange(C, device=dev), rope_base)
        k_c_rope = rope(k_c, torch.arange(C, device=dev), rope_base)

        attn_logits = torch.matmul(q_c_rope, k_c_rope.transpose(-1, -2)) / (d_head ** 0.5)
        causal_mask = torch.tril(torch.ones(C, C, device=dev, dtype=torch.bool))
        attn_logits = attn_logits.masked_fill(~causal_mask[None, None, None, :, :], float('-inf'))
        attn_w = torch.softmax(attn_logits, dim=-1)  # [B, nc, h, C, C]
        intra_out = torch.matmul(attn_w, v_c)  # [B, nc, h, C, d_head]

        # =========================================================
        # Step 2: Right factors — per-chunk state from inputs
        # =========================================================
        # decay[t] = exp(log_A_cum[t_end] - log_A_cum[t]) for each position t in chunk
        # log_A_cum: [B, nc, h, C]
        # log_A_cum[..., -1:] -> [B, nc, h, 1] (last position in each chunk)
        # Broadcasting: [B, nc, h, 1] - [B, nc, h, C] -> [B, nc, h, C]
        decay_per_pos = torch.exp(log_A_cum[..., -1:] - log_A_cum)  # [B, nc, h, C]

        # states[c] = sum_t B[c,t] * v[c,t] * decay[t]
        # B_c: [B, nc, h, C, n_state], v_c: [B, nc, h, C, d_head], decay: [B, nc, h, C]
        # Result: [B, nc, h, n_state, d_head] (sum over C)
        weighted_B = B_c * decay_per_pos.unsqueeze(-1)  # [B, nc, h, C, n_state]
        # weighted_B: [B, nc, h, C, n_state] -> b,n,h,c,s
        # v_c: [B, nc, h, C, d_head] -> b,n,h,c,d
        # Output: [B, nc, h, n_state, d_head] -> b,n,h,s,d (sum over c)
        states = torch.einsum('bnhcs,bnhcd->bnhsd', weighted_B, v_c)

        # =========================================================
        # Step 3: Center factors — scalar SSM scan across chunks
        # =========================================================
        # Cross-chunk decay: W[c] = exp(sum of log_A_last up to chunk c)
        log_A_last = log_A_cum[..., -1]  # [B, nc, h]
        G = log_A_last.cumsum(dim=1)  # [B, nc, h]
        G_prev = torch.cat([torch.zeros(B, 1, n_heads, device=dev), G[:, :-1]], dim=1)  # [B, nc, h]
        W_cross = torch.exp(G - G_prev)  # [B, nc, h]

        # Accumulate states across chunks (vectorized).
        #
        # Recurrence: S[c] = W[c-1] * S[c-1] + states[c]
        # where W[c] = exp(G[c] - G[c-1]) is the per-chunk decay.
        #
        # Closed form: S[c] = P[c] * cumsum_{k=0}^{c}(states[k] / P[k])
        # where P[c] = prod_{j=0}^{c-1} W[j] = exp(G[c-1]).
        # This replaces the Python for loop with torch.cumsum (Mamba2 blog, Feb 2026).
        #
        # G_prev: [B, nc, h] — G shifted by 1 (zeros at c=0).
        # P[c] = exp(G_prev[c]): accumulated decay up to chunk c.
        #
        # Note: the original loop returns a SINGLE accumulated state (final S_state
        # after all chunks), which is then broadcast to all chunks in step 4.
        # We compute per-chunk S_state but extract only the final state to match.

        # P[c] = exp(G_prev[c]) for all c (P[0] = exp(0) = 1).
        P = torch.exp(G_prev)  # [B, nc, h]

        # S[c] = P[c] * cumsum_{k=0}^{c}(states[k] / P[k])
        # Expand P for broadcasting: [B, nc, h, 1, 1]
        P_exp = P.unsqueeze(-1).unsqueeze(-1)  # [B, nc, h, 1, 1]
        inv_P_exp = (1.0 / P).unsqueeze(-1).unsqueeze(-1)  # [B, nc, h, 1, 1]

        # states / P: [B, nc, h, n_state, d_head]
        weighted = inv_P_exp * states
        # Cumulative sum over chunks (dim=1).
        cumsum_weighted = torch.cumsum(weighted, dim=1)
        # S[c] = P[c] * cumsum_weighted[c]
        S_state = P_exp * cumsum_weighted  # [B, nc, h, n_state, d_head]

        # Extract final accumulated state (matches original loop's single output).
        # The original loop returns S_state after all chunks, which is then
        # broadcast to all chunks in step 4.
        S_state = S_state[:, -1]  # [B, h, n_state, d_head]

        # =========================================================
        # Step 4: Left factors — state -> output per chunk
        # =========================================================
        # state_decay_out[c, t] = exp(log_A_cum[c, t])  [B, nc, h, C]
        state_decay_out = torch.exp(log_A_cum)  # [B, nc, h, C]

        # Expand accumulated state to all chunks.
        S_expanded = S_state.unsqueeze(1).expand(B, nc, n_heads, n_state, d_head)  # [B, nc, h, n_state, d_head]

        # Y_off[c, t] = sum_n C[c, t, n] * S[n] * state_decay_out[c, t]
        # C_c: [B, nc, h, C, n_state], S_expanded: [B, nc, h, n_state, d_head],
        #       state_decay_out: [B, nc, h, C]
        # Result: [B, nc, h, C, d_head]
        weighted_C = C_c * state_decay_out.unsqueeze(-1)  # [B, nc, h, C, n_state]
        # weighted_C: [B, nc, h, C, n_state] -> b,n,h,c,s
        # S_expanded: [B, nc, h, n_state, d_head] -> b,n,h,s,d
        # Output: [B, nc, h, C, d_head] -> b,n,h,c,d (sum over s)
        inter_out = torch.einsum('bnhcs,bnhsd->bnhcd', weighted_C, S_expanded)

        # =========================================================
        # Combine and reshape
        # =========================================================
        out = intra_out + inter_out  # [B, nc, h, C, d_head]

        # Reshape back to [B, T, d_model].
        out = out.permute(0, 1, 3, 2, 4).reshape(B, nc * C, n_heads * d_head)
        # Output projection: [B, T, n_heads*d_head] -> [B, T, d_model].
        head_dim_total = n_heads * d_head
        if head_dim_total != self.d_model:
            out = self._out_mixer(out[:, :orig_T])
        else:
            out = self.out_proj(out[:, :orig_T])
        return out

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
