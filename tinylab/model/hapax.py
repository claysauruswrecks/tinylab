"""Hapax: loss masking for induction-predictable tokens.

Implements the Hapax training regime from Sahin et al. (arXiv:2511.05743).
Hapax masks the loss contribution of positions where the correct token can
be retrieved by copying the continuation of an earlier matching bigram,
reducing training pressure for inductive copying.

Key properties:
- Zero compute overhead: computed from existing logits
- ~31.7% of tokens masked in practice
- Single-token repetitions are NOT masked (induction needs bigrams)
- Loss is normalized over unmasked positions only

Reference: Sahin et al., "In-Context Learning Beyond Copying" (2025).
"""

from __future__ import annotations

import torch
import torch.nn.functional as F


def hapax_mask(idx: torch.Tensor, window: int = 128) -> torch.Tensor:
    """Compute Hapax loss mask for a batch of sequences.

    A position j is masked if a bigram (x_{j-1}, x_j) appears earlier
    in the same sequence (with 1 < i < j). This is the exact definition
    from the Hapax paper (Equation 3).

    Args:
        idx: Token indices of shape [B, T].
        window: Maximum lookback window (default 128).

    Returns:
        Boolean mask of shape [B, T] where True means the position
        is unmasked (contributes to loss). Single-token repetitions
        are always unmasked.
    """
    return hapax_mask_vectorized(idx, window=window)


def hapax_mask_vectorized(idx: torch.Tensor, window: int = 128) -> torch.Tensor:
    """Vectorized version of hapax_mask using matrix operations.

    Uses unfold + einsum-style comparison for all positions at once.
    More memory-efficient for large batches, slightly slower per-position
    due to the all-vs-all comparison.

    Args:
        idx: Token indices of shape [B, T].
        window: Maximum lookback window (default 128).

    Returns:
        Boolean mask of shape [B, T] where True = unmasked.
    """
    B, T = idx.shape
    device = idx.device

    # All bigrams: [B, T-1, 2]
    all_bigrams = idx.unfold(1, 2, 1)  # [B, T-1, 2]

    # Start unmasked
    unmasked = torch.ones(B, T, dtype=torch.bool, device=device)

    # For each position j >= 2, check if bigram (x_{j-1}, x_j) matches any earlier bigram.
    # all_bigrams[k] = (x_k, x_{k+1}) for k in 0..T-2.
    # Bigram (x_{j-1}, x_j) is all_bigrams[j-1].
    # We compare all_bigrams[j-1] against all_bigrams[i] for i in [start, j-2].
    for j in range(2, T):
        start = max(0, j - window)
        # Bigram at position j: (x_{j-1}, x_j) = all_bigrams[j-1]
        curr = all_bigrams[:, j - 1]  # [B, 2]

        prev_start = start
        prev_end = j - 1  # exclusive — compare against bigrams starting at positions start..j-2
        if prev_end <= prev_start:
            continue

        prev = all_bigrams[:, prev_start:prev_end]  # [B, prev_len, 2]

        # Compare: curr [B, 2] vs prev [B, prev_len, 2]
        match = (curr[:, None, :] == prev).all(dim=2)  # [B, prev_len]
        any_match = match.any(dim=1)  # [B]
        unmasked[:, j] = unmasked[:, j] & (~any_match)

    return unmasked


def hapax_loss(
    logits: torch.Tensor,
    tgt: torch.Tensor,
    loss_mask: torch.Tensor | None = None,
    hapax_window: int = 128,
) -> torch.Tensor:
    """Compute Hapax loss: NLL over unmasked positions only.

    Args:
        logits: Logits of shape [B, T, vocab].
        tgt: Target tokens of shape [B, T].
        loss_mask: Additional per-token loss mask (optional).
        hapax_window: Lookback window for bigram matching.

    Returns:
        Scalar loss = NLL averaged over unmasked positions.
    """
    B, T, vocab = logits.shape

    # Standard NLL per position
    nll = F.cross_entropy(
        logits.reshape(-1, vocab),
        tgt.reshape(-1),
        reduction="none",
    ).reshape(B, T)

    # Compute Hapax mask
    hapax_um = hapax_mask_vectorized(tgt, window=hapax_window)  # [B, T]

    # Combine with optional loss_mask
    if loss_mask is not None:
        # Both masks must be True for position to contribute
        effective_mask = hapax_um & loss_mask.bool()
    else:
        effective_mask = hapax_um

    # Normalize over unmasked positions
    w = effective_mask.to(logits.dtype)
    total = (nll * w).sum()
    count = w.sum().clamp(min=1.0)
    return total / count
