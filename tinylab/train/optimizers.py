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

    # Muon: matrix-only (2D params), paired with AdamW for 1D params
    muon_params = [p for p in model.parameters() if p.ndim >= 2]
    other_params = [p for p in model.parameters() if p.ndim < 2]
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
    - Only for 2D parameters (weight matrices, NOT bias/embeddings)
    - Newton-Schulz iteration: approximate (M M^T)^{-1/2} M = U V^T
    - Weight decay added (Moonlight improvement)
    - Update RMS matching for consistent scaling across shapes
    - Default: momentum=0.95, nesterov=True, ns_steps=5

    Formula::

        M_t = mu * M_{t-1} + g_t
        O_t = NewtonSchulz(M_t)
        theta_t = theta_{t-1} - lr * (O_t * scale + lambda * theta_{t-1})

    Where scale = 0.2 * sqrt(max(A, B)) for matching AdamW RMS (Moonlight).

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
        if adjust_lr_fn not in ("original", "match_rms_adamw", "spectral_unclamped"):
            raise ValueError(f"Invalid adjust_lr_fn: {adjust_lr_fn}")

        defaults = dict(
            lr=lr,
            weight_decay=weight_decay,
            momentum=momentum,
            nesterov=nesterov,
            ns_steps=ns_steps,
            ns_coefficients=ns_coefficients,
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
    ) -> torch.Tensor:
        """Newton-Schulz iteration to compute the zeroth power / orthogonalization.

        Uses a quintic iteration whose coefficients are selected to maximize
        the slope at zero. Produces something like U S' V^T where S' ~ Uniform(0.5, 1.5).

        Args:
            grad: 2D gradient tensor.
            ns_coefficients: (a, b, c) for the Newton-Schulz polynomial.
            ns_steps: Number of NS iteration steps.
            eps: Numerical stability term.

        Returns:
            Orthogonalized gradient matrix.
        """
        a, b, c = ns_coefficients
        ortho_grad = grad.to(dtype=torch.bfloat16, copy=True)

        # Transpose to ensure spectral norm <= 1
        if ortho_grad.size(0) > ortho_grad.size(1):
            ortho_grad = ortho_grad.T

        # Normalize
        ortho_grad.div_(ortho_grad.norm().clamp(min=eps))

        # Newton-Schulz iterations
        for _ in range(ns_steps):
            gram_matrix = ortho_grad @ ortho_grad.T
            gram_update = torch.addmm(
                gram_matrix, gram_matrix, gram_matrix, beta=b, alpha=c
            )
            ortho_grad = torch.addmm(
                ortho_grad, gram_update, ortho_grad, beta=a
            )

        # Transpose back if needed
        if grad.size(0) > grad.size(1):
            ortho_grad = ortho_grad.T

        return ortho_grad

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

    Muon handles 2D+ hidden weights. AdamW handles 1D params
    (embeddings, biases, norm weights/gains).

    Usage::

        muon_params = [p for p in model.parameters() if p.ndim >= 2]
        other_params = [p for p in model.parameters() if p.ndim < 2]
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
# Optimizer registry
# ---------------------------------------------------------------------------

OPTIMIZER_REGISTRY: dict[str, type[Optimizer]] = {
    "adamw": AdamW,
    "lion": Lion,
    "sophia": SophiaG,
    "sophiag": SophiaG,
    "muon": Muon,
    "muon_with_aux_adam": MuonWithAuxAdam,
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
