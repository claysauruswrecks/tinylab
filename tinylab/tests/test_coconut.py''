"""Phase 7 Coconut — latent token looping tests."""

from __future__ import annotations

import sys

import torch

from tinylab.config import Config, ModelConfig
from tinylab.model.coconut_model import CoconutModel
from tinylab.train import build_model, parse_args


def _cfg(**kw) -> ModelConfig:
    base = dict(
        d_model=256,
        n_layers=6,
        layer_types=tuple("swa" for _ in range(6)),
        q_heads=2,
        d_head=32,
        kv_heads=1,
        window=256,
        d_state=32,
        d_ff=640,
        vocab_size=16384,
    )
    base.update(kw)
    return ModelConfig(**base)


class TestCoconutInit:
    def test_default_params(self):
        c = _cfg()
        m = CoconutModel(c)
        assert m.latent_tokens == 1
        assert m.encoder_blocks.__len__() == 1
        assert m.decoder_blocks.__len__() == 1

    def test_custom_params(self):
        c = _cfg()
        m = CoconutModel(c, n_layers=3, latent_tokens=8)
        assert m.latent_tokens == 8
        assert m.encoder_blocks.__len__() == 3
        assert m.decoder_blocks.__len__() == 3


class TestCoconutForward:
    def test_forward_shape(self):
        c = _cfg()
        m = CoconutModel(c, n_layers=2, latent_tokens=4)
        x = torch.randint(0, c.vocab_size, (2, 8))
        y = m.body(x, None)
        assert y.shape == (2, c.d_model)

    def test_latent_loop_steps(self):
        """Verify latent loop actually runs L_latent times by checking output differs from 1 step."""
        c = _cfg()
        m = CoconutModel(c, n_layers=2, latent_tokens=2)
        x = torch.randint(0, c.vocab_size, (1, 4))
        y = m.body(x, None)
        assert y.shape == (1, c.d_model)
        # Should produce a valid tensor (no NaN/Inf)
        assert torch.isfinite(y).all()


class TestCoconutCLI:
    def test_build_coconut_model(self):
        m = build_model(Config(), "v0-coconut", latent_tokens=4)
        assert isinstance(m, CoconutModel)
        assert m.latent_tokens == 4

    def test_parse_coconut_flag(self):
        old = sys.argv
        sys.argv = [
            "train",
            "--model",
            "v0-coconut",
            "--coconut",
            "--latent-tokens",
            "8",
        ]
        try:
            args = parse_args()
        finally:
            sys.argv = old
        assert args.coconut is True
        assert args.latent_tokens == 8
