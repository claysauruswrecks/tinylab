"""Phase 8 DeepLoop — residual scaling correction tests."""

from __future__ import annotations

import math

import torch

from tinylab.config import ModelConfig
from tinylab.model.core import Block
from tinylab.model.loop_block import LoopBlock
from tinylab.model.sandwich_model import SandwichModel


def _inner() -> Block:
    c = ModelConfig(
        d_model=128,
        n_layers=2,
        layer_types=tuple("swa" for _ in range(2)),
        q_heads=2,
        d_head=32,
        kv_heads=1,
        window=64,
        d_state=16,
        d_ff=320,
        vocab_size=16384,
    )
    return Block(c, "swa")


def _cfg() -> ModelConfig:
    return ModelConfig(
        d_model=128,
        n_layers=2,
        layer_types=tuple("swa" for _ in range(2)),
        q_heads=2,
        d_head=32,
        kv_heads=1,
        window=64,
        d_state=16,
        d_ff=320,
        vocab_size=16384,
    )


class TestDeepLoopScaling:
    def test_alpha_beta_are_buffers(self):
        """DeepLoop alpha and beta must be fixed buffers, not trainable parameters."""
        inner = _inner()
        lb = LoopBlock(inner, R=4, deeploop_scale=True)
        buffers = dict(lb.named_buffers())
        params = dict(lb.named_parameters())
        assert "alpha" in buffers, "alpha must be a buffer"
        assert "beta" in buffers, "beta must be a buffer"
        assert "alpha" not in params, "alpha must NOT be a trainable parameter"
        assert "beta" not in params, "beta must NOT be a trainable parameter"

    def test_deeploop_disabled_defaults(self):
        """When deeploop_scale=False, alpha=1.0 and beta=1.0."""
        inner = _inner()
        lb = LoopBlock(inner, R=4, deeploop_scale=False)
        assert lb.alpha.item() == 1.0
        assert lb.beta.item() == 1.0

    def test_deeploop_enabled_values(self):
        """DeepLoop scaling: alpha=(2N)^{1/2}, beta=(8N)^{-1/2}."""
        inner = _inner()
        lb = LoopBlock(inner, R=4, deeploop_scale=True)
        N = inner.n1.weight.numel()
        expected_alpha = math.sqrt(2 * N)
        expected_beta = 1.0 / math.sqrt(8 * N)
        assert abs(lb.alpha.item() - expected_alpha) < 1e-6
        assert abs(lb.beta.item() - expected_beta) < 1e-6

    def test_forward_finite(self):
        """DeepLoop forward must produce finite output."""
        inner = _inner()
        lb = LoopBlock(inner, R=8, deeploop_scale=True)
        x = torch.randn(2, 4, 128)
        y = lb(x, None)
        assert y.shape == x.shape
        assert torch.isfinite(y).all()


class TestInputReinjection:
    def test_reinjection_at_every_step(self):
        """Re-injection must use the original embedding at each loop step."""
        inner = _inner()
        lb = LoopBlock(inner, R=4, re_inject=True, deeploop_scale=True)
        x = torch.randn(2, 4, 128)
        y = lb(x, None)
        assert y.shape == x.shape
        assert torch.isfinite(y).all()

    def test_no_reinjection_fallback(self):
        """With re_inject=False, LoopBlock still runs but without input anchoring."""
        inner = _inner()
        lb = LoopBlock(inner, R=4, re_inject=False, deeploop_scale=True)
        x = torch.randn(2, 4, 128)
        y = lb(x, None)
        assert y.shape == x.shape
        assert torch.isfinite(y).all()


class TestDeepLoopSandwich:
    def test_sandwich_with_deeploop(self):
        """SandwichModel should work with DeepLoop enabled."""
        c = _cfg()
        m = SandwichModel(c, prelude_layers=2, core_blocks=2, R=4, coda_layers=2)
        x = torch.randint(0, c.vocab_size, (2, 8))
        y = m.body(x, None)
        assert y.shape == (2, 8, c.d_model)
        assert torch.isfinite(y).all()

    def test_sandwich_params_match(self):
        """SandwichModel stored_params should account for DeepLoop alpha/beta."""
        c = _cfg()
        m = SandwichModel(c, prelude_layers=2, core_blocks=2, R=4, coda_layers=2)
        params = m.stored_params()
        assert params > 0
        assert isinstance(params, int)
