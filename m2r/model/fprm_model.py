"""FPRM — Fixed-Point Reasoning Model.

Non-hierarchical looped Transformer that repeatedly applies a single
recurrent block toward a fixed point and halts adaptively once the
iteration converges. Per Movahedi et al., arXiv:2606.18206.

The model uses a single shared SWA block, repeated R times until
convergence (measured by normalized residue < fp_thresh). Adaptive
halting via stepsize decay + patience prevents overcomputation.

Architecture:
    embed → fixed-point loop → final_norm → tied_logits → loss
"""
from __future__ import annotations

import math
from typing import Optional

import torch
import torch.nn as nn
import torch.nn.functional as F

from ..config import ModelConfig
from .core import Block, RMSNorm


class FixedPointState:
    """Fixed-point optimizer state machine.

    Per vendor FPRM: tracks residues, stepsize, patience, and iteration
    count. Runs in no_grad for convergence checks; stepsize blending
    is applied to the hidden state itself.

    Args:
        init_std: Standard deviation for initial hidden state.
        fp_thresh: Convergence threshold (normalized residue below this = converged).
        stepsize: Initial adaptive stepsize (1.0 = no blending).
        stepsize_decay: Decay factor when patience exhausted.
        stepsize_decay_eval: Decay factor at eval (vendor: 0.99).
        decay_patience: Patience counter — decrements when residues not improving.
        max_iter: Maximum iteration budget.
        additive_noise_std: Per-iteration noise for regularization.
        outlier_quantile: Quantile threshold for cont() halting (0.25 = 75th percentile).
        eps: Numerical stability constant for residue normalization.
        fixed_init: Use fixed initialization vector instead of random.
    """

    def __init__(
        self,
        init_std: float = 1.0,
        fp_thresh: float = 0.1,
        stepsize: float = 1.0,
        stepsize_decay: float = 0.9,
        stepsize_decay_eval: float = 0.99,
        decay_patience: int = 5,
        max_iter: int = 1000,
        additive_noise_std: float = 0.0,
        outlier_quantile: float = 0.25,
        eps: float = 1e-8,
        fixed_init: bool = False,
    ) -> None:
        self.init_std = init_std
        self.fp_thresh = fp_thresh
        self.stepsize = stepsize
        self.stepsize_decay = stepsize_decay
        self.stepsize_decay_eval = stepsize_decay_eval
        self.decay_patience = decay_patience
        self.max_iter = max_iter
        self.additive_noise_std = additive_noise_std
        self.outlier_quantile = outlier_quantile
        self.eps = eps
        self.fixed_init = fixed_init
        self._init_vec: Optional[torch.Tensor] = None
        if fixed_init:
            vec = torch.empty(1, 1, 1).normal_(0, init_std)
            # Clamp to ±2σ for bounded initialization (matches vendor trunc_normal)
            vec = vec.clamp(-2 * init_std, 2 * init_std)
            self._init_vec = nn.Buffer(vec, persistent=True)

    def reset(
        self,
        batch_size: int,
        seq_len: int,
        d_model: int,
        dtype: torch.dtype,
        device: torch.device,
        y_init: Optional[torch.Tensor] = None,
    ) -> dict:
        """Initialize fixed-point state for a new batch.

        Args:
            y_init: Optional initial hidden state (e.g., input embedding).
                If provided, uses this as the starting point for the
                fixed-point loop. Otherwise initializes from fixed_init
                vector or random noise.
        """
        if y_init is not None:
            y = y_init.contiguous().to(dtype=dtype, device=device)
        elif self.fixed_init and self._init_vec is not None:
            y = self._init_vec.expand(batch_size, seq_len, d_model).to(
                dtype=dtype, device=device
            )
        else:
            y = torch.empty(
                batch_size, seq_len, d_model, dtype=dtype, device=device
            ).normal_(0, self.init_std)

        return {
            "y": y.contiguous(),
            "residues": torch.full(
                (batch_size,), float("inf"), dtype=dtype, device=device
            ),
            "stepsize": torch.full(
                (1, 1, 1), self.stepsize, dtype=dtype, device=device
            ),
            "patience": torch.full(
                (batch_size,), self.decay_patience, device=device
            ),
            "iter_idx": torch.zeros(batch_size, dtype=torch.int32, device=device),
            "best_residues": torch.full(
                (batch_size,), float("inf"), dtype=dtype, device=device
            ),
        }

    @torch.no_grad()
    def step(self, state: dict, y_new: torch.Tensor) -> dict:
        """Perform one fixed-point iteration with adaptive stepsize.

        Blends new output with previous state:
            y = y_new * stepsize + y * (1 - stepsize)

        Updates convergence tracking (residues, patience, best_residues).
        Runs in no_grad — these quantities are not differentiated.

        Args:
            state: Current fixed-point state dict.
            y_new: Block output for this iteration.

        Returns:
            Updated state dict.
        """
        dtype = state["y"].dtype
        device = y_new.device
        eps = self.eps

        # Compute normalized residue: ||y_detach - y_new|| / ||y_new||
        residue = (
            (state["y"].detach() - y_new.detach())
            .norm(p=float("inf"), dim=-1)
            / (y_new.detach().norm(p=float("inf"), dim=-1) + eps)
        )
        residue = residue.max(dim=1)[0]

        # Blend: exponential moving average with adaptive stepsize
        state["y"] = (
            y_new * state["stepsize"] + state["y"] * (1 - state["stepsize"])
        ).to(dtype)

        # Update patience and best residue
        improved = residue < state["best_residues"]
        state["residues"] = residue
        state["best_residues"] = torch.where(
            improved, residue, state["best_residues"]
        )
        state["patience"] = torch.where(
            improved, self.decay_patience, state["patience"] - 1
        )

        # Decay stepsize when stuck (use eval decay if detached, else train decay)
        adapt = (state["patience"] <= 0) & (state["residues"] >= self.fp_thresh)
        state["patience"] = torch.where(adapt, self.decay_patience, state["patience"])
        decay = self.stepsize_decay_eval if not torch.is_grad_enabled() else self.stepsize_decay
        state["stepsize"] = state["stepsize"] * torch.where(
            adapt, torch.full((), decay, dtype=state["stepsize"].dtype, device=device),
            torch.ones(1, 1, 1, dtype=state["stepsize"].dtype, device=device),
        ).reshape(-1, 1, 1)

        # Additive noise regularization (vendor FPRM)
        noise_std = self.additive_noise_std
        if noise_std > 0:
            state["y"] = state["y"] + torch.randn_like(state["y"]) * noise_std

        state["iter_idx"] = state["iter_idx"] + 1
        return state

    def cont(self, state: dict, max_iter: int) -> bool:
        """Check whether to continue iterating.

        Halts when ANY of these conditions is true:
        1. Quantile of residues < fp_thresh (converged)
        2. Quantile of iter_idx >= max_iter (budget exhausted)
        3. Quantile of stepsize < 1e-3 (stopped adapting)

        Args:
            state: Current fixed-point state dict.
            max_iter: Maximum iteration budget for this run.

        Returns:
            True if should continue, False if halted.
        """
        if int(state["iter_idx"].max().item()) == 0:
            return max_iter > 0

        # During eval, use full max (q=1.0) for conservative halting
        q = 1.0 if not torch.is_grad_enabled() else self.outlier_quantile
        return (
            torch.quantile(state["residues"].float(), q=1.0 - q) >= self.fp_thresh
            and torch.quantile(state["iter_idx"].float(), q=1.0 - q) < max_iter
            and torch.quantile(state["stepsize"].float(), q=1.0 - q) > 1e-3
        )


class FPRMModel(nn.Module):
    """Fixed-Point Reasoning Model — non-hierarchical looped Transformer.

    Applies a single shared SWA block repeatedly until convergence
    (normalized residue < fp_thresh) or max_iter reached. Adaptive
    halting via stepsize decay prevents overcomputation.

    Follows V0's Block interface exactly:
        (x, mask, doc=None, aux=None) → tensor

    Args:
        c: ModelConfig.
        fp_thresh: Convergence threshold (default 0.1).
        stepsize: Initial adaptive stepsize (default 1.0).
        stepsize_decay: Decay factor when patience exhausted (default 0.9).
        stepsize_decay_eval: Decay factor at eval (default 0.99).
        decay_patience: Patience counter (default 5).
        max_iter: Maximum iteration budget (default 1000).
        max_iter_dist: Distribution for sampling max_iter at train time.
            "det" = fixed, "gamma" = Gamma sample, "expon" = Exponential sample.
        init_std: Standard deviation for initial hidden state (default 1.0).
        gamma_alpha: Gamma distribution shape parameter (default 4.0).
        gamma_scale: Gamma distribution scale parameter (default 16.67).
        expon_scale: Exponential distribution scale parameter (default 72.13).
        additive_noise_std: Per-iteration noise for regularization (default 0.0).
        outlier_quantile: Quantile threshold for cont() halting (default 0.25).
        eps: Numerical stability constant (default 1e-8).
        fixed_init: Use fixed initialization vector (default False).
        use_checkpointing: Enable gradient checkpointing (default False).
    """

    def __init__(
        self,
        c: ModelConfig,
        fp_thresh: float = 0.1,
        stepsize: float = 1.0,
        stepsize_decay: float = 0.9,
        stepsize_decay_eval: float = 0.99,
        decay_patience: int = 5,
        max_iter: int = 1000,
        max_iter_dist: str = "det",
        init_std: float = 1.0,
        gamma_alpha: float = 4.0,
        gamma_scale: float = 16.67,
        expon_scale: float = 72.13,
        additive_noise_std: float = 0.0,
        outlier_quantile: float = 0.25,
        eps: float = 1e-8,
        fixed_init: bool = False,
        use_checkpointing: bool = False,
    ) -> None:
        super().__init__()
        if c.readout != "tied":
            raise ValueError(
                f"FPRMModel supports readout: tied, not {c.readout!r}."
            )
        self.c = c
        self.max_iter = max_iter
        self.max_iter_dist = max_iter_dist
        self.gamma_alpha = gamma_alpha
        self.gamma_scale = gamma_scale
        self.expon_scale = expon_scale
        self.additive_noise_std = additive_noise_std
        self.use_checkpointing = use_checkpointing

        # Xavier-ish init: std = d_model^{-0.5}
        self.emb = nn.Parameter(
            torch.randn(c.vocab_size, c.d_model) * (c.d_model ** -0.5)
        )
        # Single shared SWA block
        self.block = Block(c, "swa")
        self.nf = RMSNorm(c.d_model, c.rms_eps)

        # Fixed-point state machine
        self.fp_state = FixedPointState(
            init_std=init_std,
            fp_thresh=fp_thresh,
            stepsize=stepsize,
            stepsize_decay=stepsize_decay,
            stepsize_decay_eval=stepsize_decay_eval,
            decay_patience=decay_patience,
            max_iter=max_iter,
            additive_noise_std=additive_noise_std,
            outlier_quantile=outlier_quantile,
            eps=eps,
            fixed_init=fixed_init,
        )

    def flat_bias(self) -> Optional[torch.Tensor]:
        """Returns None (FPRM has no logit bias)."""
        return None

    def moe_layers(self) -> list:
        """FPRM has no MoE."""
        return []

    def touched(self) -> list:
        """FPRM has no experts."""
        return []

    def _take_aux(self):
        """FPRM has no aux loss terms."""
        return None

    def _sample_max_iter(self) -> int:
        """Sample max_iter from distribution (train time).

        Per vendor FPRM: gamma uses (alpha, 1/gamma) parametrization.
        expon uses scale parameter directly.
        """
        if not self.training:
            return self.max_iter
        if self.max_iter_dist == "gamma":
            return int(max(1, torch.distributions.Gamma(
                torch.tensor(self.gamma_alpha),
                torch.tensor(1.0 / self.gamma_scale),
            ).sample().item()))
        elif self.max_iter_dist == "expon":
            return int(max(1, torch.distributions.Exponential(
                torch.tensor(1.0 / self.expon_scale),
            ).sample().item()))
        # "det": fixed max_iter
        return self.max_iter

    def body(
        self,
        idx: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Fixed-point loop: apply shared block until convergence.

        Args:
            idx: Token indices [B, T].
            mask: Attention mask (unused — FPRM has no sequence masking).
            use_checkpointing: If True, wraps Block in checkpoint.

        Returns:
            Normalized hidden states [B, T, d_model].
        """
        B, T = idx.shape
        dev = idx.device
        dtype = self.emb.dtype
        d_model = self.c.d_model

        # Sample max_iter for this forward pass
        mi = self._sample_max_iter()

        # Initialize: embed input and start FP state from embedding
        h = self.emb[idx]  # [B, T, d]

        # Initialize fixed-point state from embedding (per spec)
        state = self.fp_state.reset(B, T, d_model, dtype, dev, y_init=h)

        # Fixed-point iteration loop
        while self.fp_state.cont(state, mi):
            # Pre-norm: normalize current hidden state before block
            h_norm = self.nf(state["y"])

            # Block forward (shared across all iterations)
            if use_checkpointing:
                import torch.utils.checkpoint
                y_new = torch.utils.checkpoint.checkpoint(
                    self.block, h_norm, mask, use_reentrant=False,
                )
            else:
                y_new = self.block(h_norm, mask)

            # One fixed-point step with adaptive blending
            state = self.fp_state.step(state, y_new)

        # Final norm
        return self.nf(state["y"])

    def forward(self, idx: torch.Tensor, mask: torch.Tensor) -> torch.Tensor:
        """Thin wrapper over body → tied_logits → logits.

        Args:
            idx: Token indices [B, T].
            mask: Attention mask (unused — FPRM has no sequence masking).

        Returns:
            Logits [B, vocab].
        """
        h = self.body(idx, mask).reshape(-1, self.c.d_model)
        return self.tied_logits(h)

    def tied_logits(self, hidden: torch.Tensor, chunk: int = 512) -> torch.Tensor:
        """[N, d] -> [N, vocab]. Chunked matmul with embedding transpose."""
        out = []
        for i in range(0, hidden.shape[0], chunk):
            z = hidden[i : i + chunk] @ self.emb.t()
            out.append(z)
        return torch.cat(out) if len(out) > 1 else out[0]

    def full_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor | None = None,
        loss_mask: Optional[torch.Tensor] = None,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Exact softmax over the whole vocabulary. Reference for validation."""
        h = self.body(idx, mask, use_checkpointing=use_checkpointing).reshape(
            -1, self.c.d_model
        )
        t = tgt.reshape(-1)
        lp = []
        for i in range(0, h.shape[0], 512):
            z = self.tied_logits(h[i : i + 512]).float()
            lp.append(
                F.log_softmax(z, -1).gather(1, t[i : i + 512, None])[:, 0]
            )
        lp = torch.cat(lp)
        if loss_mask is None:
            return -lp.mean()
        w = loss_mask.reshape(-1).to(lp.dtype)
        return -(lp * w).sum() / w.sum().clamp(min=1.0)

    # Alias for train.py compatibility (train.py calls model.loss(...))
    loss = full_loss

    def stored_params(self) -> int:
        """Count stored parameters (including embedding + single block + norms)."""
        return sum(p.numel() for p in self.parameters())
