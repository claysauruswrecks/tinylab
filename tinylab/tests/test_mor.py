"""Phase 6 MoR — router assign and inactive-token freeze."""

from __future__ import annotations

import sys

import torch
import torch.nn as nn

from tinylab.config import Config, ModelConfig
from tinylab.model.core import Block
from tinylab.model.loop_block import LoopBlock
from tinylab.model.mor_router import MoRRouter
from tinylab.model.sandwich_model import SandwichModel
from tinylab.model.swa import swa_mask
from tinylab.train import build_model, parse_args


def _cfg() -> ModelConfig:
    return ModelConfig(
        d_model=256,
        n_layers=6,
        q_heads=2,
        d_head=32,
        kv_heads=1,
        window=256,
        d_state=32,
        d_ff=640,
        vocab_size=16384,
    )


class _FixedRouter(nn.Module):
    def __init__(self, depths: torch.Tensor) -> None:
        super().__init__()
        self._depths = depths

    def assign(self, x: torch.Tensor) -> torch.Tensor:
        return self._depths.to(x.device)


class TestMoRRouter:
    def test_assign_shape_and_values(self):
        r = MoRRouter(32, n_levels=4)
        d = r.assign(torch.randn(2, 5, 32))
        assert d.shape == (2, 5)
        assert set(d.unique().tolist()) <= {1, 2, 3, 4}


class TestLoopBlockRouting:
    def test_inactive_tokens_frozen(self):
        c = _cfg()
        inner = Block(c, "swa")
        B, T = 1, 4
        depths = torch.tensor([[1, 1, 8, 8]])
        lb = LoopBlock(inner, R=4, router=_FixedRouter(depths), deeploop_scale=False)
        x = torch.randn(B, T, c.d_model)
        y = lb(x, swa_mask(c))
        assert y.shape == x.shape
        lb1 = LoopBlock(inner, R=1, router=None, deeploop_scale=False)
        y1 = lb1(x, swa_mask(c))
        assert torch.allclose(y[0, 0], y1[0, 0], atol=1e-5)
        assert torch.allclose(y[0, 1], y1[0, 1], atol=1e-5)

    def test_uniform_none_router_still_works(self):
        c = _cfg()
        lb = LoopBlock(Block(c, "swa"), R=4, router=None)
        x = torch.randn(2, 8, c.d_model)
        assert lb(x, swa_mask(c)).shape == x.shape


class TestSandwichAndCLI:
    def test_sandwich_router_flag(self):
        m = SandwichModel(_cfg(), moe_routing=True, moe_routes=4)
        assert m.core.router is not None
        assert m.core.router.n_levels == 4

    def test_parse_moe_flags(self):
        old = sys.argv
        sys.argv = [
            "train",
            "--model",
            "v0-looped-sandwich",
            "--moe-routing",
            "--moe-routes",
            "3",
        ]
        try:
            args = parse_args()
        finally:
            sys.argv = old
        assert args.moe_routing is True
        assert args.moe_routes == 3

    def test_build_model_wires_router(self):
        m = build_model(Config(), "v0-looped-sandwich", moe_routing=True, moe_routes=4)
        assert m.core.router is not None
