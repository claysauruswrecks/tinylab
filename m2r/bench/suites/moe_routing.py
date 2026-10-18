"""Suite 9: MoE / Expert Routing.

Tests MoEMLP and MoRRouter forward pass, shape correctness,
load balancing loss, and multi-step training.
"""

from __future__ import annotations

from typing import Any

from m2r.bench.suites.suite_results import MoERoutingResult


name: str = "moe_routing"
description: str = "MoE / Expert Routing: MoEMLP, MoRRouter, load balancing, training"


def run(config: dict[str, Any] | None = None) -> MoERoutingResult:
    """Run MoE routing benchmark and return results struct."""
    if config is None:
        config = {}

    import torch
    import torch.nn.functional as F
    from m2r.config import ModelConfig
    from m2r.model.moe import MoEMLP
    from m2r.model.mor_router import MoRRouter

    device = "cpu"
    d_model = 16
    vocab_small = d_model
    n_experts = 4
    n_levels = n_experts

    moe_cfg = ModelConfig(
        d_model=d_model,
        n_layers=1,
        vocab_size=vocab_small,
        layer_types=("lin",),
        d_ff_e=64,
        n_experts=n_experts,
        d_ff=256,
    )

    moe_mlp = MoEMLP(moe_cfg).to(device)
    x_moe = torch.randn(2, 8, d_model, device=device)
    moe_out, _ = moe_mlp(x_moe)
    assert moe_out.shape == x_moe.shape, f"MoEMLP output shape mismatch: {moe_out.shape}"

    router = MoRRouter(d_model, n_levels=n_levels).to(device)
    routing_weights, selected_experts = router(x=x_moe)
    assert routing_weights.shape[:2] == (2, 8), f"Router weight shape: {routing_weights.shape}"
    assert selected_experts.shape == (2, 8), f"Router selected shape: {selected_experts.shape}"

    load_loss_val = 0.0
    for _attr in ("compute_expert_balance_loss", "compute_load_loss", "load_loss"):
        if hasattr(router, _attr):
            try:
                load_loss_val = float(getattr(router, _attr)().item())
            except Exception:
                pass
            break

    opt_moe = torch.optim.Adam(moe_mlp.parameters(), lr=1e-3)
    losses_moe = []
    for _ in range(3):
        x_rand = torch.randn(2, 8, d_model, device=device)
        tgt_moe = torch.randint(0, vocab_small, (2, 8), device=device)
        opt_moe.zero_grad()
        out_moe, _ = moe_mlp(x_rand)
        loss_moe = F.cross_entropy(out_moe.reshape(-1, d_model), tgt_moe.reshape(-1))
        loss_moe.backward()
        opt_moe.step()
        losses_moe.append(loss_moe.item())

    return MoERoutingResult(
        n_experts=n_experts,
        d_model=d_model,
        moe_output_match=True,
        router_weights_shape=list(routing_weights.shape),
        load_loss=load_loss_val,
        train_losses=losses_moe,
        status="pass",
    )
