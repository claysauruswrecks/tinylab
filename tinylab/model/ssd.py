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
    https://github.com/state-spaces/mamba/blob/main/mamba_ssm/modules/ssd_minimal.py
"""

from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F

from ..config import ModelConfig
from .rope import rope
from .mlp import RMSNorm


def segsum(x: torch.Tensor) -> torch.Tensor:
    """More stable segment sum calculation (no subtractions).

    Uses einops.repeat semantics: repeat(x, "... d -> ... d e", e=T)
    to expand the last dim, then cumsum along dim=-2.

    Args:
        x: Input tensor [..., T] where T is the segment length.

    Returns:
        Segment sum tensor [..., T, T] where result[i, j] = sum(x[i, :j])
        for j <= i, and -inf for j > i (lower triangular including diag).
    """
    T = x.size(-1)
    # repeat(x, "... d -> ... d e", e=T) — expand last dim
    x = x.unsqueeze(-1).expand(*x.shape, T)  # [..., T, T]
    mask = torch.tril(torch.ones(T, T, device=x.device, dtype=torch.bool), diagonal=-1)
    x = x.masked_fill(~mask, 0)
    x_segsum = torch.cumsum(x, dim=-2)
    mask = torch.tril(torch.ones(T, T, device=x.device, dtype=torch.bool), diagonal=0)
    x_segsum = x_segsum.masked_fill(~mask, -torch.inf)
    return x_segsum


class SSD(nn.Module):
    """Structured State Space Duality layer (Mamba-2 chunkwise algorithm).

    Combines intra-chunk softmax attention with inter-chunk SSM state passing.
    Each chunk of size C attends to itself with softmax attention.
    Between chunks, information flows through a small SSM state of size N
    per head.

    Modes:
      - "parallel" (default): full chunkwise forward, O(T) for T tokens.
      - "recurrent": single-token decode via _step, O(1) per token.

    Complexity:
        - Intra-chunk: O(T * C * d)
        - Inter-chunk: O(T * N^2)
        - Total: O(T * (C * d + N^2))
        - Inference (recurrent): O(T * N) constant state

    Args:
        d_model: Hidden dimension.
        n_heads: Number of attention heads.
        d_head: Dimension per head.
        n_state: SSM state dimension per head (default: d_head // 2).
        chunk_size: Chunk size C for intra-chunk attention (default: 64).
        dt_min: Minimum delta time step (for numerical stability).
        dt_max: Maximum delta time step.
        c: ModelConfig for rope_base (plain RoPE on QK intra-chunk only).
        mode: "parallel" or "recurrent". In recurrent mode, use step()
              for autoregressive decoding with cached state.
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
        mode: str = "parallel",  # "parallel" | "recurrent"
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
        self.mode = mode

        # Total state dimension.
        self.n_state_total = self.n_heads * self.n_state

        # MIMO: expand B from [n_state] to [n_state * R] for matrix-multiply state updates.
        # R=1 = SISO (default); R>1 = MIMO enabled. Must come before in_dim computation.
        self.mimo_rank = 1  # default SISO
        if self._c is not None:
            rank = getattr(self._c, "mamba3_mimo_rank", 1)
            if rank > 1:
                self.mimo_rank = rank
        if self.mimo_rank > 1:
            self.mimo_B_expand = nn.Parameter(
                torch.randn(self.n_heads, self.n_state, self.n_state * self.mimo_rank) * 0.02
            )
        else:
            self.mimo_B_expand = None

        # Input projection: x -> [q, k, v, delta, B, C]
        # Q/K/V project to head-dim, not d_model, so d_model can differ from n_heads*d_head.
        q_dim = n_heads * d_head
        kv_dim = n_heads * d_head  # SSD uses same heads for K/V as Q (GQA not needed for SSD)
        # MIMO: B projection is expanded by rank R, so B size = n_state_total * R
        mimo_B_size = self.n_state_total * self.mimo_rank if self.mimo_rank > 1 else self.n_state_total
        in_dim = q_dim + kv_dim + kv_dim + n_heads + mimo_B_size + self.n_state_total
        self.in_proj = nn.Linear(d_model, in_dim, bias=False)

        # Output projection: always use out_proj with head_dim_total input.
        head_dim_total = n_heads * d_head
        self.out_proj = nn.Linear(head_dim_total, d_model, bias=False)
        # readout_proj is an alias for out_proj (compatibility with LoGoAttention).
        self.readout_proj = self.out_proj

        # Initialize.
        # Mamba-3: log of continuous A for trapezoidal discretization.
        # A_continuous = -1.0 so that A_discrete = exp(dt * A_continuous) = exp(-dt).
        self.register_buffer("log_A_continuous", torch.full((self.n_heads,), -1.0))
        # Mamba-3 BC normalization: RMSNorm after B and C projections.
        # Mirrors QKNorm in modern Transformers. Stabilizes large-scale runs.
        self.bc_norm = self._c is not None and getattr(self._c, "mamba3_bc_norm", False)
        if self.bc_norm:
            # When MIMO is enabled, B has n_state*R channels per head.
            b_norm_dim = self.n_heads * self.n_state * self.mimo_rank if self.mimo_rank > 1 else self.n_state_total
            self.ssd_B_norm = RMSNorm(b_norm_dim, eps=1e-5)
            self.ssd_C_norm = RMSNorm(self.n_state_total, eps=1e-5)
        self._init_weights()

    def _init_weights(self) -> None:
        """Initialize weights with Mamba-2 conventions."""
        with torch.no_grad():
            nn.init.kaiming_uniform_(self.in_proj.weight, a=2**0.5)
            nn.init.kaiming_uniform_(self.out_proj.weight, a=2**0.5)

    def _trapezoidal_gamma(self, dt_c: torch.Tensor) -> torch.Tensor:
        """Exponential-trapezoidal gamma for implicit size-2 convolution.

        gamma = lam * dt_c where lam = 0.5 (midpoint interpolation).
        More expressive than exponential-Euler (Mamba-1/2).

        Args:
            dt_c: Delta values, clamped and in linear space. Shape [B, nc, h, C] or [B, h, C].

        Returns:
            gamma weights of the same shape as dt_c.
        """
        lam = 0.5  # midpoint interpolation factor
        return lam * dt_c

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
        # MIMO: B projection is expanded by rank R
        mimo_B_size = n_state_total * self.mimo_rank if self.mimo_rank > 1 else n_state_total
        B_mat = proj[..., q_dim + kv_dim + kv_dim + n_heads:q_dim + kv_dim + kv_dim + n_heads + mimo_B_size]  # [B, T, n_state_total*R]
        C_mat = proj[..., q_dim + kv_dim + kv_dim + n_heads + mimo_B_size:]  # [B, T, n_state_total]

        # Reshape to chunk layout: [B, nc, C, heads, d_head].
        sh = (B, nc, C, n_heads, d_head)
        q_c = q.view(sh).permute(0, 1, 3, 2, 4)  # [B, nc, h, C, d_head]
        k_c = k.view(sh).permute(0, 1, 3, 2, 4)
        v_c = v.view(sh).permute(0, 1, 3, 2, 4)
        dt_c = dt.view(B, nc, C, n_heads).permute(0, 1, 3, 2)  # [B, nc, h, C]
        B_c = B_mat.view(B, nc, C, n_heads, self.mimo_rank * n_state).permute(0, 1, 3, 2, 4)  # [B, nc, h, C, n_state*R]
        C_c = C_mat.view(B, nc, C, n_heads, n_state).permute(0, 1, 3, 2, 4)  # [B, nc, h, C, n_state]
        # Mamba-3 BC normalization
        if self.bc_norm:
            b_dim = n_heads * self.mimo_rank * self.n_state if self.mimo_rank > 1 else self.n_state_total
            c_dim = n_heads * self.n_state
            B_c = B_c.reshape(B * nc * C, b_dim)
            B_c = self.ssd_B_norm(B_c)
            B_c = B_c.reshape(B, nc, n_heads, C, self.mimo_rank * self.n_state if self.mimo_rank > 1 else self.n_state)
            C_c = C_c.reshape(B * nc * C, c_dim)
            C_c = self.ssd_C_norm(C_c)
            C_c = C_c.reshape(B, nc, n_heads, C, self.n_state)

        # Compute delta: clamp then exp gives decay A in (0, 1).
        dt_c = dt_c.clamp(min=self.dt_min, max=self.dt_max)
        A = torch.exp(-dt_c)  # [B, nc, h, C], decay per position in (0, 1)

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
        # Fused RoPE: apply cos/sin directly to q_c and k_c to avoid
        # materializing separate rope tensors and reduce backward memory.
        half = d_head // 2
        # Pre-compute RoPE cos/sin for positions [0, C) — shape [C, d_head//2]
        pos = torch.arange(C, device=dev)
        ad = torch.float32  # matches rope.py behavior for non-fp64
        inv = rope_base ** (-torch.arange(half, dtype=ad, device=dev) / half)
        ang = pos.to(ad)[:, None] * inv[None, :]
        cos = ang.cos().to(q_c.dtype)  # [C, half]
        sin = ang.sin().to(q_c.dtype)  # [C, half]
        # Broadcast to [B, nc, h, C, half]
        cos = cos[None, None, None, :, :].expand(B, nc, n_heads, C, half)
        sin = sin[None, None, None, :, :].expand(B, nc, n_heads, C, half)
        # Apply RoPE: [x1*cos - x2*sin, x1*sin + x2*cos] — non-in-place for autograd.
        q_c = torch.cat([
            q_c[..., :half] * cos - q_c[..., half:] * sin,
            q_c[..., :half] * sin + q_c[..., half:] * cos,
        ], dim=-1)
        k_c = torch.cat([
            k_c[..., :half] * cos - k_c[..., half:] * sin,
            k_c[..., :half] * sin + k_c[..., half:] * cos,
        ], dim=-1)

        attn_logits = torch.matmul(q_c, k_c.transpose(-1, -2)) / (d_head ** 0.5)
        causal_mask = torch.tril(torch.ones(C, C, device=dev, dtype=torch.bool))
        attn_logits = attn_logits.masked_fill(~causal_mask[None, None, None, :, :], float('-inf'))
        attn_logits = attn_logits.clone()
        attn_w = torch.softmax(attn_logits, dim=-1)  # [B, nc, h, C, C]
        intra_out = torch.matmul(attn_w, v_c)  # [B, nc, h, C, d_head]

        # =========================================================
        # Step 2: Right factors — per-chunk state from inputs
        # =========================================================
        # decay[t] = exp(log_A_cum[t_end] - log_A_cum[t]) for each position t in chunk
        decay_per_pos = torch.exp(log_A_cum[..., -1:] - log_A_cum)  # [B, nc, h, C]

        # states[c] = sum_t B[c,t] * v[c,t] * decay[t]
        weighted_B = B_c * decay_per_pos.unsqueeze(-1)  # [B, nc, h, C, n_state]
        # MIMO expansion: [B*nc, h, C, n_state*R] -> [B*nc, h, C, n_state]
        # Optimized: convert einsum to batched GEMM.
        # [B*nc*h, C, n_state*R] @ [B*nc*h, n_state*R, n_state] -> [B*nc*h, C, n_state]
        if self.mimo_B_expand is not None:
            Bh = weighted_B.reshape(B * nc * n_heads, C, self.mimo_rank * n_state)
            # B_expand: [h, n_state, n_state*R] -> [h, n_state*R, n_state]
            B_exp_T = self.mimo_B_expand.transpose(-1, -2)  # [h, n_state*R, n_state]
            B_exp_T = B_exp_T.unsqueeze(0).expand(B * nc, -1, -1, -1).reshape(B * nc * n_heads, self.mimo_rank * n_state, self.n_state)
            B_proj = torch.bmm(Bh, B_exp_T)  # [B*nc*h, C, n_state]
            weighted_B = B_proj.reshape(B, nc, n_heads, C, self.n_state)

        # Optimized as batched GEMM: 'bnhcs,bnhcd->bnhsd'
        # Reshape: [B*nc*h, C, n_state] @ [B*nc*h, d_head, C].T -> [B*nc*h, n_state, d_head]
        wb_flat = weighted_B.permute(0, 1, 2, 4, 3).reshape(B * nc * n_heads, n_state, C)
        vc_flat = v_c.permute(0, 1, 2, 4, 3).reshape(B * nc * n_heads, d_head, C)
        states = torch.bmm(wb_flat, vc_flat.transpose(-1, -2))  # [B*nc*h, n_state, d_head]
        states = states.reshape(B, nc, n_heads, n_state, d_head)
        # Mamba-3 trapezoidal: add implicit size-2 convolution on state-input.
        if self._c is not None and getattr(self._c, "mamba3_trapezoidal", False):
            gamma = self._trapezoidal_gamma(dt_c)  # [B, nc, h, C]
            gamma_weighted_B = weighted_B * gamma.unsqueeze(-1)
            gw_flat = gamma_weighted_B.permute(0, 1, 2, 4, 3).reshape(B * nc * n_heads, n_state, C)
            gamma_states = torch.bmm(gw_flat, vc_flat.transpose(-1, -2))  # [B*nc*h, n_state, d_head]
            gamma_states = gamma_states.reshape(B, nc, n_heads, n_state, d_head)
            states = states + gamma_states

        # =========================================================
        # Step 3: Center factors — stable inter-chunk SSM scan
        # =========================================================
        # Cross-chunk log-decay: last position of each chunk, cumsummed.
        # Reference rearranges A to [B, h, nc, C] so cumsum is [B, h, nc, C]
        # and A_cumsum[:, :, :, -1] is [B, h, nc].
        # Our log_A_cum is [B, nc, h, C] so we rearrange to [B, h, nc] first.
        log_A_last = log_A_cum.transpose(1, 2)[..., -1]  # [B, h, nc]
        log_A_last_padded = F.pad(log_A_last, (1, 0))  # [B, h, nc+1]

        # Stable inter-chunk decay matrix: [B, h, nc+1, nc+1]
        decay_chunk_log = segsum(log_A_last_padded)  # lower-triangular, -inf above diag
        decay_chunk = torch.exp(decay_chunk_log)  # [B, h, nc+1, nc+1]

        # Prepend initial state for zero_state = 0 (or from attribute for state resumption).
        if hasattr(self, "_initial_state") and self._initial_state is not None:
            # State resumption: use stored initial state (Mamba-3 pattern).
            # _initial_state shape: [B, 1, n_heads, n_state, d_head]
            zero_state = self._initial_state
        else:
            zero_state = torch.zeros(B, 1, n_heads, n_state, d_head, device=dev, dtype=x.dtype)
        states_padded = torch.cat([zero_state, states], dim=1)  # [B, nc+1, h, n_state, d_head]

        # Inter-chunk state accumulation: einsum 'bhzc,bchpn->bzhpn'
        # Optimized as batched GEMM for torch.compile fusion.
        # decay_chunk: [B, h, nc+1, nc+1]
        # states_padded: [B, nc+1, h, n_state, d_head] -> [B*h, nc+1, n_state*d_head]
        states_flat = states_padded.permute(0, 2, 1, 3, 4).reshape(B * n_heads, nc + 1, n_state * d_head)
        decay_flat = decay_chunk.reshape(B * n_heads, nc + 1, nc + 1)
        new_states_flat = torch.bmm(decay_flat, states_flat)  # [B*h, nc+1, n_state*d_head]
        new_states = new_states_flat.reshape(B, n_heads, nc + 1, n_state, d_head)

        # Extract per-chunk states (excluding the prepended zero) and final state.
        states_out = new_states[:, :, :-1].contiguous()  # [B, h, nc, n_state, d_head]
        self.final_state = new_states[:, :, -1]  # [B, h, n_state, d_head] — stored for state resumption

        # =========================================================
        # Step 4: Left factors — state -> output per chunk
        # =========================================================
        # state_decay_out[c, t] = exp(log_A_cum[c, t])  [B, nc, h, C]
        state_decay_out = torch.exp(log_A_cum)  # [B, nc, h, C]

        # Y_off[c, t] = sum_n C[c, t, n] * S[n] * state_decay_out[c, t]
        weighted_C = C_c * state_decay_out.unsqueeze(-1)  # [B, nc, h, C, n_state]

        # Optimized as batched GEMM: [B*nc*h, C, n_state] @ [B*nc*h, n_state, d_head]
        weighted_C_flat = weighted_C.permute(0, 1, 3, 2, 4).reshape(B * nc * n_heads, C, n_state)
        states_out_flat = states_out.permute(0, 1, 3, 4, 2).reshape(B * nc * n_heads, n_state, d_head)
        inter_out_flat = torch.bmm(weighted_C_flat, states_out_flat)  # [B*nc*h, C, d_head]
        inter_out = inter_out_flat.reshape(B, nc, n_heads, C, d_head)

        # =========================================================
        # Combine and reshape
        # =========================================================
        out = intra_out + inter_out  # [B, nc, h, C, d_head]

        # Reshape back to [B, T, d_model].
        out = out.permute(0, 1, 3, 2, 4).reshape(B, nc * C, n_heads * d_head)
        # Output projection: [B, T, head_dim_total] -> [B, T, d_model].
        out = self.out_proj(out[:, :orig_T])
        return out

    def _chunkwise_forward_step(
        self,
        x: torch.Tensor,
        state: torch.Tensor,
    ) -> tuple[torch.Tensor, torch.Tensor]:
        """Single-chunk SSD forward pass for recurrent decoding.

        Processes one token at a time by accumulating into the SSM state.
        This is the recurrent (O(1) per token) mode.

        Args:
            x: Input tensor [B, 1, d_model] — single token.
            state: Previous SSM state [B, n_heads, n_state, d_head].

        Returns:
            Output tensor [B, 1, d_model] and updated state.
        """
        B, T, _ = x.shape
        assert T == 1, f"recurrent mode expects single token, got T={T}"

        C = self.chunk_size
        dev = x.device

        # Pad single token to chunk size for intra-chunk processing.
        # First token: pad with zeros.
        x_padded = F.pad(x, (0, 0, 0, C - 1))  # [B, C, d_model]

        # Project to all components.
        proj = self.in_proj(x_padded)  # [B, C, in_dim]
        n_heads = self.n_heads
        d_head = self.d_head
        n_state = self.n_state
        n_state_total = n_heads * n_state

        q_dim = n_heads * d_head
        kv_dim = n_heads * d_head
        q = proj[..., :q_dim]  # [B, C, q_dim]
        k = proj[..., q_dim:q_dim + kv_dim]
        v = proj[..., q_dim + kv_dim:q_dim + kv_dim + kv_dim]
        dt = proj[..., q_dim + kv_dim + kv_dim:q_dim + kv_dim + kv_dim + n_heads]
        # MIMO: B projection is expanded by rank R
        mimo_B_size = n_state_total * self.mimo_rank if self.mimo_rank > 1 else n_state_total
        B_mat = proj[..., q_dim + kv_dim + kv_dim + n_heads:q_dim + kv_dim + kv_dim + n_heads + mimo_B_size]
        C_mat = proj[..., q_dim + kv_dim + kv_dim + n_heads + mimo_B_size:]

        # Reshape: [B, C, heads, d_head]
        q_c = q.view(B, C, n_heads, d_head).permute(0, 2, 1, 3)  # [B, h, C, d_head]
        k_c = k.view(B, C, n_heads, d_head).permute(0, 2, 1, 3)
        v_c = v.view(B, C, n_heads, d_head).permute(0, 2, 1, 3)
        dt_c = dt.view(B, C, n_heads).permute(0, 2, 1)  # [B, h, C]
        B_c = B_mat.view(B, C, n_heads, self.mimo_rank * n_state).permute(0, 2, 1, 3)  # [B, h, C, n_state*R]
        C_c = C_mat.view(B, C, n_heads, n_state).permute(0, 2, 1, 3)  # [B, h, C, n_state]
        # Mamba-3 BC normalization
        if self.bc_norm:
            b_dim = n_heads * self.mimo_rank * self.n_state if self.mimo_rank > 1 else self.n_state_total
            c_dim = n_heads * self.n_state
            B_c = B_c.reshape(B * C, b_dim)
            B_c = self.ssd_B_norm(B_c)
            B_c = B_c.reshape(B, C, n_heads, self.mimo_rank * self.n_state if self.mimo_rank > 1 else self.n_state).permute(0, 2, 1, 3)
            C_c = C_c.reshape(B * C, c_dim)
            C_c = self.ssd_C_norm(C_c)
            C_c = C_c.reshape(B, C, n_heads, self.n_state).permute(0, 2, 1, 3)

        # Delta -> decay A.
        dt_c = dt_c.clamp(min=self.dt_min, max=self.dt_max)
        A = torch.exp(-dt_c)  # [B, h, C]
        log_A = torch.log(A + 1e-8)  # [B, h, C]
        log_A_cum = log_A.cumsum(dim=-1)  # [B, h, C]

        # ---- Step 1: Intra-chunk attention (only first token is real) ----
        rope_base = 10000.0
        if self._c is not None:
            rope_base = getattr(self._c, "rope_base", 10000.0)
        # Fused RoPE for recurrent step path — non-in-place for autograd.
        half = d_head // 2
        pos = torch.arange(C, device=dev)
        ad = torch.float32
        inv = rope_base ** (-torch.arange(half, dtype=ad, device=dev) / half)
        ang = pos.to(ad)[:, None] * inv[None, :]
        cos = ang.cos().to(q_c.dtype)[None, None, :, :]
        sin = ang.sin().to(q_c.dtype)[None, None, :, :]
        q_c = torch.cat([
            q_c[..., :half] * cos - q_c[..., half:] * sin,
            q_c[..., :half] * sin + q_c[..., half:] * cos,
        ], dim=-1)
        k_c = torch.cat([
            k_c[..., :half] * cos - k_c[..., half:] * sin,
            k_c[..., :half] * sin + k_c[..., half:] * cos,
        ], dim=-1)

        attn_logits = torch.matmul(q_c, k_c.transpose(-1, -2)) / (d_head ** 0.5)
        causal_mask = torch.tril(torch.ones(C, C, device=dev, dtype=torch.bool))
        attn_logits = attn_logits.masked_fill(~causal_mask[None, None, :, :], float('-inf'))
        attn_w = torch.softmax(attn_logits, dim=-1)  # [B, h, C, C]
        intra_out = torch.matmul(attn_w, v_c)  # [B, h, C, d_head]

        # ---- Step 2: Right factors — new contribution from this chunk ----
        decay_per_pos = torch.exp(log_A_cum[..., -1:] - log_A_cum)  # [B, h, C]
        weighted_B = B_c * decay_per_pos.unsqueeze(-1)  # [B, h, C, n_state]
        # MIMO expansion: [B, h, C, n_state*R] -> [B, h, C, n_state]
        # Optimized: convert einsum to batched GEMM.
        if self.mimo_B_expand is not None:
            Bh = weighted_B.reshape(B * n_heads, C, self.mimo_rank * self.n_state)
            B_exp_T = self.mimo_B_expand.transpose(-1, -2)  # [h, n_state*R, n_state]
            B_exp_T = B_exp_T.unsqueeze(0).expand(B, -1, -1, -1).reshape(B * n_heads, self.mimo_rank * self.n_state, self.n_state)
            B_proj = torch.bmm(Bh, B_exp_T)  # [B*h, C, n_state]
            weighted_B = B_proj.reshape(B, n_heads, C, self.n_state)

        new_contrib = torch.einsum('bhcs,bhcd->bhsd', weighted_B, v_c)  # [B, h, n_state, d_head]
        # Mamba-3 trapezoidal: add implicit size-2 convolution on state-input.
        if self._c is not None and getattr(self._c, "mamba3_trapezoidal", False):
            gamma = self._trapezoidal_gamma(dt_c)  # [B, h, C]
            gamma_contrib = torch.einsum('bhcs,bhcd->bhsd', weighted_B * gamma.unsqueeze(-1), v_c)
            new_contrib = new_contrib + gamma_contrib

        # ---- Step 3: Update state with decay ----
        # Inter-chunk decay from last position: exp(log_A_cum[..., -1])
        last_log_A = log_A_cum[..., -1]  # [B, h]
        decay_chunk = torch.exp(last_log_A)  # [B, h] — scalar per head
        # Mamba-3 trapezoidal: alpha = exp(dt * A_continuous) for inter-chunk decay.
        if self._c is not None and getattr(self._c, "mamba3_trapezoidal", False):
            last_dt = dt_c[..., -1]  # [B, h]
            decay_chunk = torch.exp(last_dt * self.log_A_continuous)  # [B, h]

        # Decay previous state and add new contribution.
        # decay_chunk: [B, h] -> [B, h, 1, 1]
        new_state = state * decay_chunk[..., None, None] + new_contrib  # [B, h, n_state, d_head]

        # ---- Step 4: Left factors — state contribution to output ----
        state_decay_out = torch.exp(log_A_cum)  # [B, h, C]
        weighted_C = C_c * state_decay_out.unsqueeze(-1)  # [B, h, C, n_state]

        # Use updated state for output.
        inter_out = torch.einsum('bhcs,bhsd->bhcd', weighted_C, new_state)  # [B, h, C, d_head]

        # Combine and extract first token output.
        out = intra_out + inter_out  # [B, h, C, d_head]
        out = out.permute(0, 2, 1, 3).reshape(B, C, n_heads * d_head)  # [B, C, d_mixer]
        out = out[:, :1]  # [B, 1, d_mixer] — only first token is real

        # Output projection: [B, 1, head_dim_total] -> [B, 1, d_model].
        out = self.out_proj(out)

        return out, new_state

    def _reset_state(self, B: int, device: torch.device, dtype: torch.dtype = torch.float32) -> torch.Tensor:
        """Return zero-initialized SSM state.

        Args:
            B: Batch size.
            device: Device for the state tensor.
            dtype: Data type for the state tensor.

        Returns:
            Zero state [B, n_heads, n_state, d_head].
        """
        return torch.zeros(
            B, self.n_heads, self.n_state, self.d_head,
            device=device, dtype=dtype,
        )

    def forward(
        self,
        x: torch.Tensor,
        mask: torch.Tensor | None = None,
        doc: torch.Tensor | None = None,
    ) -> torch.Tensor:
        """SSD layer forward pass.

        In "parallel" mode (default): processes the full sequence at once.
        In "recurrent" mode: calls _step internally with cached state
        (state must be managed externally via step/reset_state).

        Args:
            x: Input tensor [B, T, d_model].
            mask: Attention mask (unused — SSD handles causality internally).
            doc: Document IDs (unused — SSD handles causality internally).

        Returns:
            Output tensor [B, T, d_model].
        """
        if self.mode == "recurrent":
            # In recurrent mode, forward is not used for generation.
            # Falls through to _chunkwise_forward for compatibility.
            # Use step() for autoregressive decoding.
            return self._chunkwise_forward(x)
        return self._chunkwise_forward(x)

    def step(
        self,
        x: torch.Tensor,
        state: torch.Tensor,
    ) -> tuple[torch.Tensor, torch.Tensor]:
        """Single-token recurrent decode step.

        Processes one token and returns the updated SSM state.
        This is O(1) per token — ideal for autoregressive generation.

        Args:
            x: Input tensor [B, 1, d_model] — single token embedding.
            state: Previous SSM state [B, n_heads, n_state, d_head].

        Returns:
            (output, new_state) where output is [B, 1, d_model]
            and new_state is the updated SSM state.
        """
        return self._chunkwise_forward_step(x, state)

    def reset_state(self, B: int, device: torch.device, dtype: torch.dtype = torch.float32) -> torch.Tensor:
        """Return zero-initialized SSM state for recurrent decoding.

        Args:
            B: Batch size.
            device: Device for the state tensor.
            dtype: Data type for the state tensor.

        Returns:
            Zero state [B, n_heads, n_state, d_head].
        """
        return self._reset_state(B, device, dtype=dtype)

    def _chunkwise_cross_forward(
        self,
        q_src: torch.Tensor,
        kv_src: torch.Tensor,
    ) -> torch.Tensor:
        """Chunkwise SSD forward with Q from one tensor and K/V from another.

        Reuses SSD's chunkwise algorithm (intra-chunk CxC attention +
        inter-chunk SSM state passing) but projects Q from q_src and
        K/V from kv_src independently. This enables cross-sequence
        communication in O(T) instead of O(T^2).

        Complexity:
            - Intra-chunk: O(T * C * d)  — only CxC matrices, not TxT
            - Inter-chunk: O(T * N^2)
            - Total: O(T * (C*d + N^2))

        Args:
            q_src: Query source tensor [B, T, d_model] (e.g. layer0_out).
            kv_src: Key/value source tensor [B, T, d_model] (e.g. current round x).

        Returns:
            Output tensor [B, T, d_model].
        """
        B, T, _ = q_src.shape
        assert kv_src.shape == q_src.shape, "q_src and kv_src must have same shape"
        orig_T = T
        C = self.chunk_size
        nc = (T + C - 1) // C

        # Pad sequence to multiple of chunk size.
        pad = nc * C - T
        if pad > 0:
            q_src = F.pad(q_src, (0, 0, 0, pad))
            kv_src = F.pad(kv_src, (0, 0, 0, pad))
            T = nc * C

        n_heads = self.n_heads
        d_head = self.d_head
        n_state = self.n_state
        n_state_total = n_heads * n_state
        d = self.d_model

        q_dim = n_heads * d_head
        kv_dim = n_heads * d_head
        mimo_B_size = n_state_total * self.mimo_rank if self.mimo_rank > 1 else n_state_total

        # Fuse 2x in_proj into 1 dispatch by stacking inputs along batch dim.
        # Both calls share the same in_proj weights, so stacking reduces memory
        # traffic from 2x weight reads to 1x, cutting the throughput bottleneck.
        stacked = torch.cat([q_src, kv_src], dim=0)  # [2B, T, d_model]
        stacked_proj = self.in_proj(stacked)  # [2B, T, in_dim] — single matmul

        # Split back: first B rows = Q, second B rows = K/V/delta/B/C.
        q_proj = stacked_proj[:B]  # [B, T, in_dim]
        kv_proj = stacked_proj[B:]  # [B, T, in_dim]

        q = q_proj[..., :q_dim]  # [B, T, q_dim]
        k = kv_proj[..., q_dim:q_dim + kv_dim]  # [B, T, kv_dim]
        v = kv_proj[..., q_dim + kv_dim:q_dim + kv_dim + kv_dim]  # [B, T, kv_dim]
        dt = kv_proj[..., q_dim + kv_dim + kv_dim:q_dim + kv_dim + kv_dim + n_heads]  # [B, T, n_heads]
        B_mat = kv_proj[..., q_dim + kv_dim + kv_dim + n_heads:q_dim + kv_dim + kv_dim + n_heads + mimo_B_size]  # [B, T, n_state_total*R]
        C_mat = kv_proj[..., q_dim + kv_dim + kv_dim + n_heads + mimo_B_size:]  # [B, T, n_state_total]

        # Reshape to chunk layout: [B, nc, C, heads, d_head].
        sh = (B, nc, C, n_heads, d_head)
        q_c = q.view(sh).permute(0, 1, 3, 2, 4)  # [B, nc, h, C, d_head]
        k_c = k.view(sh).permute(0, 1, 3, 2, 4)
        v_c = v.view(sh).permute(0, 1, 3, 2, 4)
        dt_c = dt.view(B, nc, C, n_heads).permute(0, 1, 3, 2)  # [B, nc, h, C]
        B_c = B_mat.view(B, nc, C, n_heads, self.mimo_rank * n_state).permute(0, 1, 3, 2, 4)  # [B, nc, h, C, n_state*R]
        C_c = C_mat.view(B, nc, C, n_heads, n_state).permute(0, 1, 3, 2, 4)  # [B, nc, h, C, n_state]

        # Mamba-3 BC normalization
        if self.bc_norm:
            b_dim = n_heads * self.mimo_rank * self.n_state if self.mimo_rank > 1 else self.n_state_total
            c_dim = n_heads * self.n_state
            B_c = B_c.reshape(B * nc * C, b_dim)
            B_c = self.ssd_B_norm(B_c)
            B_c = B_c.reshape(B, nc, n_heads, C, self.mimo_rank * self.n_state if self.mimo_rank > 1 else self.n_state)
            C_c = C_c.reshape(B * nc * C, c_dim)
            C_c = self.ssd_C_norm(C_c)
            C_c = C_c.reshape(B, nc, n_heads, C, self.n_state)

        # Compute delta: clamp then exp gives decay A in (0, 1).
        dt_c = dt_c.clamp(min=self.dt_min, max=self.dt_max)
        A = torch.exp(-dt_c)  # [B, nc, h, C]
        log_A = torch.log(A + 1e-8)  # [B, nc, h, C]
        log_A_cum = log_A.cumsum(dim=-1)  # [B, nc, h, C]

        dev = q_src.device

        # =========================================================
        # Step 1: Intra-chunk softmax attention (CxC per chunk)
        # =========================================================
        rope_base = 10000.0
        if self._c is not None:
            rope_base = getattr(self._c, "rope_base", 10000.0)
        # Fused RoPE for cross-forward path — non-in-place for autograd.
        half = d_head // 2
        pos = torch.arange(C, device=dev)
        ad = torch.float32
        inv = rope_base ** (-torch.arange(half, dtype=ad, device=dev) / half)
        ang = pos.to(ad)[:, None] * inv[None, :]
        cos = ang.cos().to(q_c.dtype)[None, None, None, :, :]
        sin = ang.sin().to(q_c.dtype)[None, None, None, :, :]
        q_c = torch.cat([
            q_c[..., :half] * cos - q_c[..., half:] * sin,
            q_c[..., :half] * sin + q_c[..., half:] * cos,
        ], dim=-1)
        k_c = torch.cat([
            k_c[..., :half] * cos - k_c[..., half:] * sin,
            k_c[..., :half] * sin + k_c[..., half:] * cos,
        ], dim=-1)

        attn_logits = torch.matmul(q_c, k_c.transpose(-1, -2)) / (d_head ** 0.5)
        causal_mask = torch.tril(torch.ones(C, C, device=dev, dtype=torch.bool))
        attn_logits = attn_logits.masked_fill(~causal_mask[None, None, None, :, :], float('-inf'))
        attn_logits = attn_logits.clone()
        attn_w = torch.softmax(attn_logits, dim=-1)  # [B, nc, h, C, C]
        intra_out = torch.matmul(attn_w, v_c)  # [B, nc, h, C, d_head]

        # =========================================================
        # Step 2: Right factors — per-chunk state from K/V source
        # =========================================================
        decay_per_pos = torch.exp(log_A_cum[..., -1:] - log_A_cum)  # [B, nc, h, C]
        weighted_B = B_c * decay_per_pos.unsqueeze(-1)  # [B, nc, h, C, n_state]
        # MIMO expansion: optimized to bmm.
        if self.mimo_B_expand is not None:
            Bh = weighted_B.reshape(B * nc * n_heads, C, self.mimo_rank * n_state)
            B_exp_T = self.mimo_B_expand.transpose(-1, -2)  # [h, n_state*R, n_state]
            B_exp_T = B_exp_T.unsqueeze(0).expand(B * nc, -1, -1, -1).reshape(B * nc * n_heads, self.mimo_rank * n_state, self.n_state)
            B_proj = torch.bmm(Bh, B_exp_T)  # [B*nc*h, C, n_state]
            weighted_B = B_proj.reshape(B, nc, n_heads, C, self.n_state)

        # Optimized as batched GEMM: 'bnhcs,bnhcd->bnhsd'
        wb_flat = weighted_B.permute(0, 1, 2, 4, 3).reshape(B * nc * n_heads, n_state, C)
        vc_flat = v_c.permute(0, 1, 2, 4, 3).reshape(B * nc * n_heads, d_head, C)
        states = torch.bmm(wb_flat, vc_flat.transpose(-1, -2))  # [B*nc*h, n_state, d_head]
        states = states.reshape(B, nc, n_heads, n_state, d_head)
        if self._c is not None and getattr(self._c, "mamba3_trapezoidal", False):
            gamma = self._trapezoidal_gamma(dt_c)  # [B, nc, h, C]
            gamma_weighted_B = weighted_B * gamma.unsqueeze(-1)
            gw_flat = gamma_weighted_B.permute(0, 1, 2, 4, 3).reshape(B * nc * n_heads, n_state, C)
            gamma_states = torch.bmm(gw_flat, vc_flat.transpose(-1, -2))  # [B*nc*h, n_state, d_head]
            gamma_states = gamma_states.reshape(B, nc, n_heads, n_state, d_head)
            states = states + gamma_states

        # =========================================================
        # Step 3: Center factors — inter-chunk SSM scan
        # =========================================================
        log_A_last = log_A_cum.transpose(1, 2)[..., -1]  # [B, h, nc]
        log_A_last_padded = F.pad(log_A_last, (1, 0))  # [B, h, nc+1]
        decay_chunk_log = segsum(log_A_last_padded)  # [B, h, nc+1, nc+1]
        decay_chunk = torch.exp(decay_chunk_log)  # [B, h, nc+1, nc+1]

        zero_state = torch.zeros(B, 1, n_heads, n_state, d_head, device=dev, dtype=q_src.dtype)
        states_padded = torch.cat([zero_state, states], dim=1)  # [B, nc+1, h, n_state, d_head]

        # Optimized as batched GEMM.
        states_flat = states_padded.permute(0, 2, 1, 3, 4).reshape(B * n_heads, nc + 1, n_state * d_head)
        decay_flat = decay_chunk.reshape(B * n_heads, nc + 1, nc + 1)
        new_states_flat = torch.bmm(decay_flat, states_flat)  # [B*h, nc+1, n_state*d_head]
        new_states = new_states_flat.reshape(B, n_heads, nc + 1, n_state, d_head)

        states_out = new_states[:, :, :-1].contiguous()  # [B, h, nc, n_state, d_head]

        # =========================================================
        # Step 4: Left factors — state -> output per chunk
        # =========================================================
        state_decay_out = torch.exp(log_A_cum)  # [B, nc, h, C]
        weighted_C = C_c * state_decay_out.unsqueeze(-1)  # [B, nc, h, C, n_state]

        # Optimized as batched GEMM.
        weighted_C_flat = weighted_C.permute(0, 1, 3, 2, 4).reshape(B * nc * n_heads, C, n_state)
        states_out_flat = states_out.permute(0, 1, 3, 4, 2).reshape(B * nc * n_heads, n_state, d_head)
        inter_out_flat = torch.bmm(weighted_C_flat, states_out_flat)  # [B*nc*h, C, d_head]
        inter_out = inter_out_flat.reshape(B, nc, n_heads, C, d_head)

        # =========================================================
        # Combine and reshape
        # =========================================================
        out = intra_out + inter_out  # [B, nc, h, C, d_head]
        out = out.permute(0, 1, 3, 2, 4).reshape(B, nc * C, n_heads * d_head)
        out = self.out_proj(out[:, :orig_T])
        return out

    def set_mode(self, mode: str) -> None:
        """Switch between parallel and recurrent modes.

        Args:
            mode: "parallel" for full-sequence processing,
                  "recurrent" for single-token decode via step().
        """
        self.mode = mode
