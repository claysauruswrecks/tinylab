"""Phase 6 MoR — router assign and inactive-token freeze.

NOTE: MoRRouter was removed from SandwichModel and LoopBlock.
This file retains only the standalone MoRRouter unit test.
"""

from __future__ import annotations

import sys

import torch

from tinylab.config import Config, ModelConfig
from tinylab.model.mor_router import MoRRouter
from tinylab.train import parse_args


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


class TestMoRRouter:
    def test_assign_shape_and_values(self):
        r = MoRRouter(32, n_levels=4)
        d = r.assign(torch.randn(2, 5, 32))
        assert d.shape == (2, 5)
        assert set(d.unique().tolist()) <= {1, 2, 3, 4}


class TestParseMoeFlags:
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
