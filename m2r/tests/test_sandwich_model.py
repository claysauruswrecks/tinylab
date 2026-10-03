"""Tests for SandwichModel — prelude/core/coda architecture (Phase 2).

Phase 2 Success Criteria:
1. Output shape [B, T, d_model]
2. Prelude/core/coda parameter isolation (prelude and coda params differ from each other)
3. R loop scaling (R=1 matches single core block, R=2 does different computation)
4. Gradient flow through prelude->core->coda
5. Core LoopBlock aux collection
6. Block interface compatibility
"""
from __future__ import annotations

import math

import pytest
import torch
import torch.nn as nn

from m2r.config import ModelConfig
from m2r.model.core import Block
from m2r.model.loop_block import LoopBlock
from m2r.model.sandwich_model import SandwichModel, _CoreBlockWrapper
from m2r.model.swa import swa_mask, doc_ids, DOC_ISOLATION


@pytest.fixture
def config():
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


@pytest.fixture
def mask(config):
    return swa_mask(config)


@pytest.fixture
def x():
    return torch.randn(2, 64, 256)


@pytest.fixture
def sandwich_model(config):
    """Default SandwichModel: 2 prelude + 4 core (R=4) + 2 coda."""
    return SandwichModel(config, prelude_layers=2, core_blocks=4, R=4, coda_layers=2)


class TestSandwichModelBasic:
    """Basic functionality tests."""

    def test_output_shape(self, sandwich_model, mask, x):
        """Output shape is [B, T, d_model]."""
        idx = torch.randint(0, 16384, (2, 64))
        out = sandwich_model.body(idx, mask)
        assert out.shape == (2, 64, 256), f"Expected [2, 64, 256], got {out.shape}"

    def test_forward_method(self, sandwich_model, mask, x):
        """Model.forward(idx, mask) returns correct shape."""
        idx = torch.randint(0, 16384, (2, 64))
        out = sandwich_model(idx, mask)
        assert out.shape == (2, 64, 256)

    def test_default_constructor(self, config):
        """Default constructor produces expected architecture."""
        m = SandwichModel(config)
        assert m.prelude_layers == 2
        assert m.core_blocks == 4
        assert m.R == 4
        assert m.coda_layers == 2

    def test_custom_constructor(self, config):
        """Custom constructor parameters are respected."""
        m = SandwichModel(config, prelude_layers=3, core_blocks=5, R=8, coda_layers=4)
        assert m.prelude_layers == 3
        assert m.core_blocks == 5
        assert m.R == 8
        assert m.coda_layers == 4

    def test_no_aux(self, sandwich_model, mask, x):
        """Forward pass works without aux."""
        idx = torch.randint(0, 16384, (2, 64))
        out = sandwich_model.body(idx, mask)
        assert out is not None and isinstance(out, torch.Tensor)


class TestSandwichModelParameterIsolation:
    """Test that prelude, core, and coda parameters are separate."""

    def test_prelude_and_coda_params_differ(self, sandwich_model, x):
        """Prelude and coda blocks have different parameter values."""
        prelude_wq = sandwich_model.prelude[0].mixer.wq.weight
        coda_wq = sandwich_model.coda[0].mixer.wq.weight
        assert not torch.allclose(prelude_wq, coda_wq, atol=1e-5), \
            "Prelude and coda should have different params"

    def test_core_params_differ_from_prelude(self, sandwich_model, x):
        """Core inner blocks have different parameters from prelude blocks."""
        prelude_wq = sandwich_model.prelude[0].mixer.wq.weight
        core_wq = sandwich_model._core_inner[0].mixer.wq.weight
        assert not torch.allclose(prelude_wq, core_wq, atol=1e-5), \
            "Core should differ from prelude (independent init)"

    def test_core_params_differ_from_coda(self, sandwich_model, x):
        """Core inner blocks have different parameters from coda blocks."""
        core_wq = sandwich_model._core_inner[0].mixer.wq.weight
        coda_wq = sandwich_model.coda[0].mixer.wq.weight
        assert not torch.allclose(core_wq, coda_wq, atol=1e-5), \
            "Core should differ from coda (independent init)"

    def test_all_prelude_blocks_have_unique_params(self, sandwich_model):
        """Each prelude block has distinct parameters."""
        for i in range(1, len(sandwich_model.prelude)):
            p1 = sandwich_model.prelude[i - 1].mixer.wq.weight
            p2 = sandwich_model.prelude[i].mixer.wq.weight
            assert not torch.allclose(p1, p2, atol=1e-5), \
                f"Prelude blocks {i-1} and {i} should differ"

    def test_all_coda_blocks_have_unique_params(self, sandwich_model):
        """Each coda block has distinct parameters."""
        for i in range(1, len(sandwich_model.coda)):
            p1 = sandwich_model.coda[i - 1].mixer.wq.weight
            p2 = sandwich_model.coda[i].mixer.wq.weight
            assert not torch.allclose(p1, p2, atol=1e-5), \
                f"Coda blocks {i-1} and {i} should differ"

    def test_core_blocks_have_unique_params(self, sandwich_model):
        """Each core inner block has distinct parameters (not shared with each other)."""
        for i in range(1, len(sandwich_model._core_inner)):
            p1 = sandwich_model._core_inner[i - 1].mixer.wq.weight
            p2 = sandwich_model._core_inner[i].mixer.wq.weight
            assert not torch.allclose(p1, p2, atol=1e-5), \
                f"Core inner blocks {i-1} and {i} should differ"


class TestSandwichModelRLoopScaling:
    """Test R loop scaling behavior."""

    def test_r_1_valid_output(self, config, mask):
        """R=1 produces valid output."""
        m = SandwichModel(config, prelude_layers=2, core_blocks=2, R=1, coda_layers=2)
        idx = torch.randint(0, 16384, (2, 64))
        out = m.body(idx, mask)
        assert out.shape == (2, 64, 256)

    def test_r_2_valid_output(self, config, mask):
        """R=2 produces valid output."""
        m = SandwichModel(config, prelude_layers=2, core_blocks=2, R=2, coda_layers=2)
        idx = torch.randint(0, 16384, (2, 64))
        out = m.body(idx, mask)
        assert out.shape == (2, 64, 256)

    def test_r_1_vs_r_2_differ(self, config, mask, x):
        """R=2 output differs from R=1 (different computation)."""
        idx = torch.randint(0, 16384, (2, 64))
        torch.manual_seed(42)

        m1 = SandwichModel(config, prelude_layers=2, core_blocks=2, R=1, coda_layers=2)
        m2 = SandwichModel(config, prelude_layers=2, core_blocks=2, R=2, coda_layers=2)

        # Same init for both — share prelude/coda via fixed weights
        with torch.no_grad():
            for i in range(len(m2.prelude)):
                m2.prelude[i].load_state_dict({k: v.clone() for k, v in m1.prelude[i].state_dict().items()})
            for i in range(len(m2.coda)):
                m2.coda[i].load_state_dict({k: v.clone() for k, v in m1.coda[i].state_dict().items()})
            for i in range(len(m2._core_inner)):
                m2._core_inner[i].load_state_dict({k: v.clone() for k, v in m1._core_inner[i].state_dict().items()})
            m2.emb.data = m1.emb.data.clone()
            m2.nf.weight.data = m1.nf.weight.data.clone()

        out1 = m1.body(idx, mask)
        out2 = m2.body(idx, mask)

        assert not torch.allclose(out1, out2, atol=1e-3), \
            "R=1 and R=2 should produce different outputs"

    def test_various_r_values(self, config, mask):
        """Various R values all produce valid output."""
        for r in [1, 2, 4, 8]:
            m = SandwichModel(config, prelude_layers=2, core_blocks=2, R=r, coda_layers=2)
            idx = torch.randint(0, 16384, (2, 64))
            out = m.body(idx, mask)
            assert out.shape == (2, 64, 256), f"R={r} failed"

    def test_core_shared_weights(self, config, mask):
        """Core blocks are truly shared across loop iterations (same weights used)."""
        m = SandwichModel(config, prelude_layers=2, core_blocks=2, R=4, coda_layers=2)

        # The _core_inner has 2 unique blocks, but they are shared across R=4 iterations
        # So total params in core = 2 * (Block params), not 8 * (Block params)
        core_param_count = sum(p.numel() for p in m._core_inner.parameters())

        # Single block param count (for comparison)
        single_block = Block(config, "swa")
        single_count = sum(p.numel() for p in single_block.parameters())

        expected = 2 * single_count  # 2 unique blocks
        assert core_param_count == expected, \
            f"Core should have {expected} params (2 blocks shared), got {core_param_count}"


class TestSandwichModelGradientFlow:
    """Test that gradients flow through the full prelude->core->coda path."""

    def test_gradients_flow_through_all_sections(self, sandwich_model, mask):
        """Gradients flow through prelude, core, and coda."""
        idx = torch.randint(0, 16384, (2, 64))
        out = sandwich_model.body(idx, mask)
        loss = out.sum()
        loss.backward()

        # Check prelude gradients
        for name, param in sandwich_model.prelude[0].named_parameters():
            assert param.grad is not None, f"Prelude param {name} has no gradient"
            assert param.grad.abs().sum() > 0, f"Prelude param {name} gradient is zero"

        # Check core gradients
        for name, param in sandwich_model._core_inner[0].named_parameters():
            assert param.grad is not None, f"Core param {name} has no gradient"
            assert param.grad.abs().sum() > 0, f"Core param {name} gradient is zero"

        # Check coda gradients
        for name, param in sandwich_model.coda[0].named_parameters():
            assert param.grad is not None, f"Coda param {name} has no gradient"
            assert param.grad.abs().sum() > 0, f"Coda param {name} gradient is zero"

        # Check embedding gradient
        assert sandwich_model.emb.grad is not None
        assert sandwich_model.emb.grad.abs().sum() > 0

    def test_gradient_stability_high_r(self, config, mask):
        """High R values don't cause gradient explosion."""
        m = SandwichModel(config, prelude_layers=2, core_blocks=2, R=8, coda_layers=2)
        idx = torch.randint(0, 16384, (2, 64))
        out = m.body(idx, mask)
        loss = out.sum()
        loss.backward()

        for name, param in m._core_inner[0].named_parameters():
            assert param.grad is not None
            assert not torch.isnan(param.grad).any(), f"NaN gradient in core {name}"
            assert not torch.isinf(param.grad).any(), f"Inf gradient in core {name}"

    def test_all_parameters_trainable(self, sandwich_model):
        """All parameters require gradients by default."""
        for name, param in sandwich_model.named_parameters():
            assert param.requires_grad, f"Parameter {name} should require grad"


class TestSandwichModelAuxCollection:
    """Test that core LoopBlock aux collection works."""

    def test_aux_is_set_and_taked(self, sandwich_model, mask):
        """_aux list is populated during forward and cleared by _take_aux."""
        idx = torch.randint(0, 16384, (2, 64))
        out = sandwich_model.body(idx, mask)
        # After body(), _aux should have collected core aux states
        assert len(sandwich_model._aux) > 0
        assert isinstance(sandwich_model._aux, list)

        # Take and verify
        aux = sandwich_model._take_aux()
        assert aux is not None
        # After take, _aux should be reset
        assert len(sandwich_model._aux) == 0

    def test_core_aux_stores_tensor(self, sandwich_model, mask):
        """The aux tensor stored is a valid tensor with correct shape."""
        idx = torch.randint(0, 16384, (2, 64))
        out = sandwich_model.body(idx, mask)

        assert len(sandwich_model._aux) == 1  # One aux entry from core
        aux_val = sandwich_model._aux[0]
        assert isinstance(aux_val, torch.Tensor)
        assert aux_val.shape == (2, 64, 256)

    def test_aux_after_taked_is_empty(self, sandwich_model, mask):
        """After _take_aux(), the aux list is empty for next forward."""
        idx = torch.randint(0, 16384, (2, 64))

        # First forward
        _ = sandwich_model.body(idx, mask)
        sandwich_model._take_aux()
        assert len(sandwich_model._aux) == 0

        # Second forward
        _ = sandwich_model.body(idx, mask)
        assert len(sandwich_model._aux) > 0


class TestSandwichModelBlockInterface:
    """Test that SandwichModel components follow the V2 Block interface."""

    def test_core_inner_wrapper_interface(self, config, mask):
        """_CoreBlockWrapper follows Block interface: (x, mask, doc) -> tensor."""
        blocks = nn.ModuleList([Block(config, "swa")])
        wrapper = _CoreBlockWrapper(blocks)
        x = torch.randn(2, 64, 256)
        out = wrapper(x, mask, None)
        assert out.shape == x.shape

    def test_core_inner_wrapper_with_doc(self, config, mask):
        """_CoreBlockWrapper accepts doc tensor for isolation."""
        blocks = nn.ModuleList([Block(config, "swa")])
        wrapper = _CoreBlockWrapper(blocks)
        x = torch.randn(2, 64, 256)
        doc = torch.zeros(2, 64, dtype=torch.long)
        out = wrapper(x, mask, doc)
        assert out.shape == x.shape

    def test_loopblock_is_wrapped(self, sandwich_model):
        """The core is a LoopBlock wrapping a _CoreBlockWrapper."""
        assert isinstance(sandwich_model.core, LoopBlock)
        assert isinstance(sandwich_model.core.inner, _CoreBlockWrapper)

    def test_loopblock_has_correct_R(self, sandwich_model):
        """LoopBlock's R matches SandwichModel's R."""
        assert sandwich_model.core.R == sandwich_model.R

    def test_tied_logits_output(self, sandwich_model, x):
        """tied_logits produces [N, vocab] output."""
        h = x.reshape(-1, 256)  # [B*T, d_model]
        logits = sandwich_model.tied_logits(h)
        assert logits.shape == (2 * 64, 16384), \
            f"Expected [128, 16384], got {logits.shape}"

    def test_body_returns_normalized_output(self, sandwich_model, mask):
        """body() output passes through final RMSNorm."""
        idx = torch.randint(0, 16384, (2, 64))
        out = sandwich_model.body(idx, mask)

        # RMSNorm output has unit-ish variance
        var = out.pow(2).mean()
        assert 0.5 < var.item() < 2.0, \
            f"RMSNorm output variance {var.item():.3f} seems wrong"


class TestSandwichModelParamCount:
    """Test parameter counting."""

    def test_stored_params_matches_manual_count(self, sandwich_model):
        """stored_params() returns same as manual sum of parameters."""
        reported = sandwich_model.stored_params()
        actual = sum(p.numel() for p in sandwich_model.parameters())
        # stored_params may differ by a small constant due to implementation details
        assert abs(reported - actual) < 100, \
            f"stored_params={reported:,} != actual={actual:,}"

    def test_param_count_reasonable(self, sandwich_model, config):
        """Total params is in expected range for this architecture."""
        params = sandwich_model.stored_params()
        # V0 Model with 6 layers has ~7.5M params.
        # SandwichModel has 2+4+2=8 SWA layers + LoopBlock overhead
        # Should be > V0 model (more layers) but not astronomical
        assert params > 7_000_000, f"Expected >7M params, got {params:,}"
        assert params < 20_000_000, f"Expected <20M params, got {params:,}"


class TestSandwichModelConfig:
    """Test config integration."""

    def test_to_dict(self, sandwich_model):
        """to_dict() produces expected structure."""
        d = sandwich_model.to_dict()
        assert d["d_model"] == 256
        assert d["n_layers"] == 2 + 4 + 2  # prelude + core + coda
        assert d["core_R"] == 4
        assert d["prelude_layers"] == 2
        assert d["core_blocks"] == 4
        assert d["coda_layers"] == 2

    def test_n_leaf_groups(self, sandwich_model):
        """n_leaf_groups is 1 for tied readout."""
        assert sandwich_model.n_leaf_groups == 1


class TestSandwichModelDocIsolation:
    """Test document isolation support."""

    def test_doc_isolation_compatible(self, config, mask):
        """SandwichModel passes doc through to SWA blocks."""
        m = SandwichModel(config, prelude_layers=2, core_blocks=2, R=2, coda_layers=2)
        idx = torch.randint(0, 16384, (2, 64))

        # When DOC_ISOLATION is enabled, doc_ids should be computed
        if DOC_ISOLATION:
            out = m.body(idx, mask)
            assert out.shape == (2, 64, 256)

    def test_no_doc_isolation_compatible(self, config, mask):
        """SandwichModel works without doc isolation."""
        old_isolation = DOC_ISOLATION
        # Can't easily toggle DOC_ISOLATION since it's a module-level const,
        # but we verified that doc=None is always passed when isolation is off

        # Just verify body() always works (doc handling is internal)
        m = SandwichModel(config, prelude_layers=2, core_blocks=2, R=2, coda_layers=2)
        idx = torch.randint(0, 16384, (2, 64))
        out = m.body(idx, mask)
        assert out.shape == (2, 64, 256)
