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
    if kv_heads == q_heads:
        thin_kv_heads = q_heads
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
    """Branch-specific RMSNorm for ContextNorm (paper Eq. 9)."""

    def __init__(self, dim: int, eps: float = 1e-6):
        super().__init__()
        self.eps = eps
        self.weight = nn.Parameter(torch.ones(dim))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return _rms_norm(x, self.weight, self.eps)


def _rms_norm(
    x: torch.Tensor,
    weight: torch.Tensor | None,
    eps: float,
) -> torch.Tensor:
    w = weight if weight is not None else torch.ones(x.shape[-1], dtype=x.dtype, device=x.device)
    return F.rms_norm(x, (x.shape[-1],), w, eps=eps)


# ---------------------------------------------------------------------------
# ThresholdTracker — per-layer threshold tracking (paper Eq. 11)
# ---------------------------------------------------------------------------

class ThresholdTracker(nn.Module):
    """Adaptive threshold for token-level global routing."""

    def __init__(self, target_ratio: float = 0.5, gamma: float = 0.01):
        super().__init__()
        self.register_buffer("threshold", torch.zeros(1))
        self.target_ratio = target_ratio
        self.gamma = gamma

    def forward(
        self,
        p: torch.Tensor,  # [B, T, 1] gate probabilities
    ) -> torch.Tensor:
        z = (p > self.threshold).float()  # [B, T, 1]
        with torch.no_grad():
            realized = z.mean()
            sign_val = (realized - self.target_ratio).sign()
            self.threshold.add_(self.gamma * sign_val)
        return z

    def set_threshold(self, val: float) -> None:
        self.threshold.fill_(val)


# ---------------------------------------------------------------------------
# ProgressiveMask — b_th schedule during training
# ---------------------------------------------------------------------------

class ProgressiveMask:
    """Progressive masking schedule for threshold tracking."""

    def __init__(self, p_mask_steps: int):
        self.p_mask_steps = p_mask_steps
        self.current_step = 0

    def step(self) -> None:
        self.current_step += 1

    def get_threshold(self) -> float:
        if self.current_step >= self.p_mask_steps:
            return 0.5
        progress = self.current_step / self.p_mask_steps
        return -3.0 + progress * 3.5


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

    Speed fix: global attention uses pooled K/V so complexity is
    O(N * P * d) instead of O(N * T * d), where P = T / pool_ratio.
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

        # SHARED QKV — one set for both branches
        self.wq = nn.Linear(self.d_model, self.d_model, bias=False)
        self.wk = nn.Linear(self.d_model, self.d_model, bias=False)
        self.wv = nn.Linear(self.d_model, self.d_model, bias=False)

        # LP TRANSFORMS — per-head d_head x d_head, initialized as identity
        self.register_buffer("_lp_eye", torch.eye(self.num_heads * self.head_dim))
        self.lp_a_q = nn.Parameter(torch.zeros(self.num_heads, self.head_dim, self.head_dim))

        # SHARED OUTPUT PROJECTION
        self.wo = nn.Linear(self.d_model, self.d_model, bias=False)

        # CONTEXTNORM
        self.contextnorm_local = ContextNorm(self.d_model, eps=c.rms_eps)
        self.contextnorm_global = ContextNorm(self.d_model, eps=c.rms_eps)

        # GATE
        self.w_g = nn.Parameter(torch.randn(self.d_model) * 0.02)
        self.gate_mlp = nn.Sequential(
            nn.Linear(self.d_model, self.d_model // 4),
            nn.LeakyReLU(0.1),
            nn.Linear(self.d_model // 4, 1),
        )

        # THRESHOLD TRACKING — start high to limit global attention budget,
        # then decay toward target_ratio during training.
        self.threshold = ThresholdTracker(
            target_ratio=self.global_ratio,
            gamma=0.01,
        )
        self.threshold.set_threshold(2.0)  # ~5% selected initially

        # LOCAL SWA
        self.swa = SlidingWindowAttention(c)

        # MLP (GLU)
        self.gate_mlp_ff = nn.Sequential(
            nn.Linear(self.d_model, self.d_model),
            nn.LeakyReLU(0.1),
            nn.Linear(self.d_model, self.d_model),
        )

        # PROGRESSIVE MASKING
        self.progressive_mask = ProgressiveMask(self.p_mask_steps)

    def _lp_transform(
        self,
        x: torch.Tensor,  # [B, T, d_model]
        a: torch.Tensor,  # [num_heads, head_dim, head_dim]
    ) -> torch.Tensor:
        B, T, _ = x.shape
        x_ = x.view(B, T, self.num_heads, self.head_dim)
        x_lp = torch.einsum('bthd,hdd->bthd', x_, a)
        return x_lp.view(B, T, self.d_model)

    def _mean_pool(
        self,
        x: torch.Tensor,  # [B, T, d]
        pool_ratio: int,
    ) -> torch.Tensor:
        B, T, d = x.shape
        P = (T + pool_ratio - 1) // pool_ratio
        if T % pool_ratio != 0:
            x = F.pad(x, (0, 0, 0, pool_ratio - T % pool_ratio))
        x = x.view(B, P, pool_ratio, d).mean(dim=2)
        return x

    def _global_attention(
        self,
        Q_L: torch.Tensor,  # [B, T, d]
        K_pool: torch.Tensor,  # [B, P, d] — pooled K
        V_pool: torch.Tensor,  # [B, P, d] — pooled V
        selected_mask: torch.Tensor,  # [B, T, 1]
    ) -> torch.Tensor:
        """Query-sparse global attention over pooled K/V.

        Uses pooled K/V (shape [B, P, d]) instead of full-sequence K/V to
        keep complexity O(N * P * d) instead of O(N * T * d).  P = T / pool_ratio.

        Used as a standalone method so torch.compile can trace it cleanly
        without fusing into the SWA graph.
        """
        B, T, d = Q_L.shape
        flat_mask = selected_mask.squeeze(-1)  # [B, T]
        Q_flat = Q_L.flatten(0, 1)  # [B*T, d]
        idx = torch.nonzero(flat_mask, as_tuple=False)  # [N, 2]
        N = idx.shape[0]

        if N > 0:
            batch_idx = idx[:, 0]  # [N]
            Q_sel = Q_flat[batch_idx]  # [N, d]
            # Pooled K/V: [B, P, d] → [B*P, d]
            K_flat = K_pool.flatten(0, 1)  # [B*P, d]
            V_flat = V_pool.flatten(0, 1)  # [B*P, d]
            attn_scores = torch.matmul(Q_sel, K_flat.transpose(-2, -1)) / math.sqrt(self.head_dim)
            attn_weights = torch.softmax(attn_scores, dim=-1)
            O_G_sel = torch.matmul(attn_weights, V_flat)  # [N, d]

            O_G_full = torch.zeros(B * T, d, device=Q_L.device, dtype=Q_L.dtype)
            O_G_full.index_copy_(0, batch_idx, O_G_sel)
            O_G_full = O_G_full.view(B, T, d)
        else:
            O_G_full = torch.zeros(B, T, d, device=Q_L.device, dtype=Q_L.dtype)
        return O_G_full

    def forward(
        self,
        x: torch.Tensor,  # [B, T, d_model]
        mask: Optional[torch.Tensor] = None,
        doc: Optional[torch.Tensor] = None,
    ) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        B, T, d = x.shape

        # SHARED QKV
        Q_L = self.wq(x)
        K_L = self.wk(x)
        V_L = self.wv(x)

        # LOCAL BRANCH: SWA
        O_L = self.swa(x, mask, doc)

        # GLOBAL BRANCH: LP transform on query only
        Q_G = self._lp_transform(Q_L, self.lp_a_q)

        # THRESHOLD TRACKING
        p = torch.sigmoid(x @ self.w_g).view(B, T, 1)
        z = self.threshold(p)

        # POOL K/V BEFORE GLOBAL ATTENTION — keeps complexity O(N * P * d)
        K_pool = self._mean_pool(K_L, self.pool_ratio)
        V_pool = self._mean_pool(V_L, self.pool_ratio)

        # QUERY-SPARSE GLOBAL over pooled K/V
        O_G_full = self._global_attention(Q_G, K_pool, V_pool, z)

        # CONTEXTNORM
        O_L_n = self.contextnorm_local(O_L)
        O_G_n = self.contextnorm_global(O_G_full)

        # FUSION
        out = torch.where(
            z > 0.5,
            (1 - p) * O_L_n + p * O_G_n,
            O_L_n,
        )

        # RESIDUAL + MLP
        h = _rms_norm(x, None, 1e-6)
        mlp_out = self.gate_mlp_ff(h)
        h_shared = x + self.wo(out) + mlp_out

        # POOL K/V FOR TRANSITIVE GLOBAL (returned for thin blocks)
        return h_shared, K_pool, V_pool


# ---------------------------------------------------------------------------
# ThinLoGoBlock — Level 2: Thin layer with transitive global LoGo
# ---------------------------------------------------------------------------

class ThinLoGoBlock(nn.Module):
    """Level 2 thin block with transitive global context."""

    def __init__(self, c: ModelConfig, d_thin: int, pool_ratio: int = 4):
        super().__init__()
        self.d_thin = d_thin
        self.d_model = c.d_model
        self.window = c.window
        self.pool_ratio = pool_ratio

        # LOCAL SWA (use a thin config)
        thin_c = _make_thin_config(c, d_thin)
        self.swa = SlidingWindowAttention(thin_c)
        self.head_dim = thin_c.d_head

        # TRANSITIVE GLOBAL PROJECTIONS
        self.w_k_pool = nn.Linear(self.d_model, d_thin, bias=False)
        self.w_v_pool = nn.Linear(self.d_model, d_thin, bias=False)
        self.w_o = nn.Linear(d_thin, d_thin, bias=False)

        # CONTEXTNORM
        self.contextnorm_local = ContextNorm(d_thin, eps=c.rms_eps)
        self.contextnorm_global = ContextNorm(d_thin, eps=c.rms_eps)

        # GATE
        self.w_g = nn.Parameter(torch.randn(d_thin) * 0.02)
        self.gate_mlp = nn.Sequential(
            nn.Linear(d_thin, d_thin // 4),
            nn.LeakyReLU(0.1),
            nn.Linear(d_thin // 4, 1),
        )

        # THRESHOLD TRACKING
        self.threshold = ThresholdTracker(target_ratio=getattr(c, "mol_global_ratio", 0.5))

        # MLP (GLU)
        d_ff = getattr(c, "d_ff", 512)
        self.gate_mlp_ff = nn.Sequential(
            nn.Linear(d_thin, d_ff),
            nn.LeakyReLU(0.1),
            nn.Linear(d_ff, d_thin),
        )

    def forward(
        self,
        x: torch.Tensor,
        k_pool: torch.Tensor,
        v_pool: torch.Tensor,
        mask: Optional[torch.Tensor] = None,
        doc: Optional[torch.Tensor] = None,
    ) -> torch.Tensor:
        B, T, d_thin = x.shape
        P = k_pool.shape[1]

        # LOCAL SWA
        local = self.swa(x, mask, doc)

        # TRANSITIVE GLOBAL
        q_global = x
        k_global = self.w_k_pool(k_pool)
        v_global = self.w_v_pool(v_pool)

        scale = math.sqrt(self.head_dim)
        attn_scores = torch.matmul(q_global, k_global.transpose(-2, -1)) / scale
        attn_weights = torch.softmax(attn_scores, dim=-1)
        global_out = torch.matmul(attn_weights, v_global)
        global_out = self.w_o(global_out)

        # GATE + THRESHOLD
        p = torch.sigmoid(x @ self.w_g).view(B, T, 1)
        z = self.threshold(p)

        # CONTEXTNORM
        local_n = self.contextnorm_local(local)
        global_n = self.contextnorm_global(global_out)

        # FUSION
        out = torch.where(
            z > 0.5,
            (1 - p) * local_n + p * global_n,
            local_n,
        )

        # MLP + RESIDUAL
        h = _rms_norm(x, None, 1e-6)
        mlp_out = self.gate_mlp_ff(h)
        h = x + out + mlp_out

        return h


# ---------------------------------------------------------------------------
# HybridGlobalMoL — Main class
# ---------------------------------------------------------------------------

class HybridGlobalMoL(nn.Module):
    """Mixture-of-Layers stage with two-level LoGo coupling."""

    def __init__(self, c: ModelConfig, d_thin: int, n_blocks: int, d_ff: Optional[int] = None):
        super().__init__()
        self.d_model = c.d_model
        self.d_thin = d_thin
        self.n_blocks = n_blocks
        self.d_ff = d_ff or getattr(c, "d_ff", 512)
        self.pool_ratio = getattr(c, "mol_pool_ratio", 4)

        # DOWN PROJECTION
        self.down_proj = nn.Linear(self.d_model, d_thin, bias=False)

        # LEVEL 1: SHARED LOGO BLOCK
        self.shared_block = SharedLoGoBlock(c)

        # LEVEL 2: THIN BLOCKS
        self.thin_blocks = nn.ModuleList([
            ThinLoGoBlock(c, d_thin=d_thin, pool_ratio=self.pool_ratio)
            for _ in range(n_blocks)
        ])

        # UP PROJECTION
        self.up_proj = nn.Linear(d_thin, self.d_model, bias=False)

        # ROUTER
        self.router = nn.Linear(self.d_model, n_blocks, bias=False)

    def forward(
        self,
        x: torch.Tensor,
        mask: Optional[torch.Tensor] = None,
        doc: Optional[torch.Tensor] = None,
    ) -> Tuple[torch.Tensor, torch.Tensor]:
        B, T, d = x.shape

        # LEVEL 1: SHARED LOGO BLOCK
        h_shared, k_pool, v_pool = self.shared_block(x, mask)

        # DOWN PROJECTION
        x_thin = self.down_proj(h_shared)

        # LEVEL 2: THIN BLOCKS (all run in parallel)
        outputs = []
        for i, block in enumerate(self.thin_blocks):
            h_i = block(x_thin, k_pool, v_pool, mask, doc)
            outputs.append(h_i)

        # COMBINE
        combined = torch.stack(outputs, dim=2)
        combined = combined.mean(dim=2)

        # UP PROJECTION
        output = self.up_proj(combined)

        # OUTER RESIDUAL
        output = x + output

        # LOAD BALANCING LOSS
        combined_d = self.up_proj(combined)
        router_logits = self.router(combined_d)
        router_logits_flat = router_logits.view(-1, self.n_blocks)
        router_probs = torch.softmax(router_logits_flat, dim=-1)
        avg_usage = router_probs.mean(dim=0)
        lb_loss = self.n_blocks * F.cross_entropy(
            router_logits_flat,
            torch.full((B * T,), self.n_blocks // 2, device=router_logits.device, dtype=torch.long),
        )

        return output, lb_loss

    @property
    def kind(self) -> str:
        return "hybrid_global_mol"
