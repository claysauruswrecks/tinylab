"""Suite 7: Loss Functions.

Tests cross-entropy loss and adaptive softmax loss on the same
model configuration, comparing loss values and the gap between them.
"""

from __future__ import annotations

from typing import Any


from m2r.bench.suites.suite_results import LossFunctionResult


name: str = "loss_functions"
description: str = "Loss functions: cross-entropy vs adaptive softmax comparison"


def run(config: dict[str, Any] | None = None) -> LossFunctionResult:
    """Run loss functions benchmark and return results dict."""
    if config is None:
        config = {}

    import torch
    from m2r.config import ModelConfig
    from m2r.model.core import Model
    from m2r.model.swa import swa_mask
    from m2r.training.next_token import align_next_token

    cfg_loss = ModelConfig(d_model=16, n_layers=1, layer_types=("swa",), vocab_size=64)
    cfg_adaptive = ModelConfig(
        d_model=16,
        n_layers=1,
        layer_types=("swa",),
        vocab_size=64,
        adaptive_softmax=True,
    )
    mask = swa_mask(cfg_loss, dtype=torch.float32, device="cpu")
    input_ids = torch.randint(0, 64, (16, 16), device="cpu")
    idx, tgt, _graded = align_next_token(input_ids, input_ids, None)

    # 1. Cross-entropy loss (standard — full softmax)
    model_ce = Model(cfg_loss)
    model_ce.train()
    loss_ce = model_ce.full_loss(idx, tgt, mask)
    loss_ce.backward()

    # 2. Adaptive softmax loss. This head has no loss mask.
    # Both calls score the same shifted targets, including the last position.
    model_ad = Model(cfg_adaptive)
    model_ad.train()
    loss_ad = model_ad.adaptive_loss(idx, tgt, mask, n_clusters=8)
    loss_ad.backward()

    return LossFunctionResult(
        cross_entropy_loss=float(loss_ce.item()),
        adaptive_softmax_loss=float(loss_ad.item()),
        n_clusters=8,
        loss_diff=abs(float(loss_ce.item()) - float(loss_ad.item())),
    )
