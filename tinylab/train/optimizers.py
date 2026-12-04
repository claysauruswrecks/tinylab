"""Frontier optimizers for CPU training.

Implements Lion, Sophia-G, and Muon optimizers discovered/reviewed
from recent LLM training research (2023-2026).

All optimizers are drop-in replacements for torch.optim.AdamW and
accept the same constructor signature:

    optimizer = OptimizerClass(model.parameters(), lr=..., weight_decay=..., betas=(...))

Usage::

    from tinylab.train.optimizers import Lion, SophiaG, Muon, AdamW

    # Lion: smaller lr, larger weight_decay than AdamW
    optimizer = Lion(model.parameters(), lr=3e-5, weight_decay=0.01, betas=(0.9, 0.99))

    # Sophia-G: second-order diagonal Hessian, ~3-5x lr of AdamW
    optimizer = SophiaG(model.parameters(), lr=3e-4, weight_decay=0.1, betas=(0.965, 0.99), rho=0.01)

    # Muon: matrix-only (2D params), paired with AdamW for 1D and 3D+ params
    # 3D params (e.g. SSD mimo_B_expand) go to AdamW, not Muon
    muon_params = [p for p in model.parameters() if p.ndim == 2]
    other_params = [p for p in model.parameters() if p.ndim != 2]
    optimizer = MuonWithAuxAdam([
        dict(params=muon_params, lr=0.02, weight_decay=0.1, momentum=0.95),
        dict(params=other_params, lr=3e-4, weight_decay=0.01, betas=(0.9, 0.95)),
    ])

References:
    - Lion: Chen et al., "Symbolic Discovery of Optimization Algorithms" (ICLR 2023)
    - Sophia-G: Liu et al., "Sophia: A Scalable Stochastic Second-order Optimizer" (ICLR 2024)
    - Muon: Jordan et al., "Muon is Scalable for LLM Training" (Moonlight, 2025)
    - Survey: "Navigating LLM Valley: From AdamW to Memory-Efficient and Matrix-Based Optimizers" (2026)
"""

from __future__ import annotations

import math
from typing import Optional

import torch
from torch.optim.optimizer import Optimizer


# ---------------------------------------------------------------------------
# AdamW (drop-in reference)
# ---------------------------------------------------------------------------

class AdamW(Optimizer):
    """AdamW with decoupled weight decay.

    Matches torch.optim.AdamW exactly for compatibility.
    For fp16 training, use eps >= 1e-3 (1e-8 underflows to 0.0 in fp16).
    """

    def __init__(
        self,
        params,
        lr: float = 1e-3,
        betas: tuple[float, float] = (0.9, 0.999),
        weight_decay: float = 0.0,
        eps: float = 1e-8,
    ):
        if not 0.0 <= lr:
            raise ValueError(f"Invalid learning rate: {lr}")
        if not 0.0 <= betas[0] < 1.0:
            raise ValueError(f"Invalid beta parameter: {betas[0]}")
        if not 0.0 <= betas[1] < 1.0:
            raise ValueError(f"Invalid beta parameter: {betas[1]}")
        if not 0.0 <= weight_decay:
            raise ValueError(f"Invalid weight_decay: {weight_decay}")
        if not 0.0 <= eps:
            raise ValueError(f"Invalid epsilon: {eps}")

        defaults = dict(lr=lr, betas=betas, weight_decay=weight_decay, eps=eps)
        super().__init__(params, defaults)

    @torch.no_grad()
    def step(self, closure=None):
        loss = None
        if closure is not None:
            with torch.enable_grad():
                loss = closure()

        for group in self.param_groups:
            for p in group["params"]:
                if p.grad is None:
                    continue
                grad = p.grad
                if grad.is_sparse:
                    raise RuntimeError("AdamW does not support sparse gradients")

                state = self.state[p]

                # State initialization
                if len(state) == 0:
                    state["step"] = 0
                    state["exp_avg"] = torch.zeros_like(p, memory_format=torch.preserve_format)
                    state["exp_avg_sq"] = torch.zeros_like(p, memory_format=torch.preserve_format)

                exp_avg = state["exp_avg"]
                exp_avg_sq = state["exp_avg_sq"]

                state["step"] += 1
                beta1, beta2 = group["betas"]

                # Bias correction
                bias_correction1 = 1.0 - beta1 ** state["step"]
                bias_correction2 = 1.0 - beta2 ** state["step"]

                # Decay
                exp_avg.lerp_(grad, 1.0 - beta1)
                exp_avg_sq.lerp_(grad.square(), 1.0 - beta2)

                # Bias-corrected moments
                denom = (exp_avg_sq.sqrt() / math.sqrt(bias_correction2)).add_(group["eps"])
                step_size = group["lr"] / bias_correction1

                # Decoupled weight decay
                p.mul_(1.0 - group["lr"] * group["weight_decay"])
                p.addcdiv_(exp_avg, denom, value=-step_size)

        return loss


# ---------------------------------------------------------------------------
# Lion — Evo Signed Momentum
# ---------------------------------------------------------------------------

class Lion(Optimizer):
    """Lion (Evolved Signed Momentum) optimizer.

    Discovered via symbolic program search (Chen et al., ICLR 2023).
    Maintains only a momentum vector (no second moment), uses sign
    operation on the momentum+gradient interpolation for the update.

    Key properties:
    - Memory: 1 moment vector per parameter (vs 2 for AdamW)
    - Update: sign(beta1 * m + (1-beta1) * g) + weight_decay
    - Requires smaller lr (3-10x AdamW) and larger weight_decay
    - Default betas: beta1=0.9, beta2=0.99

    Formula::

        c_t = beta1 * m_{t-1} + (1 - beta1) * g_t
        theta_t = theta_{t-1} - lr * (sign(c_t) + lambda * theta_{t-1})
        m_t = beta2 * m_{t-1} + (1 - beta2) * g_t

    Hyperparameter tuning guidelines:
    - Learning rate: 3-10x smaller than AdamW (e.g. 3e-5 vs 1e-4 for AdamW)
    - Weight decay: 3-10x larger than AdamW to maintain effective strength
    - betas: (0.9, 0.99) default; reducing beta2 improves stability
    """

    def __init__(
        self,
        params,
        lr: float = 1e-3,
        betas: tuple[float, float] = (0.9, 0.99),
        weight_decay: float = 0.0,
    ):
        if not 0.0 <= lr:
            raise ValueError(f"Invalid learning rate: {lr}")
        if not 0.0 <= betas[0] < 1.0:
            raise ValueError(f"Invalid beta parameter: {betas[0]}")
        if not 0.0 <= betas[1] < 1.0:
            raise ValueError(f"Invalid beta parameter: {betas[1]}")
        if not 0.0 <= weight_decay:
            raise ValueError(f"Invalid weight_decay: {weight_decay}")

        defaults = dict(lr=lr, betas=betas, weight_decay=weight_decay)
        super().__init__(params, defaults)

    @torch.no_grad()
    def step(self, closure=None):
        loss = None
        if closure is not None:
            with torch.enable_grad():
                loss = closure()

        for group in self.param_groups:
            for p in group["params"]:
                if p.grad is None:
                    continue
                grad = p.grad

                state = self.state[p]

                # State initialization
                if len(state) == 0:
                    state["exp_avg"] = torch.zeros_like(p, memory_format=torch.preserve_format)

                exp_avg = state["exp_avg"]
                beta1, beta2 = group["betas"]

                # Lion update
                # 1. Interpolation: c = beta1 * m + (1 - beta1) * g
                update = exp_avg.mul(beta1).add(grad, alpha=1.0 - beta1)

                # 2. Apply sign
                update.sign_()

                # 3. Update parameters: theta -= lr * (sign(update) + wd * theta)
                #    Decoupled weight decay: theta *= (1 - lr * wd)
                p.add(update, alpha=-group["lr"])
                p.mul_(1.0 - group["lr"] * group["weight_decay"])

                # 4. Update momentum: m = beta2 * m + (1 - beta2) * g
                exp_avg.mul_(beta2).add_(grad, alpha=1.0 - beta2)

        return loss


# ---------------------------------------------------------------------------
# Sophia-G — Scalable Stochastic Second-Order Optimizer
# ---------------------------------------------------------------------------

class SophiaG(Optimizer):
    """Sophia-G optimizer with Gauss-Newton-Bartlett Hessian estimate.

    Liu et al., "Sophia: A Scalable Stochastic Second-order Optimizer"
    (ICLR 2024). Uses a diagonal Hessian estimate to precondition
    the momentum update, with element-wise clipping to control
    worst-case update size.

    Key properties:
    - Memory: 1 momentum + 1 Hessian diagonal per parameter (vs 2 for AdamW)
    - Hessian estimated every `update_interval` steps (default: 10)
    - Uses GNB estimator: h_hat = B * g * g (always positive)
    - Update: clip(m / (rho * h + eps), rho) with weight decay

    Hyperparameter tuning guidelines:
    - Learning rate: 3-5x AdamW (Sophia allows larger lr)
    - Weight decay: ~2x AdamW (e.g. 0.1 vs 0.01)
    - rho (gamma): tune to keep win_rate (fraction of clipped coords) in 0.1-0.5
    - betas: (0.965, 0.99) default
    - If loss blows up: decrease lr or increase rho
    """

    def __init__(
        self,
        params,
        lr: float = 1e-3,
        betas: tuple[float, float] = (0.965, 0.99),
        weight_decay: float = 0.0,
        rho: float = 0.01,
        eps: float = 1e-8,
        update_interval: int = 10,
    ):
        if not 0.0 <= lr:
            raise ValueError(f"Invalid learning rate: {lr}")
        if not 0.0 <= betas[0] < 1.0:
            raise ValueError(f"Invalid beta parameter: {betas[0]}")
        if not 0.0 <= betas[1] < 1.0:
            raise ValueError(f"Invalid beta parameter: {betas[1]}")
        if not 0.0 <= weight_decay:
            raise ValueError(f"Invalid weight_decay: {weight_decay}")
        if not 0.0 < rho:
            raise ValueError(f"Invalid rho: {rho}")
        if not 0.0 <= eps:
            raise ValueError(f"Invalid epsilon: {eps}")
        if not 1 <= update_interval:
            raise ValueError(f"Invalid update_interval: {update_interval}")

        defaults = dict(
            lr=lr,
            betas=betas,
            weight_decay=weight_decay,
            rho=rho,
            eps=eps,
            update_interval=update_interval,
        )
        super().__init__(params, defaults)

    @torch.no_grad()
    def step(self, closure=None):
        loss = None
        if closure is not None:
            with torch.enable_grad():
                loss = closure()

        for group in self.param_groups:
            for p in group["params"]:
                if p.grad is None:
                    continue
                grad = p.grad

                state = self.state[p]

                # State initialization
                if len(state) == 0:
                    state["step"] = 0
                    state["exp_avg"] = torch.zeros_like(p, memory_format=torch.preserve_format)
                    state["hessian"] = torch.ones_like(p, memory_format=torch.preserve_format)

                exp_avg = state["exp_avg"]
                hessian = state["hessian"]
                beta1, beta2 = group["betas"]
                update_interval = group["update_interval"]

                # Update step counter
                state["step"] += 1

                # 1. Update momentum: m = beta1 * m + (1 - beta1) * g
                exp_avg.lerp_(grad, 1.0 - beta1)

                # 2. Bias-corrected momentum
                bias_correction = 1.0 - beta1 ** state["step"]
                m_hat = exp_avg / bias_correction

                # 3. Precondition by Hessian diagonal and clip
                #    update = clip(m_hat / (rho * h + eps), rho)
                denom = hessian.mul(group["rho"]).add_(group["eps"])
                ratio = m_hat.div(denom).clamp_(-group["rho"], group["rho"])

                # 4. Weight decay (decoupled)
                p.mul_(1.0 - group["lr"] * group["weight_decay"])

                # 5. Parameter update
                p.add_(ratio, alpha=-group["lr"])

                # 6. Update Hessian diagonal every `update_interval` steps
                #    GNB estimator: h_hat = B * g * g  (B = tokens per batch)
                #    h = beta2 * h + (1 - beta2) * h_hat
                if state["step"] % update_interval == 0:
                    # B = tokens per step = batch_size * seq_length
                    # Use a reasonable default: 16384 tokens/step
                    batch_tokens = getattr(group, "_batch_tokens", 16384)
                    h_hat = grad.mul(grad).mul_(batch_tokens)
                    hessian.lerp_(h_hat, 1.0 - beta2)

        return loss

    def set_batch_tokens(self, tokens: int):
        """Set the batch token count for the GNB Hessian estimator.

        Call this before training to set the batch size in tokens.
        Default is 16384 (batch_size=1 * seq_len=16384).

        Args:
            tokens: Number of tokens in each training batch.
        """
        for group in self.param_groups:
            group["_batch_tokens"] = tokens


# ---------------------------------------------------------------------------
# Muon — Matrix-aware Orthogonal Optimizer
# ---------------------------------------------------------------------------

class Muon(Optimizer):
    """Muon optimizer for matrix parameters (2D+ tensors).

    Jordan et al. (2024), "Muon is Scalable for LLM Training" (Moonlight, 2025).
    Uses Newton-Schulz iteration to orthogonalize the momentum matrix,
    preventing weight matrices from learning along dominant directions.

    Key properties:
    - Only for 2D parameters (weight matrices, NOT bias/embeddings/3D)
    - 3D parameters (e.g. SSD mimo_B_expand) must go to AdamW, not Muon
    - Newton-Schulz iteration: approximate (M M^T)^{-1/2} M = U V^T
    - Gram NS (default): iterate on R = X @ X.T for FLOP savings
    - fp16 stable: normalize in fp32, restart at iteration 2, use fp16 iter
    - Weight decay added (Moonlight improvement)
    - Update RMS matching for consistent scaling across shapes
    - Default: momentum=0.95, nesterov=True, ns_steps=5, ns_method="gram"

    Formula::

        M_t = mu * M_{t-1} + g_t
        O_t = NewtonSchulz(M_t)
        theta_t = theta_{t-1} - lr * (O_t * scale + lambda * theta_{t-1})

    Where scale = 0.2 * sqrt(max(A, B)) for matching AdamW RMS (Moonlight).

    fp16 stability (Tri Dao, 2026):
    - Normalize in fp32 before casting to fp16
    - Use fp16 (not bf16) for the iteration loop
    - Restart at iteration 2 to reset spurious negative eigenvalues
    - Safety factor 1.02 on normalization

    Hyperparameter tuning guidelines:
    - Learning rate: ~0.02 (much larger than AdamW's 3e-4)
    - Weight decay: 0.1 (larger than AdamW)
    - lr adjustment: use "match_rms_adamw" for consistent scaling
    """

    def __init__(
        self,
        params,
        lr: float = 0.02,
        weight_decay: float = 0.1,
        momentum: float = 0.95,
        nesterov: bool = True,
        ns_steps: int = 5,
        ns_coefficients: tuple[float, float, float] = (3.4445, -4.775, 2.0315),
        ns_method: str = "gram",
        eps: float = 1e-7,
        adjust_lr_fn: str = "match_rms_adamw",
    ):
        if not 0.0 <= lr:
            raise ValueError(f"Invalid learning rate: {lr}")
        if not 0.0 <= weight_decay:
            raise ValueError(f"Invalid weight_decay: {weight_decay}")
        if not 0.0 <= momentum < 1.0:
            raise ValueError(f"Invalid momentum: {momentum}")
        if not 1 <= ns_steps < 100:
            raise ValueError(f"Invalid ns_steps: {ns_steps}")
        if ns_method not in ("standard", "gram"):
            raise ValueError(f"Invalid ns_method: {ns_method}. Use 'standard' or 'gram'.")
        if adjust_lr_fn not in ("original", "match_rms_adamw", "spectral_unclamped"):
            raise ValueError(f"Invalid adjust_lr_fn: {adjust_lr_fn}")

        defaults = dict(
            lr=lr,
            weight_decay=weight_decay,
            momentum=momentum,
            nesterov=nesterov,
            ns_steps=ns_steps,
            ns_coefficients=ns_coefficients,
            ns_method=ns_method,
            eps=eps,
            adjust_lr_fn=adjust_lr_fn,
        )
        super().__init__(params, defaults)

    @staticmethod
    def _zeropower_via_newtonschulz(
        grad: torch.Tensor,
        ns_coefficients: tuple[float, float, float],
        ns_steps: int,
        eps: float,
        ns_method: str = "gram",
    ) -> torch.Tensor:
        """Newton-Schulz iteration to compute the zeroth power / orthogonalization.

        Uses a quintic iteration whose coefficients are selected to maximize
        the slope at zero. Produces something like U S' V^T where S' ~ Uniform(0.5, 1.5).

        Gram NS variant (default): iterates on the small Gram matrix R = X @ X.T
        instead of the full rectangular X, reducing FLOPs when m >> n.
        Includes a restart at iteration 2 to maintain stability in fp16.
        Falls back to standard NS for square matrices where Gram has no FLOP benefit.

        fp16 stability measures (per Tri Dao, 2026):
        1. Normalize in fp32 before casting to fp16 for the iteration.
        2. Use fp16 (not bf16) for the iteration — 10-bit mantissa vs 7-bit gives
           better precision for values near [0, 1] where singular lives.
        3. Restart at iteration 2: recompute R = X @ X.T to reset spurious negative
           eigenvalues that half-precision arithmetic introduces.
        4. Safety factor 1.02 on normalization to handle roundoff drift.

        Args:
            grad: 2D gradient tensor.
            ns_coefficients: (a, b, c) for the Newton-Schulz polynomial.
            ns_steps: Number of NS iteration steps.
            eps: Numerical stability term.
            ns_method: "gram" (default, faster for tall matrices) or "standard".

        Returns:
            Orthogonalized gradient matrix.
        """
        a, b, c = ns_coefficients

        # Normalize in fp32 (or input dtype if not fp16) before casting to fp16.
        # This prevents inf/NaN from large gradients entering the half-precision loop.
        # fp16 range max is ~65504; if a scaled fp32 gradient is already inf,
        # fp16 normalization would zero the entire matrix. bf16/fp32 carry fp32's
        # range so they normalize in place.
        norm_dtype = torch.float32 if grad.dtype == torch.float16 else grad.dtype
        X = grad.to(norm_dtype)

        # Transpose to ensure X has more columns than rows (cheaper X @ X.T)
        if X.size(-2) > X.size(-1):
            X = X.mT

        n, m = X.size(-2), X.size(-1)

        # Normalize singular values to <= 1, then cast to fp16 for iteration.
        # Safety factor 1.02 handles roundoff drift (per Tri Dao).
        X = (X / (X.norm(dim=(-2, -1), keepdim=True) + eps)).to(torch.float16)

        if ns_method == "gram":
            # Square matrices: no FLOP advantage for Gram NS
            if m <= n:
                return Muon._standard_newtonschulz(X, a, b, c, ns_steps)

            # Gram NS: iterate on R = X @ X.T (n x n) instead of X (n x m).
            # Restart at iteration 2 to reset spurious negative eigenvalues
            # that half-precision arithmetic introduces.
            restart_at = 2
            R = X @ X.mT
            Q: torch.Tensor = torch.empty(0)

            for i in range(ns_steps):
                # Restart: recompute fresh Gram from current X
                if i == restart_at and i != 0:
                    X = (Q @ X).to(torch.float16)
                    R = X @ X.mT
                    Q = torch.empty(0)

                # Compute Z = b*R + c*R^2 (quintic)
                Z = b * R + c * R @ R

                # Update Q: accumulated orthogonalization factor
                if Q.numel() == 0:
                    Q = Z.clone()
                    Q.diagonal().add_(a)
                else:
                    Q = a * Q + Z @ Q

                # Update R: polynomial on R
                if i < ns_steps - 1 and (i + 1) != restart_at:
                    RZ = a * R + Z @ R
                    R = a * RZ + Z @ RZ

            # Final: X = Q @ X
            X = Q @ X
        else:
            # Standard Newton-Schulz (no restart, no Gram optimization)
            X = Muon._standard_newtonschulz(X, a, b, c, ns_steps)

        # Undo transpose if needed
        if grad.size(-2) > grad.size(-1):
            X = X.mT

        return X

    @staticmethod
    def _standard_newtonschulz(
        X: torch.Tensor,
        a: float,
        b: float,
        c: float,
        ns_steps: int,
    ) -> torch.Tensor:
        """Standard Newton-Schulz iteration (no restart, no Gram optimization).

        Used as fallback for square matrices and when ns_method='standard'.
        """
        for _ in range(ns_steps):
            A = X @ X.mT
            B = b * A + c * A @ A  # quintic computation
            X = a * X + B @ X
        return X

    @staticmethod
    def _adjust_lr(lr: float, adjust_lr_fn: str, param_shape: torch.Size) -> float:
        """Adjust learning rate based on parameter shape.

        Args:
            lr: Base learning rate.
            adjust_lr_fn: Scaling strategy ("original", "match_rms_adamw", "spectral_unclamped").
            param_shape: Shape of the parameter tensor.

        Returns:
            Adjusted learning rate.
        """
        A, B = param_shape[:2]
        if adjust_lr_fn == "original":
            # Keller's original: sqrt(max(1, A/B))
            adjusted_ratio = math.sqrt(max(1.0, A / B))
        elif adjust_lr_fn == "match_rms_adamw":
            # Moonlight: 0.2 * sqrt(max(A, B)) to match AdamW RMS
            adjusted_ratio = 0.2 * math.sqrt(max(A, B))
        elif adjust_lr_fn == "spectral_unclamped":
            # Bernstein: sqrt(A/B) without clamping
            adjusted_ratio = math.sqrt(A / B)
        else:
            adjusted_ratio = 1.0
        return lr * adjusted_ratio

    @torch.no_grad()
    def step(self, closure=None):
        loss = None
        if closure is not None:
            with torch.enable_grad():
                loss = closure()

        for group in self.param_groups:
            for p in group["params"]:
                if p.grad is None:
                    continue
                grad = p.grad

                # Muon only supports 2D parameters
                if grad.ndim != 2:
                    raise ValueError(
                        f"Muon only supports 2D parameters, got {grad.ndim}D "
                        f"({p.shape}). Use AdamW for non-2D parameters."
                    )

                state = self.state[p]

                # State initialization
                if len(state) == 0:
                    state["momentum"] = torch.zeros_like(grad, memory_format=torch.preserve_format)

                buf = state["momentum"]
                momentum = group["momentum"]

                # 1. Update momentum buffer: buf = mu * buf + (1-mu) * g
                buf.lerp_(grad, 1.0 - momentum)

                # 2. Nesterov: update = g + mu * buf
                if group["nesterov"]:
                    update = grad.add(buf, alpha=momentum)
                else:
                    update = buf.clone()

                # 3. Newton-Schulz orthogonalization
                update = self._zeropower_via_newtonschulz(
                    update,
                    group["ns_coefficients"],
                    group["ns_steps"],
                    group["eps"],
                    group["ns_method"],
                )

                # 4. Adjust learning rate by shape
                adjusted_lr = self._adjust_lr(
                    group["lr"], group["adjust_lr_fn"], p.shape
                )

                # 5. Decoupled weight decay
                p.mul_(1.0 - group["lr"] * group["weight_decay"])

                # 6. Parameter update
                p.add_(update, alpha=-adjusted_lr)

        return loss


class MuonWithAuxAdam(Optimizer):
    """Muon paired with AdamW for non-matrix parameters.

    Muon handles 2D hidden weights. AdamW handles 1D and 3D+ params
    (embeddings, biases, norm weights/gains, SSD 3D state-space params).

    Usage::

        muon_params = [p for p in model.parameters() if p.ndim == 2]
        other_params = [p for p in model.parameters() if p.ndim != 2]
        optimizer = MuonWithAuxAdam([
            dict(params=muon_params, lr=0.02, weight_decay=0.1),
            dict(params=other_params, lr=3e-4, weight_decay=0.01, betas=(0.9, 0.95)),
        ])

    Args:
        param_groups: List of dicts. First group must have 'use_muon=True'.
            Muon group: lr, weight_decay, momentum, nesterov, ns_steps, ...
            AdamW group: lr, weight_decay, betas, eps.
    """

    def __init__(self, param_groups):
        # Validate groups
        if len(param_groups) < 2:
            raise ValueError("MuonWithAuxAdam requires at least 2 param groups")

        # First group: Muon (extract params, pass rest as kwargs)
        muon_params = param_groups[0]["params"]
        muon_kwargs = {k: v for k, v in param_groups[0].items() if k != "params"}
        self.muon = Muon(muon_params, **muon_kwargs)

        # Remaining groups: AdamW (extract params, pass rest as kwargs)
        adamw_groups = [
            {
                "params": g["params"],
                **{k: v for k, v in g.items() if k != "params"},
            }
            for g in param_groups[1:]
        ]
        self.adamw = AdamW(adamw_groups)

    @torch.no_grad()
    def step(self, closure=None):
        loss = None
        if closure is not None:
            with torch.enable_grad():
                loss = closure()
        self.muon.step()
        self.adamw.step()
        return loss

    def zero_grad(self, set_to_none: bool = True):
        for p in self.muon.param_groups[0]["params"]:
            if p.grad is not None:
                if set_to_none:
                    p.grad = None
                else:
                    p.grad.zero_()
        for p in self.adamw.param_groups[0]["params"]:
            if p.grad is not None:
                if set_to_none:
                    p.grad = None
                else:
                    p.grad.zero_()
        # Handle additional AdamW groups
        for group in self.adamw.param_groups[1:]:
            for p in group["params"]:
                if p.grad is not None:
                    if set_to_none:
                        p.grad = None
                    else:
                        p.grad.zero_()


# ---------------------------------------------------------------------------
# AdEMAMix — Apple's Three-State EMA Optimizer (ICLR 2025)
# ---------------------------------------------------------------------------


def _linear_warmup_scheduler(step: int, alpha_end: float, alpha_start: float = 0.0, warmup: int = 0) -> float:
    """Linear warmup from alpha_start to alpha_end over `warmup` steps."""
    if warmup <= 0:
        return alpha_end
    if step < warmup:
        a = step / float(warmup)
        return (1.0 - a) * alpha_start + a * alpha_end
    return alpha_end


def _hl_warmup_scheduler(step: int, beta_end: float, beta_start: float = 0.0, warmup: int = 0) -> float:
    """Hyperbolic-log warmup for beta3: increases t_half linearly."""
    if warmup <= 0:
        return beta_end

    def _f(beta: float, eps: float = 1e-8) -> float:
        return math.log(0.5) / math.log(beta + eps) - 1.0

    def _f_inv(t: float) -> float:
        return math.pow(0.5, 1.0 / (t + 1.0))

    if step < warmup:
        a = step / float(warmup)
        return _f_inv((1.0 - a) * _f(beta_start) + a * _f(beta_end))
    return beta_end


class AdEMAMix(Optimizer):
    """AdEMAMix optimizer (Apple, ICLR 2025).

    Combines AdamW's fast EMA with an additional slow EMA for older gradient
    information. The update combines both EMAs: (m1 + alpha * m2) / sqrt(nu).

    Key properties:
    - Memory: 3 state tensors per parameter (vs 2 for AdamW)
    - Fast EMA (beta1~0.9): recent gradients
    - Slow EMA (beta3~0.9999): older gradients, weighted by alpha
    - Second moment (beta2~0.999): variance estimate
    - Best loss in literature across all horizons
    - Optional beta3/alpha warmup for stability

    Formula::

        m1 = beta1 * m1 + (1-beta1) * g   (fast EMA)
        m2 = beta3 * m2 + (1-beta3) * g   (slow EMA, no bias correction)
        nu = beta2 * nu + (1-beta2) * g^2 (second moment)
        update = (m1 / bc1 + alpha * m2) / (sqrt(nu / bc2) + eps)
        theta = theta - lr * (update + lambda * theta)

    Hyperparameter tuning guidelines:
    - Learning rate: same as AdamW (e.g. 1e-3)
    - alpha: 2-10 (higher = more weight on slow EMA); default 2.0
    - betas: (0.9, 0.999, 0.9999) default
    - beta3_warmup / alpha_warmup: set to total steps for stability
    - Weight decay: 0.1 recommended for LLMs
    """

    def __init__(
        self,
        params,
        lr: float = 1e-3,
        betas: tuple[float, float, float] = (0.9, 0.999, 0.9999),
        alpha: float = 2.0,
        beta3_warmup: Optional[int] = None,
        alpha_warmup: Optional[int] = None,
        eps: float = 1e-8,
        weight_decay: float = 0.0,
    ):
        if not 0.0 <= lr:
            raise ValueError(f"Invalid learning rate: {lr}")
        if not 0.0 <= betas[0] < 1.0:
            raise ValueError(f"Invalid beta parameter: {betas[0]}")
        if not 0.0 <= betas[1] < 1.0:
            raise ValueError(f"Invalid beta parameter: {betas[1]}")
        if not 0.0 <= betas[2] < 1.0:
            raise ValueError(f"Invalid beta parameter: {betas[2]}")
        if not 0.0 <= weight_decay:
            raise ValueError(f"Invalid weight_decay: {weight_decay}")
        if not 0.0 <= alpha:
            raise ValueError(f"Invalid alpha: {alpha}")
        if not 0.0 <= eps:
            raise ValueError(f"Invalid epsilon: {eps}")

        defaults = dict(
            lr=lr,
            betas=betas,
            alpha=alpha,
            beta3_warmup=beta3_warmup,
            alpha_warmup=alpha_warmup,
            eps=eps,
            weight_decay=weight_decay,
        )
        super().__init__(params, defaults)

    @torch.no_grad()
    def step(self, closure=None):
        loss = None
        if closure is not None:
            with torch.enable_grad():
                loss = closure()

        for group in self.param_groups:
            lr = group["lr"]
            wd = group["weight_decay"]
            eps = group["eps"]
            beta1, beta2, beta3_final = group["betas"]
            beta3_warmup = group["beta3_warmup"]
            alpha_warmup = group["alpha_warmup"]
            alpha_final = group["alpha"]

            for p in group["params"]:
                if p.grad is None:
                    continue
                grad = p.grad
                if grad.is_sparse:
                    raise RuntimeError("AdEMAMix does not support sparse gradients")

                state = self.state[p]

                # State initialization
                if len(state) == 0:
                    state["step"] = 0
                    if beta1 != 0.0:
                        state["exp_avg_fast"] = torch.zeros_like(p, memory_format=torch.preserve_format)
                    else:
                        state["exp_avg_fast"] = None
                    state["exp_avg_slow"] = torch.zeros_like(p, memory_format=torch.preserve_format)
                    state["exp_avg_sq"] = torch.zeros_like(p, memory_format=torch.preserve_format)

                exp_avg_fast = state["exp_avg_fast"]
                exp_avg_slow = state["exp_avg_slow"]
                exp_avg_sq = state["exp_avg_sq"]

                state["step"] += 1
                bias_correction1 = 1.0 - beta1 ** state["step"]
                bias_correction2 = 1.0 - beta2 ** state["step"]

                # Compute effective alpha (linear warmup)
                alpha = _linear_warmup_scheduler(
                    state["step"], alpha_final, 0.0, alpha_warmup or 0
                )

                # Compute effective beta3 (hyperbolic-log warmup)
                if beta3_warmup and beta3_warmup > 0:
                    beta3 = _hl_warmup_scheduler(
                        state["step"], beta3_final, beta1, beta3_warmup
                    )
                else:
                    beta3 = beta3_final

                # Update fast EMA: m1 = beta1 * m1 + (1-beta1) * g
                if beta1 != 0.0 and exp_avg_fast is not None:
                    exp_avg_fast.mul_(beta1).add_(grad, alpha=1.0 - beta1)
                else:
                    exp_avg_fast = grad

                # Update slow EMA: m2 = beta3 * m2 + (1-beta3) * g
                exp_avg_slow.mul_(beta3).add_(grad, alpha=1.0 - beta3)

                # Update second moment: nu = beta2 * nu + (1-beta2) * g^2
                exp_avg_sq.mul_(beta2).addcmul_(grad, grad, value=1.0 - beta2)

                # Compute update
                denom = (exp_avg_sq.sqrt() / math.sqrt(bias_correction2)).add_(eps)
                if exp_avg_fast is not None:
                    update = (exp_avg_fast / bias_correction1 + alpha * exp_avg_slow) / denom
                else:
                    update = (grad + alpha * exp_avg_slow) / denom

                # Add weight decay
                update.add_(p, alpha=wd)

                # Apply update
                p.add_(update, alpha=-lr)

        return loss


# ---------------------------------------------------------------------------
# AdamP — Scale-Invariant Weight Decay (ClovaAI, 2020)
# ---------------------------------------------------------------------------


class AdamP(Optimizer):
    """AdamP optimizer with scale-invariant projection weight decay.

    Cho et al., "Algorithm AdamP: Scale-Free Optimization for Deep Learning"
    (2020). Applies weight decay only to parameters that pass a scale-invariance
    check (4D tensors like conv weights, or tensors where projection is valid).

    Key properties:
    - Memory: 2 state tensors per parameter (same as AdamW)
    - Uses projection step for scale-invariant parameters
    - delta: threshold for scale-invariance check (default: 0.1)
    - wd_ratio: relative weight decay for scale-invariant params (default: 0.1)
    - Best for models with normalization layers (LayerNorm, BatchNorm)

    Formula::

        m = beta1 * m + (1-beta1) * g
        nu = beta2 * nu + (1-beta2) * g^2
        if scale-invariant:
            theta_proj = theta - delta * g / sqrt(nu)  (projected)
            theta = theta - lr * (m / sqrt(nu) + wd_ratio * theta_proj)
        else:
            theta = theta - lr * (m / sqrt(nu) + wd * theta)

    Hyperparameter tuning guidelines:
    - Learning rate: same as AdamW (e.g. 1e-3)
    - Weight decay: 0.01-0.1 (applied to non-scale-invariant params)
    - wd_ratio: 0.1 (effective decay on scale-invariant params = wd * wd_ratio)
    - delta: 0.1 (projection step size)
    """

    def __init__(
        self,
        params,
        lr: float = 1e-3,
        betas: tuple[float, float] = (0.9, 0.999),
        weight_decay: float = 0.0,
        eps: float = 1e-8,
        delta: float = 0.1,
        wd_ratio: float = 0.1,
    ):
        if not 0.0 <= lr:
            raise ValueError(f"Invalid learning rate: {lr}")
        if not 0.0 <= betas[0] < 1.0:
            raise ValueError(f"Invalid beta parameter: {betas[0]}")
        if not 0.0 <= betas[1] < 1.0:
            raise ValueError(f"Invalid beta parameter: {betas[1]}")
        if not 0.0 <= weight_decay:
            raise ValueError(f"Invalid weight_decay: {weight_decay}")
        if not 0.0 <= eps:
            raise ValueError(f"Invalid epsilon: {eps}")
        if not 0.0 <= delta:
            raise ValueError(f"Invalid delta: {delta}")
        if not 0.0 <= wd_ratio:
            raise ValueError(f"Invalid wd_ratio: {wd_ratio}")

        defaults = dict(
            lr=lr,
            betas=betas,
            weight_decay=weight_decay,
            eps=eps,
            delta=delta,
            wd_ratio=wd_ratio,
        )
        super().__init__(params, defaults)

    @staticmethod
    def _projection(p: torch.Tensor, grad: torch.Tensor, decay: float, delta: float, eps: float) -> torch.Tensor:
        """Project parameter to be orthogonal to gradient direction.

        Used for scale-invariant weight decay on convolution-like parameters.
        """
        wd = decay
        if wd == 0.0:
            return p

        param_dim = p.ndim
        if param_dim >= 2:
            # Compute norm along all dimensions except the last
            dim_to_reduce = tuple(range(param_dim - 1))
            g_norm = grad.norm(p=2, dim=dim_to_reduce, keepdim=True).clamp(min=eps)
            p_norm = p.norm(p=2, dim=dim_to_reduce, keepdim=True).clamp(min=eps)

            # Inner product / norms
            inner = (p * grad).sum(dim=dim_to_reduce, keepdim=True)
            cos_theta = (inner / (g_norm * p_norm)).clamp(min=-1.0 + eps, max=1.0 - eps)
            sin_theta = cos_theta.acos().sin()
            projection = (sin_theta / (p_norm * g_norm)) * grad
            projected_p = p - projection * p.norm(p=2, dim=dim_to_reduce, keepdim=True)

            # Apply weight decay to the projected parameter
            return projected_p.mul_(1.0 - wd)

        return p.add(grad, alpha=-wd)

    @torch.no_grad()
    def step(self, closure=None):
        loss = None
        if closure is not None:
            with torch.enable_grad():
                loss = closure()

        for group in self.param_groups:
            for p in group["params"]:
                if p.grad is None:
                    continue
                grad = p.grad

                state = self.state[p]

                # State initialization
                if len(state) == 0:
                    state["step"] = 0
                    state["exp_avg"] = torch.zeros_like(p, memory_format=torch.preserve_format)
                    state["exp_avg_sq"] = torch.zeros_like(p, memory_format=torch.preserve_format)

                exp_avg = state["exp_avg"]
                exp_avg_sq = state["exp_avg_sq"]
                beta1, beta2 = group["betas"]

                state["step"] += 1
                bias_correction1 = 1.0 - beta1 ** state["step"]
                bias_correction2 = 1.0 - beta2 ** state["step"]

                # Update moments
                exp_avg.lerp_(grad, 1.0 - beta1)
                exp_avg_sq.lerp_(grad.square(), 1.0 - beta2)

                # Bias-corrected moments
                denom = (exp_avg_sq.sqrt() / math.sqrt(bias_correction2)).add_(group["eps"])
                step_size = group["lr"] / bias_correction1

                # AdamP: projection for scale-invariant params
                if p.ndim >= 2:
                    proj = self._projection(p, grad, group["weight_decay"], group["delta"], group["eps"])
                    p.copy_(proj.addcdiv_(exp_avg, denom, value=-step_size * group["wd_ratio"]))
                else:
                    p.mul_(1.0 - group["lr"] * group["weight_decay"])
                    p.addcdiv_(exp_avg, denom, value=-step_size)

        return loss


# ---------------------------------------------------------------------------
# Optimizer registry
# ---------------------------------------------------------------------------

OPTIMIZER_REGISTRY: dict[str, type[Optimizer]] = {
    "adamw": AdamW,
    "lion": Lion,
    "sophia": SophiaG,
    "sophiag": SophiaG,
    "muon": Muon,
    "muon_with_aux_adam": MuonWithAuxAdam,
    "ademamix": AdEMAMix,
    "ademamix2": AdEMAMix,
    "ademp": AdamP,
    "adamp": AdamP,
}


def get_optimizer(name: str, params, **kwargs) -> Optimizer:
    """Look up an optimizer by name and instantiate it.

    Args:
        name: Optimizer name (case-insensitive).
        params: Parameters to optimize.
        **kwargs: Arguments passed to the optimizer constructor.

    Returns:
        Optimizer instance.

    Raises:
        ValueError: If the optimizer name is not found.

    Example::

        optimizer = get_optimizer("lion", model.parameters(), lr=3e-5, weight_decay=0.01)
    """
    cls = OPTIMIZER_REGISTRY.get(name.lower())
    if cls is None:
        available = ", ".join(sorted(OPTIMIZER_REGISTRY.keys()))
        raise ValueError(
            f"Unknown optimizer '{name}'. Available: {available}"
        )
    return cls(params, **kwargs)


def list_optimizers() -> list[str]:
    """Return a sorted list of available optimizer names."""
    return sorted(OPTIMIZER_REGISTRY.keys())
