"""Phase 6 MoR characterization — uniform LoopBlock before router lands."""
from __future__ import annotations

import inspect

import torch

from m2r.config import ModelConfig
from m2r.model.core import Block
from m2r.model.loop_block import LoopBlock
from m2r.model.swa import swa_mask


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


class TestUniformLoopBlock:
    def test_init_has_no_router_param(self):
        params = inspect.signature(LoopBlock.__init__).parameters
        assert "router" not in params

    def test_forward_shape(self):
        c = _cfg()
        lb = LoopBlock(Block(c, "swa"), R=4)
        x = torch.randn(2, 8, c.d_model)
        y = lb(x, swa_mask(c))
        assert y.shape == x.shape
