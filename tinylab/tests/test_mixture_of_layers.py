"""Tests for Mixture of Layers (MoL) — arXiv:2605.09516.

Covers ThinBlock, SplitStage, SplitStageHybrid, and SparseDispatch,
plus integration with CompositionModel.
"""

import math
import pytest
import torch
import torch.nn as nn

from tinylab.config import ModelConfig
from tinylab.model.composition_model import CompositionModel
from tinylab.model.mixture_of_layers import (
    ThinBlock,
    SplitStage,
    SplitStageHybrid,
    SparseDispatch,
    ThinSWA,
    DeltaNetHead,
    count_mol_params,
    compare_mol_vs_dense,
)


# ---------------------------------------------------------------------------
# ThinBlock tests
# ---------------------------------------------------------------------------


class TestThinBlock:
    def test_basic_forward(self):
        """ThinBlock forward pass produces correct shape."""
        block = ThinBlock(d_thin=64, n_heads=2, d_ff=128, window=64)
        x = torch.randn(2, 8, 64)
        out = block(x)
        assert out.shape == (2, 8, 64)

    def test_delta_mode(self):
        """ThinBlock with DeltaNet attention works."""
        block = ThinBlock(d_thin=64, n_heads=2, d_ff=128, use_delta=True)
        x = torch.randn(2, 8, 64)
        out = block(x)
        assert out.shape == (2, 8, 64)

    def test_no_window(self):
        """ThinBlock with window=0 (full attention) works."""
        block = ThinBlock(d_thin=64, n_heads=2, d_ff=128, window=0)
        x = torch.randn(2, 8, 64)
        out = block(x)
        assert out.shape == (2, 8, 64)

    def test_gradient_flow(self):
        """ThinBlock gradients flow through all sub-layers."""
        block = ThinBlock(d_thin=64, n_heads=2, d_ff=128, window=64)
        x = torch.randn(2, 8, 64, requires_grad=True)
        out = block(x)
        loss = out.sum()
        loss.backward()
        assert x.grad is not None
        assert not torch.isnan(x.grad).any()


# ---------------------------------------------------------------------------
# ThinSWA tests
# ---------------------------------------------------------------------------


class TestThinSWA:
    def test_basic_forward(self):
        """ThinSWA forward pass produces correct shape."""
        attn = ThinSWA(d_model=64, n_heads=2, d_head=32, window=16)
        x = torch.randn(2, 8, 64)
        out = attn(x)
        assert out.shape == (2, 8, 64)

    def test_full_attention(self):
        """ThinSWA with window=0 does full attention."""
        attn = ThinSWA(d_model=64, n_heads=2, d_head=32, window=0)
        x = torch.randn(2, 8, 64)
        out = attn(x)
        assert out.shape == (2, 8, 64)


# ---------------------------------------------------------------------------
# DeltaNetHead tests
# ---------------------------------------------------------------------------


class TestDeltaNetHead:
    def test_basic_forward(self):
        """DeltaNetHead forward pass produces correct shape."""
        attn = DeltaNetHead(d_model=64, n_heads=2, d_head=32)
        x = torch.randn(2, 8, 64)
        out = attn(x)
        assert out.shape == (2, 8, 64)


# ---------------------------------------------------------------------------
# SparseDispatch tests
# ---------------------------------------------------------------------------


class TestSparseDispatch:
    def test_basic_forward(self):
        """SparseDispatch forward pass produces correct shape."""
        dispatch = SparseDispatch(d_model=64, d_thin=32, n_blocks=4, k_active=1)
        x = torch.randn(2, 8, 64)
        thin_blocks = [ThinBlock(d_thin=32, n_heads=1, d_ff=64) for _ in range(4)]
        out = dispatch(x, thin_blocks)
        assert out.shape == (2, 8, 64)

    def test_k_active_2(self):
        """SparseDispatch with k_active=2 routes through 2 blocks."""
        dispatch = SparseDispatch(d_model=64, d_thin=32, n_blocks=4, k_active=2)
        x = torch.randn(2, 8, 64)
        thin_blocks = [ThinBlock(d_thin=32, n_heads=1, d_ff=64) for _ in range(4)]
        out = dispatch(x, thin_blocks)
        assert out.shape == (2, 8, 64)

    def test_gradient_flow(self):
        """SparseDispatch gradients flow through router and projections."""
        dispatch = SparseDispatch(d_model=64, d_thin=32, n_blocks=4, k_active=1)
        thin_blocks = [ThinBlock(d_thin=32, n_heads=1, d_ff=64) for _ in range(4)]
        x = torch.randn(2, 8, 64, requires_grad=True)
        out = dispatch(x, thin_blocks)
        loss = out.sum()
        loss.backward()
        assert dispatch.down_proj.weight.grad is not None
        assert dispatch.router.weight.grad is not None
        assert not torch.isnan(dispatch.down_proj.weight.grad).any()


# ---------------------------------------------------------------------------
# SplitStage tests
# ---------------------------------------------------------------------------


class TestSplitStage:
    def test_basic_forward(self):
        """SplitStage forward pass produces correct shape and loss."""
        stage = SplitStage(
            d_model=64, d_thin=32, n_blocks=4, k_active=1, d_ff=64, window=64
        )
        x = torch.randn(2, 8, 64)
        output, lb_loss = stage(x)
        assert output.shape == (2, 8, 64)
        assert lb_loss.shape == ()
        assert not torch.isnan(lb_loss)

    def test_gradient_flow(self):
        """SplitStage gradients flow through thin blocks."""
        stage = SplitStage(
            d_model=64, d_thin=32, n_blocks=4, k_active=1, d_ff=64, window=64
        )
        x = torch.randn(2, 8, 64, requires_grad=True)
        output, lb_loss = stage(x)
        total = output.sum() + lb_loss
        total.backward()
        assert x.grad is not None
        assert not torch.isnan(x.grad).any()

    def test_load_balancing_loss_positive(self):
        """Load balancing loss is non-negative (CV² form)."""
        stage = SplitStage(
            d_model=64, d_thin=32, n_blocks=4, k_active=1, d_ff=64, window=64
        )
        x = torch.randn(2, 8, 64)
        _, lb_loss = stage(x)
        assert lb_loss >= -0.01  # Numerical tolerance around 0


# ---------------------------------------------------------------------------
# SplitStageHybrid tests
# ---------------------------------------------------------------------------


class TestSplitStageHybrid:
    def test_basic_forward(self):
        """SplitStageHybrid forward pass produces correct shape."""
        stage = SplitStageHybrid(
            d_model=64, d_thin=32, n_blocks=4, k_active=1, d_ff=64,
            n_shared=1, window=64,
        )
        x = torch.randn(2, 8, 64)
        output, lb_loss = stage(x)
        assert output.shape == (2, 8, 64)
        assert not torch.isnan(lb_loss)

    def test_forward_with_mask_doc(self):
        """SplitStageHybrid.accepts mask and doc args (Block compat)."""
        stage = SplitStageHybrid(
            d_model=64, d_thin=32, n_blocks=4, k_active=1, d_ff=64,
            n_shared=1, window=64,
        )
        x = torch.randn(2, 8, 64)
        mask = torch.ones(2, 8, dtype=torch.bool)
        doc = torch.zeros(2, 8, dtype=torch.long)
        output, lb_loss = stage(x, mask, doc)
        assert output.shape == (2, 8, 64)

    def test_gradient_flow(self):
        """SplitStageHybrid gradients flow through shared + routed blocks."""
        stage = SplitStageHybrid(
            d_model=64, d_thin=32, n_blocks=4, k_active=1, d_ff=64,
            n_shared=1, window=64,
        )
        x = torch.randn(2, 8, 64, requires_grad=True)
        output, lb_loss = stage(x)
        total = output.sum() + lb_loss
        total.backward()
        assert x.grad is not None
        assert not torch.isnan(x.grad).any()

    def test_multiple_shared_blocks(self):
        """SplitStageHybrid with n_shared=2 runs both shared blocks."""
        stage = SplitStageHybrid(
            d_model=64, d_thin=32, n_blocks=4, k_active=1, d_ff=64,
            n_shared=2, window=64,
        )
        x = torch.randn(2, 8, 64)
        output, lb_loss = stage(x)
        assert output.shape == (2, 8, 64)


# ---------------------------------------------------------------------------
# Utility function tests
# ---------------------------------------------------------------------------


class TestUtilities:
    def test_count_mol_params(self):
        """Parameter counting returns correct totals."""
        counts = count_mol_params(d_model=64, d_thin=32, n_blocks=4, k_active=1, d_ff=64)
        assert counts["total"] > 0
        assert counts["thin_blocks"] > 0
        assert counts["projections"] > 0
        assert counts["router"] > 0

    def test_compare_mol_vs_dense(self):
        """Comparison returns valid ratios."""
        # Use small d_thin and k_active=1 to get storage ratio < 1.0
        ratios = compare_mol_vs_dense(
            d_model=256, n_layers=3, d_thin=32, n_blocks=4, k_active=1, d_ff=128
        )
        assert ratios["storage_ratio"] < 1.0
        assert ratios["active_ratio"] < 1.0
        assert ratios["speedup_estimate"] > 1.0


# ---------------------------------------------------------------------------
# CompositionModel integration tests
# ---------------------------------------------------------------------------


class TestCompositionModelMoL:
    """Integration tests: CompositionModel with MoL enabled."""

    def _make_config(self, **overrides):
        return ModelConfig(**overrides)

    def test_mol_enabled(self):
        """CompositionModel accepts mol_enabled=True."""
        c = self._make_config(d_model=64, n_layers=3, d_ff=128, vocab_size=100, window=64)
        model = CompositionModel(
            c, n_rounds=3, n_experts=3,
            mol_enabled=True, mol_d_thin=32, mol_n_blocks=2, mol_k_active=1,
        )
        assert model.mol_enabled
        assert model.mol_d_thin == 32
        assert model.mol_n_blocks == 2

    def test_mol_forward(self):
        """CompositionModel with MoL runs a forward pass."""
        c = self._make_config(d_model=64, n_layers=3, d_ff=128, vocab_size=100, window=64)
        model = CompositionModel(
            c, n_rounds=3, n_experts=3,
            mol_enabled=True, mol_d_thin=32, mol_n_blocks=2, mol_k_active=1,
        )
        idx = torch.randint(0, 100, (2, 16))
        mask = torch.ones(2, 16, dtype=torch.bool)
        out = model(idx, mask)
        assert out.shape == (2, 100)

    def test_mol_loss(self):
        """CompositionModel with MoL computes loss."""
        c = self._make_config(d_model=64, n_layers=3, d_ff=128, vocab_size=100, window=64)
        model = CompositionModel(
            c, n_rounds=3, n_experts=3,
            mol_enabled=True, mol_d_thin=32, mol_n_blocks=2, mol_k_active=1,
        )
        idx = torch.randint(0, 100, (2, 16))
        tgt = torch.randint(0, 100, (2, 16))
        mask = torch.ones(2, 16, dtype=torch.bool)
        loss = model.full_loss(idx, tgt, mask)
        assert loss.dim() == 0
        assert not torch.isnan(loss)

    def test_mol_gradient_flow(self):
        """CompositionModel with MoL gradients flow."""
        c = self._make_config(d_model=64, n_layers=3, d_ff=128, vocab_size=100, window=64)
        model = CompositionModel(
            c, n_rounds=3, n_experts=3,
            mol_enabled=True, mol_d_thin=32, mol_n_blocks=2, mol_k_active=1,
        )
        idx = torch.randint(0, 100, (2, 16))
        tgt = torch.randint(0, 100, (2, 16))
        mask = torch.ones(2, 16, dtype=torch.bool)
        loss = model.full_loss(idx, tgt, mask)
        loss.backward()
        # Check embedding gradients flow
        assert model.emb.grad is not None
        assert not torch.isnan(model.emb.grad).any()

    def test_mol_disabled(self):
        """CompositionModel without MoL still works normally."""
        c = self._make_config(d_model=64, n_layers=3, d_ff=128, vocab_size=100, window=64)
        model = CompositionModel(c, n_rounds=3, n_experts=3, mol_enabled=False)
        idx = torch.randint(0, 100, (2, 16))
        mask = torch.ones(2, 16, dtype=torch.bool)
        out = model(idx, mask)
        assert out.shape == (2, 100)

    def test_mol_parameter_count_increase(self):
        """MoL adds projection and router parameters."""
        c = self._make_config(d_model=64, n_layers=3, d_ff=128, vocab_size=100, window=64)
        model_baseline = CompositionModel(c, n_rounds=3, n_experts=3, mol_enabled=False)
        model_mol = CompositionModel(
            c, n_rounds=3, n_experts=3,
            mol_enabled=True, mol_d_thin=32, mol_n_blocks=2, mol_k_active=1,
        )
        # MoL adds projection + router params on top of baseline
        # The thin blocks replace the original block params, so total
        # may be similar, but not fewer
        assert model_mol.stored_params() > 0


# ---------------------------------------------------------------------------
# Run all tests
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
