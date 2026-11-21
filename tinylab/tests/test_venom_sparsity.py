"""Unit tests for Venom 2:4 Activation Sparsity (arXiv:2602.06183)."""

import pytest
import torch
import torch.nn as nn
from tinylab.model.venom_sparsity import VenomSparsity, apply_24_sparsity


class TestVenomSparsityModule:
    """Tests for VenomSparsity nn.Module."""

    def test_init_defaults(self):
        m = VenomSparsity()
        assert m.sparsity == 0.5

    def test_init_custom(self):
        m = VenomSparsity(sparsity=0.75)
        assert m.sparsity == 0.75

    def test_forward_zero_sparsity(self):
        m = VenomSparsity(sparsity=0.0)
        x = torch.randn(2, 4, 16)
        out = m(x)
        assert torch.allclose(out, x)

    def test_forward_shape_preserved(self):
        m = VenomSparsity(sparsity=0.5)
        for shape in [(1, 8, 16), (2, 32, 256), (4, 128, 512)]:
            x = torch.randn(*shape)
            out = m(x)
            assert out.shape == torch.Size(shape)

    def test_forward_no_nan(self):
        m = VenomSparsity(sparsity=0.5)
        x = torch.randn(2, 4, 16)
        out = m(x)
        assert not torch.isnan(out).any()
        assert not torch.isinf(out).any()

    def test_gradient_flow(self):
        m = VenomSparsity(sparsity=0.5)
        x = torch.randn(2, 4, 16, requires_grad=True)
        out = m(x)
        loss = out.sum()
        loss.backward()
        assert x.grad is not None
        assert not torch.isnan(x.grad).any()

    def test_topk_2_pattern(self):
        """Verify that exactly 2 of every 4 elements are kept."""
        m = VenomSparsity(sparsity=0.5)
        x = torch.tensor([[[1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0]]])
        out = m(x)
        # First group [1,2,3,4] -> keep top 2: [0,0,3,4]
        assert out[0, 0, 0] == 0.0
        assert out[0, 0, 1] == 0.0
        assert out[0, 0, 2] == 3.0
        assert out[0, 0, 3] == 4.0
        # Second group [5,6,7,8] -> keep top 2: [0,0,7,8]
        assert out[0, 0, 4] == 0.0
        assert out[0, 0, 5] == 0.0
        assert out[0, 0, 6] == 7.0
        assert out[0, 0, 7] == 8.0

    def test_extra_repr(self):
        m = VenomSparsity(sparsity=0.5)
        assert "0.5" in m.extra_repr()


class TestApply24Sparsity:
    """Tests for apply_24_sparsity functional interface."""

    def test_zero_sparsity_identity(self):
        x = torch.randn(2, 4, 16)
        out = apply_24_sparsity(x, sparsity=0.0)
        assert torch.allclose(out, x)

    def test_shape_preserved(self):
        x = torch.randn(4, 128)
        out = apply_24_sparsity(x, sparsity=0.5)
        assert out.shape == x.shape

    def test_exactly_2_of_4_kept(self):
        """Each group of 4 should have exactly 2 non-zero values."""
        x = torch.tensor([[1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0]])
        out = apply_24_sparsity(x, sparsity=0.5)
        # Count non-zero values in each group of 4
        for i in range(0, 8, 4):
            group = out[0, i:i+4]
            non_zero = (group != 0).sum().item()
            assert non_zero == 2, f"Group {i//4} has {non_zero} non-zero values, expected 2"

    def test_topk_values_kept(self):
        """The 2 largest values in each group of 4 should be kept."""
        x = torch.tensor([[-10.0, -5.0, 0.0, 5.0]])
        out = apply_24_sparsity(x, sparsity=0.5)
        # Top 2 of [-10, -5, 0, 5] are [0, 5]
        assert out[0, 0] == 0.0
        assert out[0, 1] == 0.0
        assert out[0, 2] == 0.0
        assert out[0, 3] == 5.0

    def test_non_divisible_by_4(self):
        """Test with F dimension not divisible by 4 (padding should be applied)."""
        x = torch.randn(2, 7)  # 7 not divisible by 4
        out = apply_24_sparsity(x, sparsity=0.5)
        assert out.shape == x.shape

    def test_gradient_flow(self):
        x = torch.randn(2, 4, 16, requires_grad=True)
        out = apply_24_sparsity(x, sparsity=0.5)
        loss = out.sum()
        loss.backward()
        assert x.grad is not None
        assert not torch.isnan(x.grad).any()

    def test_deterministic(self):
        """2:4 sparsity is deterministic (same pattern every forward)."""
        x = torch.randn(2, 4, 16)
        out1 = apply_24_sparsity(x, sparsity=0.5)
        out2 = apply_24_sparsity(x, sparsity=0.5)
        assert torch.allclose(out1, out2)
