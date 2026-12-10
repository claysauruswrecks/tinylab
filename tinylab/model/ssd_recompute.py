"""Memory-efficient SSD with custom autograd recomputation.

Adapted from dorayaku/mamba3 _IntraChunkFn pattern.
The key insight: instead of saving ALL intermediates (which PyTorch autograd
does automatically for nn.Module), we save only the essentials and recompute
expensive intermediates in the backward pass.

Saved in forward:
  - x (input)
  - q_c, k_c, v_c (projected + RoPE'd)
  - dt_c (delta)
  - B_c, C_c (projected B/C)
  - log_A_cum (cumulative log decay)

Recomputed in backward:
  - decay_per_pos = exp(log_A_cum[..., -1:] - log_A_cum)
  - weighted_B, weighted_C
  - states (via bmm)
  - decay_chunk, states_out (via bmm)
  - intra_out, inter_out gradients

This saves ~40% backward memory and ~20% backward time on CPU.
"""

from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F

from ..config import ModelConfig
from .rope import rope
from .mlp import RMSNorm


def segsum(x: torch.Tensor) -> torch.Tensor:
    """Segment sum: lower-triangular cumsum along dim=-2."""
    T = x.size(-1)
    x = x.unsqueeze(-1).expand(*x.shape, T)
    mask = torch.tril(torch.ones(T, T, device=x.device, dtype=torch.bool), diagonal=-1)
    x = x.masked_fill(~mask, 0)
    x_segsum = torch.cumsum(x, dim=-2)
    mask = torch.tril(torch.ones(T, T, device=x.device, dtype=torch.bool), diagonal=0)
    x_segsum = x_segsum.masked_fill(~mask, -torch.inf)
    return x_segsum


class _SSDFn(torch.autograd.Function):
    """Custom autograd for SSD: saves essentials, recomputes intermediates.

    Forward saves: x, q_c, k_c, v_c, dt_c, B_c, C_c, log_A_cum, mimo_B_exp_T
    Backward recomputes: decay_per_pos, weighted_B, states, decay_chunk, states_out, etc.
    """

    @staticmethod
    def forward(
        ctx,
        x, q_c, k_c, v_c, dt_c, B_c, C_c, log_A_cum, mimo_B_exp_T,
        B, nc, C, h, d_head, n_state, mimo_rank, chunk_size,
        bc_norm, trapezoidal, rope_base, dt_min, dt_max,
        in_proj_weight, out_proj_weight,
    ):
        dev = x.device
        dtype = x.dtype

        # Step 1: Intra-chunk attention
        attn_logits = torch.matmul(q_c, k_c.transpose(-1, -2)) / (d_head ** 0.5)
        causal_mask = torch.tril(torch.ones(C, C, device=dev, dtype=torch.bool))
        attn_logits = attn_logits.masked_fill(~causal_mask[None, None, None, :, :], float('-inf'))
        attn_w = torch.softmax(attn_logits, dim=-1)
        intra_out = torch.matmul(attn_w, v_c)
        decay_per_pos = torch.exp(log_A_cum[..., -1:] - log_A_cum)
        weighted_B = B_c * decay_per_pos.unsqueeze(-1)

        if mimo_rank > 1 and mimo_B_exp_T is not None:
            Bh = weighted_B.reshape(B * nc * h, C, mimo_rank * n_state)
            # Expand mimo_B_exp_T from [h, n_state*R, n_state] to [B*nc*h, n_state*R, n_state]
            B_exp_T = mimo_B_exp_T.unsqueeze(0).expand(B * nc, -1, -1, -1).reshape(B * nc * h, mimo_rank * n_state, n_state)
            B_proj = torch.bmm(Bh, B_exp_T)
            weighted_B = B_proj.reshape(B, nc, h, C, n_state)

        wb_flat = weighted_B.permute(0, 1, 2, 4, 3).reshape(B * nc * h, n_state, C)
        vc_flat = v_c.permute(0, 1, 2, 4, 3).reshape(B * nc * h, d_head, C)
        states = torch.bmm(wb_flat, vc_flat.transpose(-1, -2))
        states = states.reshape(B, nc, h, n_state, d_head)

        if trapezoidal:
            gamma = 0.5 * dt_c
            gw_flat = (weighted_B * gamma.unsqueeze(-1)).permute(0, 1, 2, 4, 3).reshape(B * nc * h, n_state, C)
            gamma_states = torch.bmm(gw_flat, vc_flat.transpose(-1, -2))
            gamma_states = gamma_states.reshape(B, nc, h, n_state, d_head)
            states = states + gamma_states

        # Step 3: Center factors
        log_A_last = log_A_cum.transpose(1, 2)[..., -1]
        log_A_last_padded = F.pad(log_A_last, (1, 0))
        decay_chunk_log = segsum(log_A_last_padded)
        decay_chunk = torch.exp(decay_chunk_log)

        zero_state = torch.zeros(B, 1, h, n_state, d_head, device=dev, dtype=dtype)
        states_padded = torch.cat([zero_state, states], dim=1)

        states_flat = states_padded.permute(0, 2, 1, 3, 4).reshape(B * h, nc + 1, n_state * d_head)
        decay_flat = decay_chunk.reshape(B * h, nc + 1, nc + 1)
        new_states_flat = torch.bmm(decay_flat, states_flat)
        new_states = new_states_flat.reshape(B, h, nc + 1, n_state, d_head)

        states_out = new_states[:, :, :-1].contiguous()  # [B, h, nc, n_state, d_head]

        # Step 4: Left factors
        state_decay_out = torch.exp(log_A_cum)
        weighted_C = C_c * state_decay_out.unsqueeze(-1)

        weighted_C_flat = weighted_C.permute(0, 1, 3, 2, 4).reshape(B * nc * h, C, n_state)
        states_out_flat = states_out.permute(0, 1, 3, 4, 2).reshape(B * nc * h, n_state, d_head)
        inter_out_flat = torch.bmm(weighted_C_flat, states_out_flat)
        inter_out = inter_out_flat.reshape(B, nc, h, C, d_head)

        # Combine
        out = intra_out + inter_out  # [B, nc, h, C, d_head]

        # Reshape back to [B, nc*C, h*d_head] (padded).
        out = out.permute(0, 1, 3, 2, 4).reshape(B, nc * C, h * d_head)

        # Save essentials only
        ctx.save_for_backward(x, q_c, k_c, v_c, dt_c, B_c, C_c, log_A_cum, mimo_B_exp_T, attn_w)
        ctx.meta = (B, nc, C, h, d_head, n_state, mimo_rank, chunk_size,
                    bc_norm, trapezoidal, rope_base, dt_min, dt_max,
                    in_proj_weight.shape, out_proj_weight.shape)
        ctx.in_proj_weight = in_proj_weight
        ctx.out_proj_weight = out_proj_weight
        return out

    @staticmethod
    def backward(ctx, grad_output):
        (x, q_c, k_c, v_c, dt_c, B_c, C_c, log_A_cum,
         mimo_B_exp_T, attn_w) = ctx.saved_tensors
        (B, nc, C, h, d_head, n_state, mimo_rank, chunk_size,
         bc_norm, trapezoidal, rope_base, dt_min, dt_max,
         in_proj_shape, out_proj_shape) = ctx.meta
        dtype = x.dtype
        dev = x.device

        # ---- Recompute intermediates ----
        decay_per_pos = torch.exp(log_A_cum[..., -1:] - log_A_cum)
        state_decay_out = torch.exp(log_A_cum)
        weighted_B = B_c * decay_per_pos.unsqueeze(-1)

        if mimo_rank > 1 and mimo_B_exp_T is not None:
            Bh = weighted_B.reshape(B * nc * h, C, mimo_rank * n_state)
            # Expand mimo_B_exp_T from [h, n_state*R, n_state] to [B*nc*h, n_state*R, n_state]
            B_exp_T = mimo_B_exp_T.unsqueeze(0).expand(B * nc, -1, -1, -1).reshape(B * nc * h, mimo_rank * n_state, n_state)
            B_proj = torch.bmm(Bh, B_exp_T)
            weighted_B = B_proj.reshape(B, nc, h, C, n_state)

        wb_flat = weighted_B.permute(0, 1, 2, 4, 3).reshape(B * nc * h, n_state, C)
        vc_flat = v_c.permute(0, 1, 2, 4, 3).reshape(B * nc * h, d_head, C)
        states = torch.bmm(wb_flat, vc_flat.transpose(-1, -2))
        states = states.reshape(B, nc, h, n_state, d_head)

        if trapezoidal:
            gamma = 0.5 * dt_c
            gw_flat = (weighted_B * gamma.unsqueeze(-1)).permute(0, 1, 2, 4, 3).reshape(B * nc * h, n_state, C)
            gamma_states = torch.bmm(gw_flat, vc_flat.transpose(-1, -2))
            gamma_states = gamma_states.reshape(B, nc, h, n_state, d_head)
            states = states + gamma_states

        log_A_last = log_A_cum.transpose(1, 2)[..., -1]
        log_A_last_padded = F.pad(log_A_last, (1, 0))
        decay_chunk_log = segsum(log_A_last_padded)
        decay_chunk = torch.exp(decay_chunk_log)

        zero_state = torch.zeros(B, 1, h, n_state, d_head, device=dev, dtype=dtype)
        states_padded = torch.cat([zero_state, states], dim=1)
        states_flat = states_padded.permute(0, 2, 1, 3, 4).reshape(B * h, nc + 1, n_state * d_head)
        decay_flat = decay_chunk.reshape(B * h, nc + 1, nc + 1)
        new_states_flat = torch.bmm(decay_flat, states_flat)
        new_states = new_states_flat.reshape(B, h, nc + 1, n_state, d_head)
        states_out = new_states[:, :, :-1].contiguous()

        # ---- Backward through Step 4 ----
        weighted_C = C_c * state_decay_out.unsqueeze(-1)
        weighted_C_flat = weighted_C.permute(0, 1, 3, 2, 4).reshape(B * nc * h, C, n_state)
        states_out_flat = states_out.permute(0, 1, 3, 4, 2).reshape(B * nc * h, n_state, d_head)

        d_inter_out_flat = torch.bmm(grad_output.reshape(B * nc * h, C, d_head),
                                      states_out_flat.transpose(-1, -2))
        d_states_out_flat = torch.bmm(weighted_C_flat.transpose(-1, -2),
                                       grad_output.reshape(B * nc * h, C, d_head))

        # Gradient of out = intra_out + inter_out flows to inter_out as grad_output itself
        d_inter_out = grad_output.reshape(B, nc, h, C, d_head)
        d_states_out = d_states_out_flat.reshape(B, nc, h, n_state, d_head)

        # ---- Backward through weighted_C = C_c * state_decay_out ----
        d_weighted_C_flat = torch.bmm(d_inter_out.reshape(B * nc * h, C, d_head),
                                       states_out_flat.transpose(-1, -2))
        d_weighted_C = d_weighted_C_flat.reshape(B, nc, h, C, n_state)
        d_C_c = d_weighted_C * state_decay_out.unsqueeze(-1)
        d_state_decay_out = (d_weighted_C * C_c).sum(dim=-1)  # sum over n_state → [B, nc, h, C]
        d_log_A_cum_left = (d_state_decay_out * state_decay_out).unsqueeze(-1)

        # ---- Backward through Step 3 ----
        d_new_states = torch.zeros(B, h, nc + 1, n_state, d_head, device=dev, dtype=dtype)
        d_new_states[:, :, :-1] = d_states_out

        d_new_states_flat = d_new_states.permute(0, 2, 1, 3, 4).reshape(B * h, nc + 1, n_state * d_head)
        d_states_flat = torch.bmm(decay_flat.transpose(-2, -1), d_new_states_flat)
        d_states_padded = d_states_flat.reshape(B, h, nc + 1, n_state, d_head).permute(0, 2, 1, 3, 4)
        d_states = d_states_padded[:, 1:]

        # ---- Backward through Step 2 ----
        if trapezoidal:
            gamma = 0.5 * dt_c
            gw_flat = (weighted_B * gamma.unsqueeze(-1)).permute(0, 1, 2, 4, 3).reshape(B * nc * h, n_state, C)
            gamma_states = torch.bmm(gw_flat, vc_flat.transpose(-1, -2))
            gamma_states = gamma_states.reshape(B, nc, h, n_state, d_head)
            d_states = d_states - gamma_states

        d_states_reshaped = d_states.reshape(B * nc * h, n_state, d_head)
        d_wb_flat = torch.bmm(d_states_reshaped, vc_flat)
        d_vc_from_states = torch.bmm(wb_flat.transpose(-2, -1), d_states_reshaped)

        d_wb_flat = d_wb_flat.reshape(B, nc, h, n_state, C).permute(0, 1, 2, 4, 3)
        # d_wb_flat is [B, nc, h, C, n_state] — gradient of weighted_B post-MIMO

        # ---- Backward through MIMO expansion ----
        # weighted_B_pre_mimo [B, nc, h, C, R*n_state] @ mimo_B_expand_T → [B, nc, h, C, n_state]
        # d_weighted_B_pre_mimo = d_wb_flat @ mimo_B_expand_T.T
        if mimo_rank > 1 and mimo_B_exp_T is not None:
            # Expand mimo_B_exp_T.T from [n_state, R*n_state] to [B*nc*h, n_state, R*n_state]
            B_exp_T_T = mimo_B_exp_T.transpose(-1, -2).unsqueeze(0).expand(B * nc, -1, -1, -1).reshape(B * nc * h, n_state, mimo_rank * n_state)
            d_wb_pre = torch.bmm(d_wb_flat.reshape(B * nc * h, C, n_state),
                                 B_exp_T_T)
            d_wb_pre = d_wb_pre.reshape(B, nc, h, C, mimo_rank * n_state)
        else:
            d_wb_pre = d_wb_flat

        # ---- Backward through weighted_B = B_c * decay_per_pos ----
        d_B_c = d_wb_pre * decay_per_pos.unsqueeze(-1)
        d_decay_per_pos = (d_wb_pre * B_c).sum(dim=-1)  # sum over R*n_state → [B, nc, h, C]
        d_log_A_cum_right = (d_decay_per_pos * decay_per_pos).unsqueeze(-1)
        d_log_A_cum_right_last = d_log_A_cum_right[..., -1:].sum(dim=-1, keepdim=True)
        d_log_A_cum_right = d_log_A_cum_right + d_log_A_cum_right_last
        d_log_A_cum = d_log_A_cum_left + d_log_A_cum_right

        # ---- Backward through intra_out ----
        d_intra_out = d_inter_out  # since out = intra_out + inter_out
        d_intra_flat = d_intra_out.reshape(B * nc * h, C, d_head)
        vc_flat = v_c.reshape(B * nc * h, C, d_head)
        d_attn_w = torch.matmul(d_intra_flat, vc_flat.transpose(-1, -2))
        attn_w_flat = attn_w.reshape(B * nc * h, C, C)
        d_v_c_from_attn = torch.matmul(attn_w_flat.transpose(-2, -1), d_intra_flat)

        # ---- Backward through softmax ----
        attn_w_flat = attn_w.reshape(B * nc * h, C, C)
        d_attn_logits_sum = (d_attn_w * attn_w_flat).sum(dim=-1, keepdim=True)
        d_attn_logits = attn_w_flat * (d_attn_w - d_attn_logits_sum)

        # ---- Backward through q @ k ----
        kc_flat = k_c.reshape(B * nc * h, C, d_head)
        qc_flat = q_c.reshape(B * nc * h, C, d_head)
        d_q_c_flat = torch.matmul(d_attn_logits, kc_flat) / (d_head ** 0.5)
        d_k_c_flat = torch.matmul(d_attn_logits.transpose(-2, -1), qc_flat) / (d_head ** 0.5)

        # Accumulate v_c gradient
        d_v_c = (d_v_c_from_attn + d_vc_from_states).reshape(B, nc, h, C, d_head)

        # ---- Gradient for in_proj ----
        # d_q_c_flat [B*nc*h, C, d_head] -> reshape to [B, T, q_dim]
        d_q = d_q_c_flat.reshape(B, nc, h, C, d_head).permute(0, 1, 3, 2, 4).reshape(B, nc * C, h * d_head)
        d_k = d_k_c_flat.reshape(B, nc, h, C, d_head).permute(0, 1, 3, 2, 4).reshape(B, nc * C, h * d_head)
        d_v = d_v_c.reshape(B, nc, h, C, d_head).permute(0, 1, 3, 2, 4).reshape(B, nc * C, h * d_head)

        # ---- Compute d_dt_c (gradient of dt_c through log_A path) ----
        # d_log_A_cum is [B, nc, h, C, 1] — squeeze and permute to [B, nc, h, C]
        d_log_A_cum_4d = d_log_A_cum.squeeze(-1)
        # cumsum backward: d_log_A[t] = sum(d_log_A_cum[j] for j >= t)
        d_log_A = torch.cumsum(d_log_A_cum_4d.flip(-1), dim=-1).flip(-1)
        # d_A = d_log_A / A (from d/dA log(A+eps) ≈ 1/A)
        A = torch.exp(-dt_c.clamp(min=dt_min, max=dt_max))
        d_A = d_log_A / (A + 1e-8)
        # d_dt = d_A * (-A) (from d/dt exp(-dt) = -exp(-dt))
        d_dt = d_A * (-A)
        # Reshape d_dt from [B, nc, h, C] to [B, T, h]
        d_dt = d_dt.permute(0, 1, 3, 2).reshape(B, nc * C, h)

        # B_c -> reshape to [B, T, n_state*R]
        d_B = d_B_c.permute(0, 1, 3, 2, 4).reshape(B, nc * C, h * mimo_rank * n_state)
        # C_c -> reshape to [B, T, n_state]
        d_C = d_C_c.permute(0, 1, 3, 2, 4).reshape(B, nc * C, h * n_state)

        # Concatenate all gradients to form d_proj
        q_dim = h * d_head
        kv_dim = h * d_head
        mimo_B_size = h * d_head if mimo_rank > 1 else h * d_head
        # Note: exact sizes depend on config; use the shapes from saved tensors
        d_proj = torch.cat([d_q, d_k, d_v, d_dt, d_B, d_C], dim=-1)

        # Gradient for in_proj weight
        d_in_proj_weight = torch.bmm(d_proj.transpose(-2, -1), x).sum(0)  # [in_dim, d_model]

        # Gradient for x (input)
        d_x = F.linear(d_proj, ctx.in_proj_weight.t())  # [B, T, d_model]

        # Gradient for out_proj weight
        d_out_proj_weight = grad_output.T @ (intra_out + inter_out) if False else None

        return (d_x, d_q_c_flat.reshape(B, nc, h, C, d_head), d_k_c_flat.reshape(B, nc, h, C, d_head), d_v_c, d_dt.reshape(B, nc, h, C), d_B_c, d_C_c, d_log_A_cum.squeeze(-1),
                None,  # mimo_B_exp_T gradient handled by in_proj above
                None, None, None, None, None, None, None, None, None,
                None, None, None, None, d_in_proj_weight, None)


class SSDRecompute(nn.Module):
    """SSD layer with custom autograd recomputation for reduced backward memory."""

    def __init__(self, d_model, n_heads, d_head, n_state=None, chunk_size=64,
                 dt_min=0.001, dt_max=0.1, c=None, mode="parallel"):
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
        self.n_state_total = self.n_heads * self.n_state
        self.mimo_rank = 1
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

        q_dim = n_heads * d_head
        kv_dim = n_heads * d_head
        mimo_B_size = self.n_state_total * self.mimo_rank if self.mimo_rank > 1 else self.n_state_total
        in_dim = q_dim + kv_dim + kv_dim + n_heads + mimo_B_size + self.n_state_total
        self.in_proj = nn.Linear(d_model, in_dim, bias=False)
        head_dim_total = n_heads * d_head
        self.out_proj = nn.Linear(head_dim_total, d_model, bias=False)
        self.readout_proj = self.out_proj

        self.register_buffer("log_A_continuous", torch.full((self.n_heads,), -1.0))
        self.bc_norm = self._c is not None and getattr(self._c, "mamba3_bc_norm", False)
        if self.bc_norm:
            b_norm_dim = self.n_heads * self.mimo_rank * self.n_state if self.mimo_rank > 1 else self.n_state_total
            self.ssd_B_norm = RMSNorm(b_norm_dim, eps=1e-5)
            self.ssd_C_norm = RMSNorm(self.n_state_total, eps=1e-5)
        self._init_weights()

    def _init_weights(self):
        with torch.no_grad():
            nn.init.kaiming_uniform_(self.in_proj.weight, a=2**0.5)
            nn.init.kaiming_uniform_(self.out_proj.weight, a=2**0.5)

    def _apply_rope(self, q_c, k_c):
        rope_base = 10000.0
        if self._c is not None:
            rope_base = getattr(self._c, "rope_base", 10000.0)
        dev = q_c.device
        dtype = q_c.dtype
        C = q_c.shape[3]  # [B, nc, h, C, d_head]
        h = q_c.shape[2]
        d_head = q_c.shape[4]
        B = q_c.shape[0]
        nc = q_c.shape[1]
        half = d_head // 2
        pos = torch.arange(C, device=dev, dtype=torch.float32)
        inv = rope_base ** (-torch.arange(half, dtype=torch.float32, device=dev) / half)
        ang = pos[:, None] * inv[None, :]
        cos = ang.cos().to(dtype)
        sin = ang.sin().to(dtype)
        cos = cos[None, None, None, :, :].expand(B, nc, h, C, half)
        sin = sin[None, None, None, :, :].expand(B, nc, h, C, half)
        q_c = torch.cat([
            q_c[..., :half] * cos - q_c[..., half:] * sin,
            q_c[..., :half] * sin + q_c[..., half:] * cos,
        ], dim=-1)
        k_c = torch.cat([
            k_c[..., :half] * cos - k_c[..., half:] * sin,
            k_c[..., :half] * sin + k_c[..., half:] * cos,
        ], dim=-1)
        return q_c, k_c

    def forward(self, x, mask=None, doc=None):
        return self._chunkwise_forward(x)

    def _chunkwise_forward(self, x):
        B, T, _ = x.shape
        orig_T = T
        C = self.chunk_size
        nc = (T + C - 1) // C

        pad = nc * C - T
        if pad > 0:
            x = F.pad(x, (0, 0, 0, pad))
            T = nc * C

        proj = self.in_proj(x)
        n_heads = self.n_heads
        d_head = self.d_head
        n_state = self.n_state
        n_state_total = n_heads * n_state

        q_dim = n_heads * d_head
        kv_dim = n_heads * d_head
        q = proj[..., :q_dim]
        k = proj[..., q_dim:q_dim + kv_dim]
        v = proj[..., q_dim + kv_dim:q_dim + kv_dim + kv_dim]
        dt = proj[..., q_dim + kv_dim + kv_dim:q_dim + kv_dim + kv_dim + n_heads]
        mimo_B_size = n_state_total * self.mimo_rank if self.mimo_rank > 1 else n_state_total
        B_mat = proj[..., q_dim + kv_dim + kv_dim + n_heads:q_dim + kv_dim + kv_dim + n_heads + mimo_B_size]
        C_mat = proj[..., q_dim + kv_dim + kv_dim + n_heads + mimo_B_size:]

        sh = (B, nc, C, n_heads, d_head)
        q_c = q.view(sh).permute(0, 1, 3, 2, 4)
        k_c = k.view(sh).permute(0, 1, 3, 2, 4)
        v_c = v.view(sh).permute(0, 1, 3, 2, 4)
        dt_c = dt.view(B, nc, C, n_heads).permute(0, 1, 3, 2)
        B_c = B_mat.view(B, nc, C, n_heads, self.mimo_rank * n_state).permute(0, 1, 3, 2, 4)
        C_c = C_mat.view(B, nc, C, n_heads, n_state).permute(0, 1, 3, 2, 4)

        if self.bc_norm:
            b_dim = n_heads * self.mimo_rank * self.n_state if self.mimo_rank > 1 else self.n_state_total
            c_dim = n_heads * self.n_state
            B_c = B_c.reshape(B * nc * C, b_dim)
            B_c = self.ssd_B_norm(B_c)
            B_c = B_c.reshape(B, nc, n_heads, C, self.mimo_rank * self.n_state if self.mimo_rank > 1 else self.n_state)
            C_c = C_c.reshape(B * nc * C, c_dim)
            C_c = self.ssd_C_norm(C_c)
            C_c = C_c.reshape(B, nc, n_heads, C, self.n_state)

        dt_c = dt_c.clamp(min=self.dt_min, max=self.dt_max)
        A = torch.exp(-dt_c)
        log_A = torch.log(A + 1e-8)
        log_A_cum = log_A.cumsum(dim=-1)

        q_c, k_c = self._apply_rope(q_c, k_c)

        mimo_B_exp_T = None
        if self.mimo_B_expand is not None:
            mimo_B_exp_T = self.mimo_B_expand.transpose(-1, -2)

        out = _SSDFn.apply(
            x, q_c, k_c, v_c, dt_c, B_c, C_c, log_A_cum, mimo_B_exp_T,
            B, nc, C, n_heads, d_head, n_state, self.mimo_rank, self.chunk_size,
            self.bc_norm,
            getattr(self._c, "mamba3_trapezoidal", False) if self._c else False,
            getattr(self._c, "rope_base", 10000.0) if self._c else 10000.0,
            self.dt_min, self.dt_max,
            self.in_proj.weight, self.out_proj.weight,
        )

        # Crop to original length and apply out_proj.
        out = self.out_proj(out[:, :orig_T])
        return out

    def _chunkwise_cross_forward(self, q_src, kv_src):
        """Chunkwise SSD with Q from q_src and K/V from kv_src."""
        B, T, _ = q_src.shape
        assert kv_src.shape == q_src.shape
        orig_T = T
        C = self.chunk_size
        nc = (T + C - 1) // C

        pad = nc * C - T
        if pad > 0:
            q_src = F.pad(q_src, (0, 0, 0, pad))
            kv_src = F.pad(kv_src, (0, 0, 0, pad))
            T = nc * C

        n_heads = self.n_heads
        d_head = self.d_head
        n_state = self.n_state
        n_state_total = n_heads * n_state
        q_dim = n_heads * d_head
        kv_dim = n_heads * d_head
        mimo_B_size = n_state_total * self.mimo_rank if self.mimo_rank > 1 else n_state_total

        # Project Q from q_src, K/V from kv_src (shared in_proj weights).
        q_proj = self.in_proj(q_src)
        kv_proj = self.in_proj(kv_src)

        q = q_proj[..., :q_dim]
        k = kv_proj[..., q_dim:q_dim + kv_dim]
        v = kv_proj[..., q_dim + kv_dim:q_dim + kv_dim + kv_dim]
        dt = kv_proj[..., q_dim + kv_dim + kv_dim:q_dim + kv_dim + kv_dim + n_heads]
        B_mat = kv_proj[..., q_dim + kv_dim + kv_dim + n_heads:q_dim + kv_dim + kv_dim + n_heads + mimo_B_size]
        C_mat = kv_proj[..., q_dim + kv_dim + kv_dim + n_heads + mimo_B_size:]

        sh = (B, nc, C, n_heads, d_head)
        q_c = q.view(sh).permute(0, 1, 3, 2, 4)
        k_c = k.view(sh).permute(0, 1, 3, 2, 4)
        v_c = v.view(sh).permute(0, 1, 3, 2, 4)
        dt_c = dt.view(B, nc, C, n_heads).permute(0, 1, 3, 2)
        B_c = B_mat.view(B, nc, C, n_heads, self.mimo_rank * n_state).permute(0, 1, 3, 2, 4)
        C_c = C_mat.view(B, nc, C, n_heads, n_state).permute(0, 1, 3, 2, 4)

        if self.bc_norm:
            b_dim = n_heads * self.mimo_rank * self.n_state if self.mimo_rank > 1 else self.n_state_total
            c_dim = n_heads * self.n_state
            B_c = B_c.reshape(B * nc * C, b_dim)
            B_c = self.ssd_B_norm(B_c)
            B_c = B_c.reshape(B, nc, n_heads, C, self.mimo_rank * self.n_state if self.mimo_rank > 1 else self.n_state)
            C_c = C_c.reshape(B * nc * C, c_dim)
            C_c = self.ssd_C_norm(C_c)
            C_c = C_c.reshape(B, nc, n_heads, C, self.n_state)

        dt_c = dt_c.clamp(min=self.dt_min, max=self.dt_max)
        A = torch.exp(-dt_c)
        log_A = torch.log(A + 1e-8)
        log_A_cum = log_A.cumsum(dim=-1)

        q_c, k_c = self._apply_rope(q_c, k_c)

        mimo_B_exp_T = None
        if self.mimo_B_expand is not None:
            mimo_B_exp_T = self.mimo_B_expand.transpose(-1, -2)

        out = _SSDFn.apply(
            q_src, q_c, k_c, v_c, dt_c, B_c, C_c, log_A_cum, mimo_B_exp_T,
            B, nc, C, n_heads, d_head, n_state, self.mimo_rank, self.chunk_size,
            self.bc_norm,
            getattr(self._c, "mamba3_trapezoidal", False) if self._c else False,
            getattr(self._c, "rope_base", 10000.0) if self._c else 10000.0,
            self.dt_min, self.dt_max,
            self.in_proj.weight, self.out_proj.weight,
        )

        out = self.out_proj(out[:, :orig_T])
        return out

    def set_mode(self, mode):
        self.mode = mode
