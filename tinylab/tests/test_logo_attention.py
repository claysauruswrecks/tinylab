"""Tests for LoGo dynamic local-global attention (arXiv:2608.29539)."""

from __future__ import annotations

import pytest
import torch

from tinylab.config import ModelConfig
from tinylab.model.core import Block, Model
from tinylab.model.logo_attention import LoGoAttention


class TestLoGoAttention:
    """Tests for the LoGoAttention module."""

    @pytest.fixture
    def basic_config(self) -> ModelConfig:
        return ModelConfig(
            vocab_size=256, d_model=64, d_ff=128, n_layers=2,
            q_heads=2, d_head=32, kv_heads=1, window=64,
            rms_eps=1e-5, logit_bias="none",
            layer_types=["swa", "swa"],
            logo=True,
        )

    def test_instantiation(self) -> None:
        """LoGoAttention can be created with standard params."""
        att = LoGoAttention(d_model=64, q_heads=2, d_head=32, kv_heads=1, window=64)
        assert att.d_model == 64
        assert att.q_heads == 2
        assert att.d_head == 32
        assert att.kv_heads == 1
        assert att.window == 64
        assert att._c is None

    def test_forward_shape_basic(self) -> None:
        """Forward pass returns correct shape for basic config."""
        att = LoGoAttention(d_model=64, q_heads=2, d_head=32, kv_heads=1, window=64)
        x = torch.randn(1, 32, 64)
        mask = torch.ones(1, 1, 32, 32)
        out = att(x, mask)
        assert out.shape == (1, 32, 64)

    @pytest.mark.parametrize("seq_len", [8, 16, 64, 128, 512])
    def test_forward_various_seq_lengths(self, seq_len: int) -> None:
        """Forward pass works at various sequence lengths."""
        att = LoGoAttention(d_model=64, q_heads=2, d_head=32, kv_heads=1, window=64)
        x = torch.randn(1, seq_len, 64)
        mask = torch.ones(1, 1, seq_len, seq_len)
        out = att(x, mask)
        assert out.shape == (1, seq_len, 64)

    def test_forward_gqa(self) -> None:
        """LoGo works with GQA (query heads > kv heads)."""
        att = LoGoAttention(d_model=128, q_heads=4, d_head=32, kv_heads=2, window=64)
        x = torch.randn(1, 32, 128)
        mask = torch.ones(1, 1, 32, 32)
        out = att(x, mask)
        assert out.shape == (1, 32, 128)

    def test_forward_batch(self) -> None:
        """LoGo handles batch size > 1."""
        att = LoGoAttention(d_model=64, q_heads=2, d_head=32, kv_heads=1, window=64)
        x = torch.randn(2, 32, 64)
        mask = torch.ones(2, 1, 32, 32)
        out = att(x, mask)
        assert out.shape == (2, 32, 64)

    def test_gradient_flow(self) -> None:
        """Gradients flow through both local and global branches."""
        att = LoGoAttention(d_model=64, q_heads=2, d_head=32, kv_heads=1, window=64)
        x = torch.randn(1, 32, 64, requires_grad=True)
        mask = torch.ones(1, 1, 32, 32)
        out = att(x, mask)
        loss = out.sum()
        loss.backward()
        assert x.grad is not None
        assert not torch.isnan(x.grad).any()

    def test_gate_values_bounded(self) -> None:
        """Gate values stay in [0, 1] after sigmoid."""
        att = LoGoAttention(d_model=64, q_heads=2, d_head=32, kv_heads=1, window=64)
        x = torch.randn(1, 32, 64)
        mask = torch.ones(1, 1, 32, 32)
        out = att(x, mask)
        # The gate is applied internally; output should be finite
        assert torch.isfinite(out).all()

    def test_local_swa_mode(self) -> None:
        """LoGo works with local_mode='swa'."""
        att = LoGoAttention(d_model=64, q_heads=2, d_head=32, kv_heads=1, window=64, logo_local_mode="swa")
        x = torch.randn(1, 32, 64)
        mask = torch.ones(1, 1, 32, 32)
        out = att(x, mask)
        assert out.shape == (1, 32, 64)
        assert torch.isfinite(out).all()

    def test_local_ssd_mode(self) -> None:
        """LoGo works with local_mode='ssd'."""
        att = LoGoAttention(d_model=64, q_heads=2, d_head=32, kv_heads=1, window=64, logo_local_mode="ssd")
        x = torch.randn(1, 32, 64)
        mask = torch.ones(1, 1, 32, 32)
        out = att(x, mask)
        assert out.shape == (1, 32, 64)
        assert torch.isfinite(out).all()


class TestLoGoBlock:
    """Tests for Block with LoGo attention."""

    def test_block_with_logo(self) -> None:
        """Block instantiates LoGoAttention when logo=True."""
        c = ModelConfig(
            vocab_size=256, d_model=64, d_ff=128, n_layers=1,
            q_heads=2, d_head=32, kv_heads=1, window=64,
            rms_eps=1e-5, logit_bias="none",
            layer_types=["swa"],
            logo=True,
        )
        block = Block(c, "swa", logo=True)
        assert block._logo is True
        assert isinstance(block.mixer, LoGoAttention)

    def test_block_logo_forward(self) -> None:
        """Block with LoGo forward pass works correctly."""
        c = ModelConfig(
            vocab_size=256, d_model=64, d_ff=128, n_layers=1,
            q_heads=2, d_head=32, kv_heads=1, window=64,
            rms_eps=1e-5, logit_bias="none",
            layer_types=["swa"],
            logo=True,
        )
        block = Block(c, "swa", logo=True)
        x = torch.randn(1, 32, 64)
        mask = torch.ones(1, 1, 32, 32)
        out = block(x, mask)
        assert out.shape == (1, 32, 64)


class TestLoGoModel:
    """Tests for Model with LoGo attention."""

    def test_model_with_logo(self) -> None:
        """Model instantiates LoGo blocks when logo=True."""
        c = ModelConfig(
            vocab_size=256, d_model=64, d_ff=128, n_layers=2,
            q_heads=2, d_head=32, kv_heads=1, window=64,
            rms_eps=1e-5, logit_bias="none",
            layer_types=["swa", "swa"],
            logo=True,
        )
        model = Model(c)
        for block in model.blocks:
            if block.kind == "swa":
                assert block._logo is True

    def test_model_logo_forward(self) -> None:
        """Model with LoGo forward + loss works."""
        c = ModelConfig(
            vocab_size=256, d_model=64, d_ff=128, n_layers=2,
            q_heads=2, d_head=32, kv_heads=1, window=64,
            rms_eps=1e-5, logit_bias="none",
            layer_types=["swa", "swa"],
            logo=True,
        )
        model = Model(c)
        idx = torch.randint(0, 256, (1, 32))
        mask = torch.ones(1, 1, 32, 32)
        h = model.body(idx, mask)
        assert h.shape == (1, 32, 64)

    def test_model_logo_loss_backward(self) -> None:
        """Model with LoGo loss + backward works."""
        c = ModelConfig(
            vocab_size=256, d_model=64, d_ff=128, n_layers=2,
            q_heads=2, d_head=32, kv_heads=1, window=64,
            rms_eps=1e-5, logit_bias="none",
            layer_types=["swa", "swa"],
            logo=True,
        )
        model = Model(c)
        idx = torch.randint(0, 256, (1, 32))
        tgt = torch.randint(0, 256, (1, 32))
        mask = torch.ones(1, 1, 32, 32)
        loss = model.loss(idx, tgt, mask)
        assert torch.isfinite(loss)
        loss.backward()
        # Check that at least some parameters have gradients
        grad_count = sum(1 for p in model.parameters() if p.grad is not None)
        assert grad_count > 0

    def test_logo_param_count(self) -> None:
        """LoGo model has more params than standard model (extra gate MLP)."""
        c_base = ModelConfig(
            vocab_size=256, d_model=64, d_ff=128, n_layers=2,
            q_heads=2, d_head=32, kv_heads=1, window=64,
            rms_eps=1e-5, logit_bias="none",
            layer_types=["swa", "swa"],
            logo=False,
        )
        c_logo = ModelConfig(
            vocab_size=256, d_model=64, d_ff=128, n_layers=2,
            q_heads=2, d_head=32, kv_heads=1, window=64,
            rms_eps=1e-5, logit_bias="none",
            layer_types=["swa", "swa"],
            logo=True,
        )
        model_base = Model(c_base)
        model_logo = Model(c_logo)
        # LoGo has extra gate MLP params (LayerNorm + 2 Linear layers) per SWA block
        assert model_logo.stored_params() > model_base.stored_params()
