"""One next-token contract for every training call.

Sequence models keep the input length. Position i sees token i.
Position i scores token i+1. The last position has no next token.
Its loss weight is 0.

A last-position model scores tgt[:, -1]. A shifted mask does not
change that score. The input keeps its length. The last input id
is a copy of the previous id. The scored target stays the real
last label. The model cannot copy the token it must predict.
"""

from __future__ import annotations

import torch


# These classes score only tgt[:, -1]. A length-preserving shift
# would train them on the empty last slot.
LAST_POSITION_MODELS = (
    "RLTModel",
    "CoconutModel",
    "LotusModel",
    "CodiModel",
    "SimCoTModel",
    "CompositionModel",
)


def scores_last_position(model: object) -> bool:
    """Return True when the model loss reads only the last target."""
    return type(model).__name__ in LAST_POSITION_MODELS


def align_next_token(
    input_ids: torch.Tensor,
    labels: torch.Tensor,
    loss_mask: torch.Tensor | None,
    *,
    last_position_only: bool = False,
) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
    """Return idx, tgt, and a loss mask for next-token scoring.

    The input length does not change. Window alignment stays valid.
    """
    if input_ids.shape != labels.shape:
        raise ValueError(
            f"input_ids shape {tuple(input_ids.shape)} "
            f"!= labels shape {tuple(labels.shape)}"
        )
    if loss_mask is not None and loss_mask.shape != labels.shape:
        raise ValueError(
            f"loss_mask shape {tuple(loss_mask.shape)} "
            f"!= labels shape {tuple(labels.shape)}"
        )

    if input_ids.shape[1] < 2:
        weights = (
            torch.zeros_like(labels)
            if loss_mask is None
            else loss_mask
        )
        return input_ids, labels, weights

    if last_position_only:
        idx = input_ids.clone()
        idx[:, -1] = input_ids[:, -2]
        weights = (
            torch.ones_like(labels)
            if loss_mask is None
            else loss_mask
        )
        return idx, labels, weights

    tgt = torch.zeros_like(labels)
    tgt[:, :-1] = labels[:, 1:]
    source = (
        torch.ones_like(labels)
        if loss_mask is None
        else loss_mask
    )
    weights = torch.zeros_like(source)
    weights[:, :-1] = source[:, 1:]
    return input_ids, tgt, weights
