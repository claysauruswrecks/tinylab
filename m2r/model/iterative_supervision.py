"""Iterative supervision for looped models (Phase 3).

Computes loss at every loop step, not just the final output.
This prevents the model from learning to halt at the trained R
and enables depth extrapolation beyond training horizon.

Reference: iterative-supervision.md wiki page, LoopFormer (arXiv:2602.11451)
"""
from __future__ import annotations

import math
from typing import List, Optional, Tuple

import torch
import torch.nn as nn
import torch.nn.functional as F


def iterative_loss(
    logits_fn,
    hidden_states: List[torch.Tensor],
    tgt: torch.Tensor,
    pool: torch.Tensor,
    log_q: Optional[torch.Tensor] = None,
    loss_mask: Optional[torch.Tensor] = None,
    scheme: str = "decay",
    gamma: float = 0.9,
    balance_coef: float = 0.01,
) -> Tuple[torch.Tensor, List[float]]:
    """Compute iterative supervision loss over per-loop hidden states.

    Each hidden state s_i represents the model's prediction after i loop steps.
    We compute loss at each step and combine them with configurable weights.

    Args:
        logits_fn: Callable(hidden, pool, log_q) -> (tl, nl, lse, lp, aux)
                   that computes sampled loss components from a hidden state.
        hidden_states: List of [N, d_model] hidden states from each loop step.
        tgt: Token targets [N].
        pool: Negative sample pool [K].
        log_q: Importance correction log probabilities [K].
        loss_mask: Optional mask [N] for which positions to score.
        scheme: Weight scheme:
            - "final-only": weight = 0 for all except last (baseline)
            - "equal": weight = 1/R for all steps (average)
            - "decay": weight = gamma^i / sum(gamma^j) (exponential decay)
        gamma: Decay factor for "decay" scheme (0 < gamma <= 1).
        balance_coef: Coefficient for MoE balance loss (if any).

    Returns:
        Combined loss tensor + list of per-step losses for logging.
    """
    R = len(hidden_states)
    if R == 0:
        return torch.tensor(0.0, device=tgt.device), []

    c_dtype = hidden_states[0].dtype

    # Compute loss at each loop step
    per_step_losses = []
    per_step_auxs = []

    for i, h in enumerate(hidden_states):
        tl, nl, lse, lp, aux = logits_fn(h, tgt, pool, log_q, loss_mask)

        if loss_mask is None:
            step_loss = -lp.mean()
        else:
            w = loss_mask.to(lp.dtype)
            step_loss = -(lp * w).sum() / w.sum().clamp(min=1.0)

        per_step_losses.append(step_loss)
        per_step_auxs.append(aux)

    # Combine losses with weight scheme
    weights = _compute_weights(R, scheme, gamma)
    combined = sum(w * l for w, l in zip(weights, per_step_losses))

    # Add MoE balance loss if present
    aux_losses = [a for a in per_step_auxs if a is not None]
    if aux_losses:
        combined = combined + balance_coef * sum(aux_losses)

    return combined, per_step_losses


def _compute_weights(R: int, scheme: str, gamma: float) -> List[float]:
    """Compute supervision weights for R loop steps.

    Args:
        R: Number of loop steps.
        scheme: Weight scheme ("final-only", "equal", "decay").
        gamma: Decay factor.

    Returns:
        List of R weights that sum to 1.0.
    """
    if scheme == "final-only":
        # Baseline: only last step matters
        return [0.0] * (R - 1) + [1.0]
    elif scheme == "equal":
        # Average over all steps
        return [1.0 / R] * R
    elif scheme == "decay":
        # Exponential decay: w_i = gamma^i, normalized
        raw = [gamma ** i for i in range(R)]
        total = sum(raw)
        return [w / total for w in raw]
    else:
        raise ValueError(f"Unknown iterative supervision scheme: {scheme}")
