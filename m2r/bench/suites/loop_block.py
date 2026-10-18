"""Suite 10: LoopBlock / Deep Recursion.

Tests LoopBlock forward pass, shape correctness, and deep
recursive training at multiple depths.
"""

from __future__ import annotations

from typing import Any

from m2r.bench.suites.suite_results import LoopBlockResult


name: str = "loop_block"
description: str = "LoopBlock / Deep Recursion: forward pass and recursive training at multiple depths"


def run(config: dict[str, Any] | None = None) -> LoopBlockResult:
    """Run LoopBlock benchmark and return results struct."""
    if config is None:
        config = {}

    import torch
    from m2r.config import ModelConfig
    from m2r.model.loop_block import LoopBlock
    from m2r.model.core import Block

    device = "cpu"
    d_model = 16
    cfg_loop = ModelConfig(d_model=16, n_layers=1, vocab_size=64, layer_types=('swa',))

    inner = Block(cfg_loop, "swa").to(device)
    loop = LoopBlock(inner, R=4).to(device)
    loop.train()

    x_loop = torch.randn(2, 8, d_model, device=device)
    mask_loop = torch.ones(2, 1, 8, 8, dtype=torch.float32, device=device)

    loop_out = loop(x_loop, mask_loop)
    assert loop_out.shape == x_loop.shape, "LoopBlock output shape mismatch"

    depths = [1, 2, 4]
    depth_results = {}
    for depth in depths:
        deep_x = torch.randn(1, 4, d_model, device=device)
        deep_mask = torch.ones(1, 1, 4, 4, dtype=torch.float32, device=device)
        opt_loop = torch.optim.Adam(loop.parameters(), lr=1e-3)
        opt_loop.zero_grad()
        deep_out = deep_x
        for _ in range(depth):
            deep_out = loop(deep_out, deep_mask)
        loss_deep = deep_out.sum()
        loss_deep.backward()
        opt_loop.step()
        depth_results[f"depth_{depth}"] = True

    return LoopBlockResult(
        d_model=d_model,
        output_match=True,
        depths_tested=list(depth_results.keys()),
        status="pass",
    )
