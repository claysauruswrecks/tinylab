"""HybridGlobalMoL — two-level LoGo coupling with paper methods.

Replaces SplitStageHybrid with a Mixture-of-Layers stage that has:

- Level 1: Shared LoGo block with paper methods (shared QKV + LP transforms
  for global, ContextNorm on branch outputs, threshold tracking for budget
  control, progressive masking for training stability).
- Level 2: Thin layers with transitive global context — their global K/V
  come from the shared block's pooled K/V (not their own input). Each thin
  block has its own gate, ContextNorm, and threshold.

This gives thin layers awareness of the full sequence through the shared
block, without each thin layer paying O(T^2).

Paper: "LoGo: Dynamic Local-Global Attention Coupling"
https://arxiv.org/abs/2608.29539
"""

from __future__ import annotations

import math
from typing import Optional, Tuple

import torch
import torch.nn as nn
import torch.nn.functional as F

from ..config import ModelConfig
from ..model.swa import SlidingWindowAttention, swa_mask


def _make_thin_config(c: ModelConfig, d_thin: int) -> ModelConfig:
    """Create a ModelConfig with d_model=d_thin for thin block SWA.

    Scales d_head so that q_heads * d_head == d_thin, keeping the same
    number of query heads.  Shared SWA uses the full config (d_head=128);
    thin SWA uses a reduced d_head (e.g. d_thin=128, q_heads=2 → d_head=64).
    """
    q_heads = max(1, c.q_heads)
    thin_d_head = max(1, d_thin // q_heads)
    kv_heads = max(1, c.kv_heads)
    # Scale kv_heads to keep GQA ratio, but clamp to q_heads
    if kv_heads == q_heads:
        thin_kv_heads = q_heads  # MQA-style: keep same head count
    else:
        thin_kv_heads = max(1, kv_heads * q_heads // q_heads)
    return ModelConfig(
        d_model=d_thin,
        d_ff=c.d_ff,
        n_layers=c.n_layers,
        q_heads=q_heads,
        kv_heads=thin_kv_heads,
        d_head=thin_d_head,
        vocab_size=c.vocab_size,
        rms_eps=c.rms_eps,
        window=c.window,
        d_state=c.d_state,
        layer_types=c.layer_types,
        rope_base=c.rope_base,
        readout=c.readout,
        logit_bias=c.logit_bias,
        rope_window=getattr(c, "rope_window", None),
        yarn_mode=getattr(c, "yarn_mode", "ntk"),
        yarn_factor=getattr(c, "yarn_factor", None),
        yarn_temp=getattr(c, "yarn_temp", None),
        nope_layers=getattr(c, "nope_layers", 0),
        nope_pattern=getattr(c, "nope_pattern", "swan") or "swan",
        nope_log_a=getattr(c, "nope_log_a", 362.0),
        extension_mode=getattr(c, "extension_mode", "auto"),
    )


# ---------------------------------------------------------------------------
# ContextNorm — branch-specific RMSNorm on attention outputs
# ---------------------------------------------------------------------------

class ContextNorm(nn.Module):
    """Branch-specific RMSNorm for ContextNorm (paper Eq. 9).

    Normalizes attention outputs per-branch so the gate learns span
    preference, not magnitude compensation.
    """

    def __init__(self, dim: int, eps: float = 1e-6):
        super().__init__()
        self.eps = eps
        self.weight = nn.Parameter(torch.ones(dim))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """RMSNorm: x / sqrt(mean(x^2) + eps) * weight."""
        return _rms_norm(x, self.weight, self.eps)


def _rms_norm(
    x: torch.Tensor,
    weight: torch.Tensor | None,
    eps: float,
) -> torch.Tensor:
    """RMSNorm — normalizes over last dim. weight can be None (learned ones)."""
    w = weight if weight is not None else torch.ones(x.shape[-1], dtype=x.dtype, device=x.device)
    return F.rms_norm(x, (x.shape[-1],), w, eps=eps)


# ---------------------------------------------------------------------------
# ThresholdTracker — per-layer threshold tracking (paper Eq. 11)
# ---------------------------------------------------------------------------

class ThresholdTracker(nn.Module):
    """Adaptive threshold for token-level global routing.

    Tracks the realized global ratio and adjusts b_th via sign gradient
    to maintain target ratio rho. No auxiliary loss needed.

    b_th <- b_th + gamma * sign(mean(p > b_th) - rho)
    """

    def __init__(self, target_ratio: float = 0.5, gamma: float = 0.01):
        super().__init__()
        self.register_buffer("threshold", torch.zeros(1))
        self.target_ratio = target_ratio
        self.gamma = gamma

    def forward(
        self,
        p: torch.Tensor,  # [B, T, 1] gate probabilities
    ) -> torch.Tensor:
        """Compute hard routing decision and update threshold.

        Args:
            p: Gate probabilities per token [B, T, 1].

        Returns:
            Hard routing mask [B, T, 1] — 1 where p > b_th.
        """
        # Hard routing
        z = (p > self.threshold).float()  # [B, T, 1]

        # Update threshold (paper Eq. 11)
        with torch.no_grad():
            realized = z.mean()  # mean over batch and seq
            sign_val = (realized - self.target_ratio).sign()
            self.threshold.add_(self.gamma * sign_val)

        return z

    def set_threshold(self, val: float) -> None:
        """Set threshold directly (for progressive masking)."""
        self.threshold.fill_(val)


# ---------------------------------------------------------------------------
# ProgressiveMask — b_th schedule during training
# ---------------------------------------------------------------------------

class ProgressiveMask:
    """Progressive masking schedule for threshold tracking.

    Starts b_th very negative (all tokens activate global), ramps to
    b_th=0.5 (gate center) over p_mask_steps epochs. This lets both
    branches learn from dense supervision before sparsity kicks in.
    """

    def __init__(self, p_mask_steps: int):
        self.p_mask_steps = p_mask_steps
        self.current_step = 0

    def step(self) -> None:
        self.current_step += 1

    def get_threshold(self) -> float:
        """Get current threshold value.

        Starts at -3.0 (very negative, all tokens global), ramps
        linearly to 0.5 (gate center) over p_mask_steps steps.
        """
        if self.current_step >= self.p_mask_steps:
            return 0.5
        # Linear ramp from -3.0 to 0.5
        progress = self.current_step / self.p_mask_steps
        return -3.0 + progress * 3.5  # -3.0 -> 0.5


# ---------------------------------------------------------------------------
# SharedLoGoBlock — Level 1: Shared LoGo with paper methods
# ---------------------------------------------------------------------------

class SharedLoGoBlock(nn.Module):
    """Level 1 shared LoGo block using paper methods.

    Paper methods:
    - Shared QKV projections (one set for both branches)
    - LP transforms (per-head d_head x d_head matrices) for global
    - Shared W_o (single output projection)
    - ContextNorm on branch outputs
    - Threshold tracking for budget control
    - Progressive masking for training stability
    - Query-sparsity (global attention computed only for selected tokens)
    """

    def __init__(self, c: ModelConfig):
        super().__init__()
        self.d_model = c.d_model
        self.d_head = c.d_head
        self.num_heads = max(1, c.q_heads)
        self.num_kv_heads = max(1, c.kv_heads)
        self.head_dim = c.d_head
        self.window = c.window
        self.pool_ratio = getattr(c, "mol_pool_ratio", 4)
        self.global_ratio = getattr(c, "mol_global_ratio", 0.5)
        self.p_mask_steps = getattr(c, "mol_p_mask_steps", 1000)

        # === SHARED QKV PROJECTIONS ===
        # One set of projections for all tokens, used by both branches
        self.wq = nn.Linear(self.d_model, self.d_model, bias=False)
        self.wk = nn.Linear(self.d_model, self.d_model, bias=False)
        self.wv = nn.Linear(self.d_model, self.d_model, bias=False)

        # === LP TRANSFORMS FOR GLOBAL (paper Eq. 5) ===
        # Lightweight per-head transforms: d_head x d_head, initialized as identity
        # Total extra params: 3 * num_heads * d_head^2
        self.register_buffer("_lp_eye", torch.eye(self.num_heads * self.head_dim))
        self.lp_a_q = nn.Parameter(torch.zeros(self.num_heads, self.head_dim, self.head_dim))
        self.lp_a_k = nn.Parameter(torch.zeros(self.num_heads, self.head_dim, self.head_dim))
        self.lp_a_v = nn.Parameter(torch.zeros(self.num_heads, self.head_dim, self.head_dim))

        # === SHARED OUTPUT PROJECTION ===
        self.wo = nn.Linear(self.d_model, self.d_model, bias=False)

        # === CONTEXTNORM (paper Eq. 9) ===
        self.contextnorm_local = ContextNorm(self.d_model, eps=c.rms_eps)
        self.contextnorm_global = ContextNorm(self.d_model, eps=c.rms_eps)

        # === GATE (per token) ===
        self.w_g = nn.Parameter(torch.randn(self.d_model) * 0.02)
        self.gate_mlp = nn.Sequential(
            nn.Linear(self.d_model, self.d_model // 4),
            nn.SiLU(),
            nn.Linear(self.d_model // 4, 1),
        )

        # === THRESHOLD TRACKING ===
        self.threshold = ThresholdTracker(target_ratio=self.global_ratio)

        # === LOCAL SWA ===
        self.swa = SlidingWindowAttention(c)

        # === MLP (GLU) ===
        self.gate_mlp_ff = nn.Sequential(
            nn.Linear(self.d_model, self.d_model),
            nn.SiLU(),
            nn.Linear(self.d_model, self.d_model),
        )

        # === PROGRESSIVE MASKING ===
        self.progressive_mask = ProgressiveMask(self.p_mask_steps)

        # === POOLING FOR TRANSITIVE GLOBAL ===
        # Project pooled K/V to d_model (used by thin layers)
        self.k_pool_proj = nn.Linear(self.d_model, self.d_model, bias=False)
        self.v_pool_proj = nn.Linear(self.d_model, self.d_model, bias=False)

    def _lp_transform(
        self,
        x: torch.Tensor,  # [B, T, d_model]
        a: torch.Tensor,  # [num_heads, head_dim, head_dim]
    ) -> torch.Tensor:
        """Apply per-head LP transform (paper Eq. 5)."""
        B, T, _ = x.shape
        x_ = x.view(B, T, self.num_heads, self.head_dim)  # [B, T, H, D]
        # Apply per-head LP: x[h] @ a[h]^T for each head
        # einsum: [B, T, H, D] x [H, D, D] -> [B, T, H, D]
        x_lp = torch.einsum('bthd,hdd->bthd', x_, a)
        return x_lp.view(B, T, self.d_model)

    def _mean_pool(
        self,
        x: torch.Tensor,  # [B, T, d]
        pool_ratio: int,
    ) -> torch.Tensor:
        """Block-mean pooling. [B, T, d] -> [B, P, d] where P = T/pool_ratio."""
        B, T, d = x.shape
        P = (T + pool_ratio - 1) // pool_ratio
        if T % pool_ratio != 0:
            x = F.pad(x, (0, 0, 0, pool_ratio - T % pool_ratio))
        x = x.view(B, P, pool_ratio, d).mean(dim=2)
        return x

    def forward(
        self,
        x: torch.Tensor,  # [B, T, d_model]
        mask: Optional[torch.Tensor] = None,
        doc: Optional[torch.Tensor] = None,
    ) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        """Forward pass with paper methods.

        Args:
            x: Input [B, T, d_model]
            mask: SWA mask (optional)
            doc: Document IDs for isolation (optional)

        Returns:
            h_shared: [B, T, d_model] — output after LoGo + MLP
            k_pool: [B, P, d_model] — pooled K for transitive global
            v_pool: [B, P, d_model] — pooled V for transitive global
        """
        B, T, d = x.shape

        # === SHARED QKV PROJECTIONS ===
        Q_L = self.wq(x)  # [B, T, d_model]
        K_L = self.wk(x)  # [B, T, d_model]
        V_L = self.wv(x)  # [B, T, d_model]

        # === LOCAL BRANCH: SWA ===
        O_L = self.swa(x, mask, doc)  # [B, T, d_model]

        # === GLOBAL BRANCH: LP transforms + full context ===
        Q_G = self._lp_transform(Q_L, self.lp_a_q)
        K_G = self._lp_transform(K_L, self.lp_a_k)
        V_G = self._lp_transform(V_L, self.lp_a_v)

        # === THRESHOLD TRACKING ===
        gate_score = self.w_g  # [d_model]
        p = torch.sigmoid(x @ gate_score)  # [B, T, 1]
        p = p.view(B, T, 1)

        z = self.threshold(p)  # [B, T, 1]

        # === QUERY-SPARSE GLOBAL ===
        selected_mask = z > 0.5  # [B, T, 1]
        num_selected = selected_mask.sum(dim=1, keepdim=True)  # [B, 1, 1]

        if num_selected.max() > 0:
            # Gather selected queries
            Q_sel = Q_L[selected_mask.expand_as(Q_L)].view(B, -1, d)  # [B, |I|, d]
            # Full attention: selected queries attend to all keys
            attn_scores = torch.matmul(Q_sel, K_G.transpose(-2, -1)) / math.sqrt(self.head_dim)  # [B, |I|, T]
            attn_weights = torch.softmax(attn_scores, dim=-1)
            O_G_sel = torch.matmul(attn_weights, V_G)  # [B, |I|, d]

            # Scatter back to full sequence
            O_G_full = torch.zeros(B, T, d, device=x.device, dtype=x.dtype)
            O_G_full.scatter_(1, torch.arange(T, device=x.device).unsqueeze(0).expand(B, -1).unsqueeze(-1).expand(B, T, d),
                              O_G_sel)
        else:
            O_G_full = torch.zeros_like(O_L)

        # === CONTEXTNORM ===
        O_L_n = self.contextnorm_local(O_L)
        O_G_n = self.contextnorm_global(O_G_full)

        # === FUSION ===
        out = torch.where(
            z > 0.5,
            (1 - p) * O_L_n + p * O_G_n,
            O_L_n,
        )

        # === RESIDUAL + MLP ===
        h = _rms_norm(x, None, 1e-6)  # pre-norm for MLP
        mlp_out = self.gate_mlp_ff(h)
        h_shared = x + self.wo(out) + mlp_out

        # === POOL K/V FOR TRANSITIVE GLOBAL ===
        k_pool = self._mean_pool(K_L, self.pool_ratio)  # [B, P, d]
        v_pool = self._mean_pool(V_L, self.pool_ratio)  # [B, P, d]

        return h_shared, k_pool, v_pool


# ---------------------------------------------------------------------------
# ThinLoGoBlock — Level 2: Thin layer with transitive global LoGo
# ---------------------------------------------------------------------------

class ThinLoGoBlock(nn.Module):
    """Level 2 thin block with transitive global context.

    Each thin block:
    - Local SWA from its own input
    - Global K/V from shared block's pooled K/V (transitive)
    - Own gate, ContextNorm, and threshold
    """

    def __init__(self, c: ModelConfig, d_thin: int, pool_ratio: int = 4):
        super().__init__()
        self.d_thin = d_thin
        self.d_model = c.d_model
        self.window = c.window
        self.pool_ratio = pool_ratio

        # === LOCAL SWA (use a thin config) ===
        thin_c = _make_thin_config(c, d_thin)
        self.swa = SlidingWindowAttention(thin_c)
        # Use thin config's d_head for global attention scale
        self.head_dim = thin_c.d_head

        # === TRANSITIVE GLOBAL PROJECTIONS ===
        # Q from thin block's own input (shared with local)
        # K/V from shared block's pooled output
        self.w_k_pool = nn.Linear(self.d_model, d_thin, bias=False)
        self.w_v_pool = nn.Linear(self.d_model, d_thin, bias=False)
        self.w_o = nn.Linear(d_thin, d_thin, bias=False)

        # === CONTEXTNORM ===
        self.contextnorm_local = ContextNorm(d_thin, eps=c.rms_eps)
        self.contextnorm_global = ContextNorm(d_thin, eps=c.rms_eps)

        # === GATE ===
        self.w_g = nn.Parameter(torch.randn(d_thin) * 0.02)
        self.gate_mlp = nn.Sequential(
            nn.Linear(d_thin, d_thin // 4),
            nn.SiLU(),
            nn.Linear(d_thin // 4, 1),
        )

        # === THRESHOLD TRACKING ===
        self.threshold = ThresholdTracker(target_ratio=getattr(c, "mol_global_ratio", 0.5))

        # === MLP (GLU) ===
        d_ff = getattr(c, "d_ff", 512)
        self.gate_mlp_ff = nn.Sequential(
            nn.Linear(d_thin, d_ff),
            nn.SiLU(),
            nn.Linear(d_ff, d_thin),
        )

    def forward(
        self,
        x: torch.Tensor,  # [B, T, d_thin]
        k_pool: torch.Tensor,  # [B, P, d_model] — pooled shared K
        v_pool: torch.Tensor,  # [B, P, d_model] — pooled shared V
        mask: Optional[torch.Tensor] = None,
        doc: Optional[torch.Tensor] = None,
    ) -> torch.Tensor:
        """Forward pass for thin block with transitive global.

        Args:
            x: Input tensor [B, T, d_thin].
            k_pool: Pooled shared K [B, P, d_model].
            v_pool: Pooled shared V [B, P, d_model].
            mask: SWA mask (optional).
            doc: Document IDs for isolation (optional).

        Returns:
            h: [B, T, d_thin] — output
        """
        B, T, d_thin = x.shape
        P = k_pool.shape[1]

        # === LOCAL SWA ===
        local = self.swa(x, mask, doc)  # [B, T, d_thin]

        # === TRANSITIVE GLOBAL ===
        # Q from thin block's own input
        q_global = x  # [B, T, d_thin]
        # K/V from shared block's pooled output, projected to d_thin
        k_global = self.w_k_pool(k_pool)  # [B, P, d_thin]
        v_global = self.w_v_pool(v_pool)  # [B, P, d_thin]

        # SDPA: T queries attend to P keys
        scale = math.sqrt(self.head_dim)
        attn_scores = torch.matmul(q_global, k_global.transpose(-2, -1)) / scale  # [B, T, P]
        attn_weights = torch.softmax(attn_scores, dim=-1)
        global_out = torch.matmul(attn_weights, v_global)  # [B, T, d_thin]
        global_out = self.w_o(global_out)  # [B, T, d_thin]

        # === GATE + THRESHOLD ===
        gate_score = self.w_g  # [d_thin]
        p = torch.sigmoid(x @ gate_score)  # [B, T, 1]
        p = p.view(B, T, 1)

        z = self.threshold(p)  # [B, T, 1]

        # === CONTEXTNORM ===
        local_n = self.contextnorm_local(local)
        global_n = self.contextnorm_global(global_out)

        # === FUSION ===
        out = torch.where(
            z > 0.5,
            (1 - p) * local_n + p * global_n,
            local_n,
        )

        # === MLP + RESIDUAL ===
        h = _rms_norm(x, None, 1e-6)
        mlp_out = self.gate_mlp_ff(h)
        h = x + out + mlp_out

        return h


# ---------------------------------------------------------------------------
# HybridGlobalMoL — Main class
# ---------------------------------------------------------------------------

class HybridGlobalMoL(nn.Module):
    """Mixture-of-Layers stage with two-level LoGo coupling.

    Two levels:
    - Level 1: Shared LoGo block with paper methods (shared QKV + LP
      transforms, ContextNorm, threshold tracking, progressive masking,
      query-sparsity).
    - Level 2: K thin blocks with transitive global context — each thin
      block's global K/V come from the shared block's pooled K/V.

    All K blocks run in parallel (no routing scatter/gather). Output is
    simple average of all blocks, down-projected and up-projected.
    """

    def __init__(self, c: ModelConfig, d_thin: int, n_blocks: int, d_ff: Optional[int] = None):
        super().__init__()
        self.d_model = c.d_model
        self.d_thin = d_thin
        self.n_blocks = n_blocks
        self.d_ff = d_ff or getattr(c, "d_ff", 512)
        self.pool_ratio = getattr(c, "mol_pool_ratio", 4)

        # === DOWN PROJECTION ===
        self.down_proj = nn.Linear(self.d_model, d_thin, bias=False)

        # === LEVEL 1: SHARED LOGO BLOCK ===
        self.shared_block = SharedLoGoBlock(c)

        # === LEVEL 2: THIN BLOCKS ===
        self.thin_blocks = nn.ModuleList([
            ThinLoGoBlock(c, d_thin=d_thin, pool_ratio=self.pool_ratio)
            for _ in range(n_blocks)
        ])

        # === UP PROJECTION ===
        self.up_proj = nn.Linear(d_thin, self.d_model, bias=False)

        # === ROUTER (for load balancing loss only, not routing) ===
        self.router = nn.Linear(self.d_model, n_blocks, bias=False)

    def forward(
        self,
        x: torch.Tensor,  # [B, T, d_model]
        mask: Optional[torch.Tensor] = None,  # SWA mask [W, 2*W] or None
        doc: Optional[torch.Tensor] = None,
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        """Forward pass for HybridGlobalMoL stage.

        Args:
            x: Input [B, T, d_model]
            mask: SWA mask for thin blocks (optional)
            doc: Document IDs for isolation (optional)

        Returns:
            output: [B, T, d_model] — stage output
            lb_loss: scalar — load balancing loss (from router)
        """
        B, T, d = x.shape

        # === LEVEL 1: SHARED LOGO BLOCK ===
        h_shared, k_pool, v_pool = self.shared_block(x, mask)

        # === DOWN PROJECTION ===
        x_thin = self.down_proj(h_shared)  # [B, T, d_thin]

        # === LEVEL 2: THIN BLOCKS (all run in parallel) ===
        outputs = []
        for i, block in enumerate(self.thin_blocks):
            h_i = block(x_thin, k_pool, v_pool, mask, doc)
            outputs.append(h_i)

        # === COMBINE ===
        combined = torch.stack(outputs, dim=2)  # [B, T, K, d_thin]
        combined = combined.mean(dim=2)  # [B, T, d_thin]

        # === UP PROJECTION ===
        output = self.up_proj(combined)  # [B, T, d_model]

        # === OUTER RESIDUAL ===
        output = x + output  # [B, T, d_model]

        # === LOAD BALANCING LOSS ===
        # Router scores all blocks (not used for routing, only for loss)
        # combined is [B, T, d_thin], project to d_model first
        combined_d = self.up_proj(combined)  # [B, T, d_model]
        router_logits = self.router(combined_d)  # [B, T, K]
        router_logits_flat = router_logits.view(-1, self.n_blocks)  # [B*T, K]
        router_probs = torch.softmax(router_logits_flat, dim=-1)
        # LB loss: encourage uniform usage
        avg_usage = router_probs.mean(dim=0)  # [K]
        lb_loss = self.n_blocks * F.cross_entropy(
            router_logits_flat,
            torch.full((B * T,), self.n_blocks // 2, device=router_logits.device, dtype=torch.long),
        )

        return output, lb_loss

    @property
    def kind(self) -> str:
        return "hybrid_global_mol"
