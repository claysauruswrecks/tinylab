"""Unit tests for StochasticActivation (arXiv:2509.22358)."""

import pytest
import torch
import torch.nn as nn
import torch.nn.functional as F
from tinylab.model.stochastic_act import StochasticActivation, apply_stochastic_activation


class TestStochasticActivationModule:
    """Tests for StochasticActivation nn.Module."""

    def test_init_defaults(self):
        m = StochasticActivation()
        assert m.activation == "silu"
        assert m.sparsity == 0.9
        assert m.temperature == 0.1

    def test_init_custom(self):
        m = StochasticActivation(activation="gelu", sparsity=0.7, temperature=0.5)
        assert m.activation == "gelu"
        assert m.sparsity == 0.7
        assert m.temperature == 0.5

    def test_forward_train_silu(self):
        m = StochasticActivation(activation="silu", sparsity=0.5)
        m.train()
        x = torch.randn(2, 4, 16)
        out = m(x)
        assert out.shape == x.shape
        assert not torch.isnan(out).any()
        # In training mode, output should not equal x (mask applied)
        # With sparsity=0.5, roughly half the activations are zeroed
        # (using straight-through estimator, so gradients flow)

    def test_forward_train_gelu(self):
        m = StochasticActivation(activation="gelu", sparsity=0.5)
        m.train()
        x = torch.randn(2, 4, 16)
        out = m(x)
        assert out.shape == x.shape
        assert not torch.isnan(out).any()

    def test_forward_train_relu(self):
        m = StochasticActivation(activation="relu", sparsity=0.5)
        m.train()
        x = torch.randn(2, 4, 16)
        out = m(x)
        assert out.shape == x.shape
        assert not torch.isnan(out).any()

    def test_forward_inference_relu(self):
        m = StochasticActivation(activation="silu", sparsity=0.9)
        m.eval()
        x = torch.randn(2, 4, 16)
        out = m(x)
        expected = torch.relu(x)
        assert torch.allclose(out, expected)

    def test_forward_zero_sparsity_train(self):
        m = StochasticActivation(sparsity=0.0)
        m.train()
        x = torch.randn(2, 4, 16)
        out = m(x)
        # With zero sparsity, mask is all ones, straight-through gives base
        assert out.shape == x.shape
        assert not torch.isnan(out).any()

    def test_forward_gradient_flow_train(self):
        m = StochasticActivation(sparsity=0.5)
        m.train()
        x = torch.randn(2, 4, 16, requires_grad=True)
        out = m(x)
        loss = out.sum()
        loss.backward()
        assert x.grad is not None
        assert not torch.isnan(x.grad).any()

    def test_forward_shape_preserved(self):
        m = StochasticActivation(sparsity=0.9)
        m.train()
        for shape in [(1, 1, 8), (2, 32, 256), (4, 128, 512)]:
            x = torch.randn(*shape)
            out = m(x)
            assert out.shape == torch.Size(shape)

    def test_extra_repr(self):
        m = StochasticActivation(activation="silu", sparsity=0.9, temperature=0.1)
        repr_str = m.extra_repr()
        assert "silu" in repr_str
        assert "0.9" in repr_str
        assert "0.1" in repr_str


class TestStochasticActivationFunctional:
    """Tests for apply_stochastic_activation functional interface."""

    def test_inference_relu(self):
        x = torch.randn(2, 4, 16)
        out = apply_stochastic_activation(x, training=False)
        expected = torch.relu(x)
        assert torch.allclose(out, expected)

    def test_zero_sparsity_returns_base(self):
        x = torch.randn(2, 4, 16)
        out = apply_stochastic_activation(x, activation="silu", sparsity=0.0, training=True)
        base = F.silu(x)
        # With sparsity=0, mask is all ones, output should equal base
        assert torch.allclose(out, base)

    def test_gradient_flow(self):
        x = torch.randn(2, 4, 16, requires_grad=True)
        out = apply_stochastic_activation(x, activation="silu", sparsity=0.5, training=True)
        loss = out.sum()
        loss.backward()
        assert x.grad is not None
        assert not torch.isnan(x.grad).any()

    def test_shape_preserved(self):
        x = torch.randn(1, 64, 128)
        out = apply_stochastic_activation(x, sparsity=0.9, training=True)
        assert out.shape == x.shape

    def test_invalid_activation_defaults_to_relu(self):
        x = torch.randn(2, 4, 16)
        out = apply_stochastic_activation(x, activation="invalid", sparsity=0.5, training=True)
        # Should not raise, should treat as relu
        assert out.shape == x.shape
        assert not torch.isnan(out).any()
