"""Mixture of Layers (MoL) — arXiv:2605.09516, Ternovtsii & Bilak, May 2026.

Replaces full-width transformer blocks with K parallel thin blocks connected
via learned down/up projections and top-k block routing.

Key properties:
  - Thin blocks run at reduced dimensionality (d_thin << d_model).
  - Only the inner residual is projected through thin blocks; outer residual
    bypasses them (arXiv:2605.09516, eq. 3).
  - Top-k router selects which thin blocks to activate per token.
  - Hybrid mode: shared softmax block (always active) + routed DeltaNet blocks.

CPU efficiency notes:
  - Projection overhead consumes ~40% of wrapper parameters at d_thin=256.
  - d_thin=256 is the recommended sweet spot (paper, table 2).
  - At 10% active (k=1, K=10), achieves 4.9x forward speedup.
"""

from __future__ import annotations

import math
from typing import Optional

import torch
import torch.nn as nn
import torch.nn.functional as F


# ---------------------------------------------------------------------------
# Thin Block — single thin transformer block
# ---------------------------------------------------------------------------

class ThinBlock(nn.Module):
    """One thin transformer block at reduced dimensionality.

    Parameters:
        d_thin: Reduced dimensionality for this block.
        n_heads: Number of attention heads (must divide d_thin).
        d_head: Head dimension (d_thin // n_heads).
        d_ff: Feed-forward hidden dimension.
        window: Sliding window size for SWA (0 = full attention).
        use_delta: If True, use DeltaNet linear attention instead of SWA.
        rms_eps: RMSNorm epsilon.
    """

    def __init__(
        self,
        d_thin: int,
        n_heads: int = 2,
        d_ff: int = 512,
        window: int = 0,
        use_delta: bool = False,
        rms_eps: float = 1e-6,
    ):
        super().__init__()
        self.d_thin = d_thin
        # Ensure at least 1 head and d_head >= 1
        effective_heads = max(1, n_heads if n_heads > 0 else d_thin // 64)
        self.n_heads = effective_heads
        self.d_head = max(1, d_thin // self.n_heads)
        self.use_delta = use_delta

        # RMSNorms
        self.norm1 = nn.RMSNorm(d_thin, eps=rms_eps)
        self.norm2 = nn.RMSNorm(d_thin, eps=rms_eps)

        # Attention — either DeltaNet or SWA
        if use_delta:
            self.attn = DeltaNetHead(
                d_model=d_thin,
                n_heads=self.n_heads,
                d_head=self.d_head,
                rms_eps=rms_eps,
            )
        else:
            self.attn = ThinSWA(
                d_model=d_thin,
                n_heads=self.n_heads,
                d_head=self.d_head,
                window=window,
                rms_eps=rms_eps,
            )

        # GLU MLP
        self.mlp_gate = nn.Linear(d_thin, d_ff, bias=False)
        self.mlp_up = nn.Linear(d_thin, d_ff, bias=False)
        self.mlp_down = nn.Linear(d_ff, d_thin, bias=False)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """Forward pass with inner residual connection.

        Args:
            x: Input tensor [B, T, d_thin].

        Returns:
            Output tensor [B, T, d_thin].
        """
        # Attention sub-layer with inner residual
        x = x + self.attn(x)

        # MLP sub-layer with inner residual
        gate = self.mlp_gate(x)
        up = self.mlp_up(x)
        mlp_out = self.mlp_down(F.gelu(gate) * up)
        x = x + mlp_out

        return x


# ---------------------------------------------------------------------------
# DeltaNetHead — DeltaNet attention for thin blocks
# ---------------------------------------------------------------------------

class DeltaNetHead(nn.Module):
    """GatedDeltaNet attention head for thin blocks (Yang et al., ICLR 2025).

    Implements the gated linear attention recurrence:
        h_t = Φ(a_t) ⊙ h_{t-1} + b_t ⊙ k_t
        y_t = W_o(h_t + v_t)

    where Φ is a diagonal state transition (learned decay), and a, b, k, v
    are learned projections. This gives O(T) complexity instead of O(T²)
    for standard SDPA.

    Parameters:
        d_model: Model dimension.
        n_heads: Number of attention heads.
        d_head: Head dimension.
        rms_eps: RMSNorm epsilon.
    """

    def __init__(
        self,
        d_model: int,
        n_heads: int,
        d_head: int,
        rms_eps: float = 1e-6,
    ):
        super().__init__()
        self.d_model = d_model
        self.n_heads = max(1, n_heads)
        self.d_head = d_head
        self.head_dim = d_model // self.n_heads

        # GatedDeltaNet projections (3x: a, b, k, plus v for readout)
        # a_t: gate/state transition (scalar per head)
        # b_t: input gate (per head)
        # k_t: key (per head)
        # v_t: value (per head)
        self.w_a = nn.Linear(d_model, n_heads * d_head, bias=False)
        self.w_b = nn.Linear(d_model, n_heads * d_head, bias=False)
        self.w_k = nn.Linear(d_model, n_heads * d_head, bias=False)
        self.w_v = nn.Linear(d_model, n_heads * d_head, bias=False)
        self.wo = nn.Linear(n_heads * d_head, d_model, bias=False)

        self.norm = nn.RMSNorm(d_model, eps=rms_eps)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """Forward pass with GatedDeltaNet recurrence.

        Args:
            x: Input tensor [B, T, d_model].

        Returns:
            Output tensor [B, T, d_model].
        """
        B, T, _ = x.shape
        h = self.n_heads
        d = self.d_head

        # Project to a, b, k, v
        a = self.w_a(x).view(B, T, h, d)  # [B, T, h, d] — state transition
        b = self.w_b(x).view(B, T, h, d)  # [B, T, h, d] — input gate
        k = self.w_k(x).view(B, T, h, d)  # [B, T, h, d] — key
        v = self.w_v(x).view(B, T, h, d)  # [B, T, h, d] — value

        # Apply log-sigmoid to a for stable decay: φ(a_t) in (0, 1)
        phi = torch.sigmoid(a)  # [B, T, h, d]

        # GatedDeltaNet recurrence:
        # h_t = φ(a_t) ⊙ h_{t-1} + b_t ⊙ k_t
        # y_t = W_o(h_t + v_t)
        # We accumulate in O(T) using a running sum.
        h_state = torch.zeros(B, h, d, device=x.device, dtype=x.dtype)  # [B, h, d]

        # Vectorized across time: use cumsum trick
        # Let m_t = prod_{j=1}^{t-1} φ(a_j) (cumulative product of decays)
        # Then h_t = m_t * (h_0 + sum_{j=1}^{t-1} (b_j ⊙ k_j) / m_j)
        # This is the standard prefix-scan for linear attention.
        #
        # For simplicity and numerical stability, we use a chunked approach:
        # Process in chunks of 64 tokens to avoid overflow in cumprod.
        chunk_size = 64
        nc = (T + chunk_size - 1) // chunk_size

        outputs = []
        h_state = torch.zeros(B, h, d, device=x.device, dtype=x.dtype)

        for c in range(nc):
            t_start = c * chunk_size
            t_end = min(t_start + chunk_size, T)
            chunk_t = t_end - t_start

            phi_c = phi[:, t_start:t_end]  # [B, chunk_t, h, d]
            b_c = b[:, t_start:t_end]
            k_c = k[:, t_start:t_end]
            v_c = v[:, t_start:t_end]

            # Cumulative product of phi along time axis
            phi_cum = torch.cumprod(phi_c, dim=1)  # [B, chunk_t, h, d]
            # Add identity for t=0
            phi_cum = torch.cat([torch.ones(B, 1, h, d, device=x.device, dtype=x.dtype), phi_cum[:, :-1]], dim=1)

            # Normalize: m_j / m_t for each j <= t
            # m_t / m_j = prod_{k=j}^{t-1} phi_k
            # We compute: h_t = sum_{j=1}^{t} (m_t / m_j) * b_j * k_j + m_t * h_0
            # = m_t * (h_0 + sum_{j=1}^{t} (b_j * k_j) / m_j)

            # Accumulator: sum_{j=1}^{t} (b_j * k_j) / m_j
            inv_phi = 1.0 / (phi_cum + 1e-8)
            acc = (b_c * k_c) * inv_phi  # [B, chunk_t, h, d]
            acc_cumsum = torch.cumsum(acc, dim=1)  # [B, chunk_t, h, d]

            # h_t = phi_cum * (h_state + acc_cumsum)
            h_out = phi_cum * (h_state[None, :, None, :] + acc_cumsum)  # [B, chunk_t, h, d]

            # Output: h_t + v_t, then project
            out_chunk = (h_out + v_c).view(B, chunk_t, h * d)  # [B, chunk_t, h*d]
            outputs.append(out_chunk)

            # Update state for next chunk
            h_state = phi_cum[:, -1] * (h_state + acc_cumsum[:, -1])  # [B, h, d]

        out = torch.cat(outputs, dim=1)  # [B, T, h*d]
        return self.norm(self.wo(out))


# ---------------------------------------------------------------------------
# ThinSWA — Sliding Window Attention for thin blocks
# ---------------------------------------------------------------------------

class ThinSWA(nn.Module):
    """Sliding Window Attention for thin blocks.

    Parameters:
        d_model: Model dimension.
        n_heads: Number of attention heads.
        d_head: Head dimension.
        window: Sliding window size (0 = full attention).
        rms_eps: RMSNorm epsilon.
    """

    def __init__(
        self,
        d_model: int,
        n_heads: int,
        d_head: int,
        window: int = 256,
        rms_eps: float = 1e-6,
    ):
        super().__init__()
        self.d_model = d_model
        self.n_heads = n_heads
        self.d_head = d_head
        self.window = window

        # Projections
        self.wq = nn.Linear(d_model, n_heads * d_head, bias=False)
        self.wk = nn.Linear(d_model, n_heads * d_head, bias=False)
        self.wv = nn.Linear(d_model, n_heads * d_head, bias=False)
        self.wo = nn.Linear(n_heads * d_head, d_model, bias=False)

        self.norm = nn.RMSNorm(d_model, eps=rms_eps)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """Forward pass with sliding window attention.

        Args:
            x: Input tensor [B, T, d_model].

        Returns:
            Output tensor [B, T, d_model].
        """
        B, T, _ = x.shape

        # Project to q, k, v
        q = self.wq(x).view(B, T, self.n_heads, self.d_head).transpose(1, 2)
        k = self.wk(x).view(B, T, self.n_heads, self.d_head).transpose(1, 2)
        v = self.wv(x).view(B, T, self.n_heads, self.d_head).transpose(1, 2)

        if self.window > 0:
            # Build sliding window mask
            mask = self._build_swa_mask(T, T, self.window)
            attn = F.scaled_dot_product_attention(
                q, k, v, attn_mask=mask, is_causal=False
            )
        else:
            attn = F.scaled_dot_product_attention(q, k, v)

        # Output projection
        out = attn.transpose(1, 2).reshape(B, T, self.n_heads * self.d_head)
        return self.norm(self.wo(out))

    @staticmethod
    def _build_swa_mask(seq_len: int, kv_len: int, window: int) -> torch.Tensor:
        """Build sliding window causal mask.

        Args:
            seq_len: Sequence length.
            kv_len: Key-value sequence length.
            window: Sliding window size.

        Returns:
            Boolean mask [seq_len, kv_len] where True = attend.
        """
        # Create a mask where position i can attend to positions
        # in [max(0, i - window + 1), i]
        indices = torch.arange(kv_len).unsqueeze(0).expand(seq_len, kv_len)
        positions = torch.arange(seq_len).unsqueeze(1).expand(seq_len, kv_len)
        mask = (indices >= positions - window + 1) & (indices <= positions)
        return mask


# ---------------------------------------------------------------------------
# SparseDispatch — gather/route/scatter for MoL
# ---------------------------------------------------------------------------

class SparseDispatch(nn.Module):
    """Sparse dispatch for Mixture of Layers.

    Gathers routed tokens, runs them through thin blocks, and scatters
    results back. Uses top-k routing for sparsity.

    Parameters:
        d_model: Original model dimension.
        d_thin: Reduced dimensionality for thin blocks.
        n_blocks: Number of parallel thin blocks (K).
        k_active: Number of active blocks per token (k).
    """

    def __init__(
        self,
        d_model: int,
        d_thin: int,
        n_blocks: int = 4,
        k_active: int = 1,
    ):
        super().__init__()
        self.d_model = d_model
        self.d_thin = d_thin
        self.n_blocks = n_blocks
        self.k_active = k_active

        # Down-projection: d_model -> d_thin
        self.down_proj = nn.Linear(d_model, d_thin, bias=False)
        # Up-projection: d_thin -> d_model
        self.up_proj = nn.Linear(d_thin, d_model, bias=False)
        # Router: d_model -> n_blocks
        self.router = nn.Linear(d_model, n_blocks, bias=False)

    def forward(
        self,
        x: torch.Tensor,
        thin_blocks: list[nn.Module],
    ) -> torch.Tensor:
        """Sparse dispatch forward pass (vectorized).

        Args:
            x: Input tensor [B, T, d_model].
            thin_blocks: List of K thin blocks to route through.

        Returns:
            Output tensor [B, T, d_model].
        """
        B, T, _ = x.shape

        # Router: compute routing weights
        router_logits = self.router(x)  # [B, T, K]
        router_weights = F.softmax(router_logits, dim=-1)  # [B, T, K]

        # Top-k selection
        k = min(self.k_active, self.n_blocks)
        top_k_weights, top_k_indices = torch.topk(router_weights, k, dim=-1)
        # top_k_weights: [B, T, k], top_k_indices: [B, T, k]

        # Down-project
        x_thin = self.down_proj(x)  # [B, T, d_thin]

        # Vectorized: for each active block index, gather tokens and accumulate
        # Accumulate in d_thin space, then up-project at the end
        accumulated = torch.zeros(B, T, self.d_thin, dtype=x.dtype, device=x.device)

        for i in range(k):
            block_idx = top_k_indices[..., i]  # [B, T]
            weight = top_k_weights[..., i:i+1]  # [B, T, 1]

            # Vectorized: process all tokens for each block
            for b_id in range(self.n_blocks):
                mask = block_idx == b_id  # [B, T] boolean
                if not mask.any():
                    continue
                # Gather tokens for this block: [n_tokens, d_thin]
                tokens = x_thin[mask]  # [n_tokens, d_thin]
                # Run through thin block (expects [B, T, d_thin])
                out = thin_blocks[b_id](tokens.view(-1, 1, self.d_thin))  # [n_tokens, 1, d_thin]
                # Scatter back with weights: multiply weight BEFORE scattering
                out = out.view(-1, self.d_thin)  # [n_tokens, d_thin]
                weight_for_tokens = weight[mask]  # [n_tokens, 1]
                weighted_out = weight_for_tokens * out  # [n_tokens, d_thin]
                block_out = torch.zeros(B, T, self.d_thin, dtype=weighted_out.dtype, device=weighted_out.device)
                block_out[mask] = weighted_out
                accumulated += block_out

        # Up-project
        return self.up_proj(accumulated)


# ---------------------------------------------------------------------------
# SplitStage — single MoL stage with top-k routing
# ---------------------------------------------------------------------------

class SplitStage(nn.Module):
    """Single Mixture of Layers stage.

    Runs K thin blocks, selects top-k via router, and combines outputs
    with outer residual.

    The architecture follows arXiv:2605.09516, eq. 3:
      r = x + W_up * f_topk(W_down * x)

    where f_topk is the weighted average of the k active thin blocks.

    Parameters:
        d_model: Original model dimension.
        d_thin: Reduced dimensionality for thin blocks.
        n_blocks: Number of parallel thin blocks (K).
        k_active: Number of active blocks per token (k).
        d_ff: Feed-forward hidden dimension for thin blocks.
        window: Sliding window size for SWA (0 = full attention).
        use_delta: If True, use DeltaNet in thin blocks.
        rms_eps: RMSNorm epsilon.
        load_balancing_coef: Coefficient for CV² load balancing loss.
    """

    def __init__(
        self,
        d_model: int,
        d_thin: int,
        n_blocks: int = 4,
        k_active: int = 1,
        d_ff: int = 512,
        window: int = 256,
        use_delta: bool = False,
        rms_eps: float = 1e-6,
        load_balancing_coef: float = 0.01,
    ):
        super().__init__()
        self.d_model = d_model
        self.d_thin = d_thin
        self.n_blocks = n_blocks
        self.k_active = k_active
        self.load_balancing_coef = load_balancing_coef

        # Build thin blocks
        self.thin_blocks = nn.ModuleList([
            ThinBlock(
                d_thin=d_thin,
                n_heads=d_thin // 64,  # ~64 d_head per head
                d_ff=d_ff,
                window=window,
                use_delta=use_delta,
                rms_eps=rms_eps,
            )
            for _ in range(n_blocks)
        ])

        # Sparse dispatch
        self.dispatch = SparseDispatch(
            d_model=d_model,
            d_thin=d_thin,
            n_blocks=n_blocks,
            k_active=k_active,
        )

        # Load balancing loss (CV² on router weights)
        self.lb_loss = torch.tensor(0.0)

    def forward(self, x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        """Forward pass with load balancing loss.

        Args:
            x: Input tensor [B, T, d_model].

        Returns:
            Tuple of (output, load_balancing_loss).
        """
        output = self.dispatch(x, self.thin_blocks)

        # Compute load balancing loss (CV² on router weights)
        # This encourages uniform usage of all blocks
        router_logits = self.dispatch.router(x)  # [B, T, K]
        router_weights = F.softmax(router_logits, dim=-1)  # [B, T, K]

        # Mean usage per block across batch and time
        usage = router_weights.mean(dim=(0, 1))  # [K]
        mean_usage = usage.mean()
        lb_loss = (usage / (mean_usage + 1e-8)).pow(2).mean() - 1.0

        self.lb_loss = lb_loss

        return x + output, lb_loss

    def extra_repr(self) -> str:
        return (
            f"d_model={self.d_model}, d_thin={self.d_thin}, "
            f"n_blocks={self.n_blocks}, k_active={self.k_active}"
        )


# ---------------------------------------------------------------------------
# SplitStageHybrid — shared softmax + routed DeltaNet blocks
# ---------------------------------------------------------------------------

class SplitStageHybrid(SplitStage):
    """Hybrid Mixture of Layers stage.

    Combines a shared softmax attention block (always active) with
    routed DeltaNet blocks (sparse dispatch). This is the recommended
    configuration from the paper for best performance.

    Parameters:
        d_model: Original model dimension.
        d_thin: Reduced dimensionality for thin blocks.
        n_blocks: Number of parallel thin blocks (K).
        k_active: Number of active blocks per token (k).
        d_ff: Feed-forward hidden dimension for thin blocks.
        window: Sliding window size for SWA (0 = full attention).
        n_shared: Number of shared softmax blocks (S).
        rms_eps: RMSNorm epsilon.
        load_balancing_coef: Coefficient for CV² load balancing loss.
    """

    def __init__(
        self,
        d_model: int,
        d_thin: int,
        n_blocks: int = 4,
        k_active: int = 1,
        d_ff: int = 512,
        window: int = 256,
        n_shared: int = 1,
        rms_eps: float = 1e-6,
        load_balancing_coef: float = 0.01,
    ):
        super().__init__(
            d_model=d_model,
            d_thin=d_thin,
            n_blocks=n_blocks,
            k_active=k_active,
            d_ff=d_ff,
            window=window,
            use_delta=True,  # Routed blocks use DeltaNet
            rms_eps=rms_eps,
            load_balancing_coef=load_balancing_coef,
        )

        self.n_shared = n_shared

        # Shared softmax blocks (always active) — operate at d_model width
        self.shared_blocks = nn.ModuleList([
            ThinBlock(
                d_thin=d_model,  # shared blocks use full model width
                n_heads=max(1, d_model // 64),
                d_ff=d_ff,
                window=window,
                use_delta=False,  # Shared blocks use SWA
                rms_eps=rms_eps,
            )
            for _ in range(n_shared)
        ])

    def forward(
        self,
        x: torch.Tensor,
        mask: Optional[torch.Tensor] = None,
        doc: Optional[torch.Tensor] = None,
    ) -> tuple[torch.Tensor, torch.Tensor]:
        """Forward pass with shared blocks + routed DeltaNet.

        Follows arXiv:2605.09516 architecture:
          1. Run x through shared softmax blocks (dense, always active).
          2. Apply the inner residual: x_shared = x + shared(x).
          3. Run x_shared through routed DeltaNet blocks (sparse dispatch).
          4. Apply outer residual: x + dispatch(x_shared).

        This chains shared → routed instead of running both on raw x.

        Args:
            x: Input tensor [B, T, d_model].
            mask: Attention mask (unused, for Block compatibility).
            doc: Document IDs (unused, for Block compatibility).

        Returns:
            Tuple of (output, load_balancing_loss).
        """
        # 1. Shared softmax blocks (always active) — operate at d_model width
        for shared in self.shared_blocks:
            try:
                x = x + shared(x, mask)
            except TypeError:
                x = x + shared(x)

        # 2. Routed DeltaNet blocks (sparse) — dispatch on the shared output
        # Re-run dispatch without the outer residual that SplitStage adds
        output = self.dispatch(x, self.thin_blocks)

        # 3. Outer residual: x + dispatch_output
        # Compute load balancing loss from router
        router_logits = self.dispatch.router(x)
        router_weights = F.softmax(router_logits, dim=-1)
        usage = router_weights.mean(dim=(0, 1))
        mean_usage = usage.mean()
        lb_loss = (usage / (mean_usage + 1e-8)).pow(2).mean() - 1.0
        self.lb_loss = lb_loss

        return x + output, lb_loss


# ---------------------------------------------------------------------------
# Utility functions
# ---------------------------------------------------------------------------

def count_mol_params(d_model: int, d_thin: int, n_blocks: int, k_active: int, d_ff: int) -> dict[str, int]:
    """Count parameters in a MoL stage.

    Args:
        d_model: Original model dimension.
        d_thin: Reduced dimensionality for thin blocks.
        n_blocks: Number of parallel thin blocks (K).
        k_active: Number of active blocks per token (k).
        d_ff: Feed-forward hidden dimension for thin blocks.

    Returns:
        Dictionary with parameter counts.
    """
    # Thin block parameters (per block)
    # Norms: 2 * d_thin
    # Attention: 4 * d_thin^2 (wq, wk, wv, wo)
    # MLP: 3 * d_thin * d_ff (gate, up, down)
    params_per_block = 2 * d_thin + 4 * d_thin * d_thin + 3 * d_thin * d_ff

    # Total thin block params
    thin_params = n_blocks * params_per_block

    # Projection + router params
    proj_params = 2 * d_model * d_thin  # down + up
    router_params = d_model * n_blocks

    total = thin_params + proj_params + router_params

    return {
        "thin_blocks": thin_params,
        "projections": proj_params,
        "router": router_params,
        "total": total,
    }


def compare_mol_vs_dense(d_model: int, n_layers: int, d_thin: int, n_blocks: int, k_active: int, d_ff: int) -> dict[str, float]:
    """Compare MoL stage parameters vs dense block parameters.

    Args:
        d_model: Model dimension.
        n_layers: Number of layers.
        d_thin: Reduced dimensionality.
        n_blocks: Number of thin blocks.
        k_active: Active blocks per token.
        d_ff: Feed-forward dimension.

    Returns:
        Dictionary with parameter ratios.
    """
    # Dense block: 2 norms + 4*proj(d_model^2) + 3*FFN(d_model*d_ff)
    dense_params = 2 * d_model + 4 * d_model * d_model + 3 * d_model * d_ff

    # MoL stage params: K thin blocks + projections + router
    params_per_block = 2 * d_thin + 4 * d_thin * d_thin + 3 * d_thin * d_ff
    mol_params = n_blocks * params_per_block + 2 * d_model * d_thin + d_model * n_blocks

    # Storage ratio
    storage_ratio = mol_params / dense_params

    # Active params per token (only k_active blocks active)
    active_params = k_active * params_per_block + 2 * d_model * d_thin + d_model * n_blocks
    active_ratio = active_params / dense_params

    return {
        "storage_ratio": storage_ratio,
        "active_ratio": active_ratio,
        "speedup_estimate": 1.0 / active_ratio,
    }
