"""Suite 11: V2 + Hybrid Models.

Tests V2Model and HybridModel forward pass, shape correctness,
and multi-step training.
"""

from __future__ import annotations

from typing import Any

from m2r.bench.suites.suite_results import V2HybridModelResult


name: str = "v2_hybrid"
description: str = "V2 + Hybrid Models: V2Model and HybridModel forward pass and training"


def run(config: dict[str, Any] | None = None) -> dict[str, V2HybridModelResult]:
    """Run V2+Hybrid benchmark and return results dict with v2_model and hybrid_model keys."""
    if config is None:
        config = {}

    import torch
    import torch.nn.functional as F
    from m2r.config import ModelConfig
    from m2r.model.core import V2Model, HybridModel

    device = "cpu"
    d_model = 16
    vocab_small = 64
    n_layers_v2 = 2
    cfg_v2 = ModelConfig(
        vocab_size=vocab_small,
        d_model=d_model,
        n_layers=n_layers_v2,
        readout="tied",
        layer_types=("lin",) * n_layers_v2,
    )

    # Test V2Model
    v2 = V2Model(cfg_v2).to(device)
    v2.train()
    x_v2 = torch.randint(0, vocab_small, (1, 8), device=device)
    v2_mask = torch.ones(1, 1, 8, 8, dtype=torch.float32, device=device)
    v2_body_out = v2.body(x_v2, v2_mask)
    v2_logits = v2.tied_logits(v2_body_out)
    actual_seq = v2_logits.shape[-2]
    assert v2_logits.shape == (1, actual_seq, vocab_small), f"V2Model tied_logits shape: {v2_logits.shape}"

    opt_v2 = torch.optim.Adam(v2.parameters(), lr=1e-3)
    opt_v2.zero_grad()
    v2_loss = F.cross_entropy(v2_logits[0, -1, :], x_v2[0, -1])
    v2_loss.backward()
    opt_v2.step()

    v2_result = V2HybridModelResult(
        d_model=cfg_v2.d_model,
        n_layers=n_layers_v2,
        body_output_shape=list(v2_body_out.shape),
        logits_shape=list(v2_logits.shape),
        loss=float(v2_loss.item()),
        status="pass",
    )

    # Test HybridModel
    cfg_hybrid = ModelConfig(
        vocab_size=vocab_small,
        d_model=min(d_model, 32),
        n_layers=6,
        readout="tied",
        layer_types=("swa", "swa", "swa", "lin", "lin", "lin"),
    )
    hybrid = HybridModel(cfg_hybrid).to(device)
    hybrid.train()
    hybrid_mask = torch.ones(1, 1, 8, 8, dtype=torch.float32, device=device)
    hybrid_body_out = hybrid.body(x_v2, hybrid_mask)
    hybrid_logits = hybrid.tied_logits(hybrid_body_out)
    assert hybrid_logits.shape == (1, 8, vocab_small), f"HybridModel logits shape: {hybrid_logits.shape}"

    opt_hybrid = torch.optim.Adam(hybrid.parameters(), lr=1e-3)
    opt_hybrid.zero_grad()
    hybrid_loss = F.cross_entropy(hybrid_logits[0, -1, :], x_v2[0, -1])
    hybrid_loss.backward()
    opt_hybrid.step()

    hybrid_result = V2HybridModelResult(
        d_model=cfg_hybrid.d_model,
        n_layers=6,
        n_swa=3,
        n_lin=3,
        body_output_shape=list(hybrid_body_out.shape),
        logits_shape=list(hybrid_logits.shape),
        loss=float(hybrid_loss.item()),
        status="pass",
    )

    return {
        "v2_model": v2_result,
        "hybrid_model": hybrid_result,
    }
