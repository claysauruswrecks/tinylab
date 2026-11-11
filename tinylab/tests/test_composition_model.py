"""Phase 16 CompositionModel — combined Sandwich + MoR + DeepLoop tests."""

from __future__ import annotations

import math

import torch
import torch.nn as nn

from tinylab.config import ModelConfig
from tinylab.model.composition_model import CompositionModel
from tinylab.model.mor_router import MoRRouter


def _cfg(**kw) -> ModelConfig:
    base = dict(
        d_model=128,
        n_layers=3,
        layer_types=tuple("swa" for _ in range(3)),
        q_heads=2,
        d_head=32,
        kv_heads=1,
        window=256,
        d_state=32,
        d_ff=512,
        vocab_size=16384,
    )
    base.update(kw)
    return ModelConfig(**base)


class TestCompositionInit:
    def test_default_params(self):
        """CompositionModel initializes with default config params."""
        c = _cfg()
        m = CompositionModel(c)
        assert m.n_rounds == 3
        assert m.n_experts == 3  # default matches n_rounds
        assert m.re_inject is True
        assert m.n_blocks == 3
        # Layer 0 is the anchor
        assert m.layer0 is m.blocks[0]
        assert len(m.looped_blocks) == 2

    def test_custom_params(self):
        """CompositionModel accepts custom config params."""
        c = _cfg(n_layers=6)
        m = CompositionModel(c, n_rounds=5, n_experts=4, re_inject=False)
        assert m.n_rounds == 5
        assert m.n_experts == 4
        assert m.re_inject is False
        assert m.n_blocks == 6
        assert len(m.looped_blocks) == 5

    def test_n_layers_constraint(self):
        """n_layers >= 3 assertion fires on violation."""
        c = _cfg(n_layers=2)
        try:
            CompositionModel(c)
            assert False, "Should have raised AssertionError"
        except AssertionError:
            pass

    def test_n_experts_le_n_rounds(self):
        """n_experts <= n_rounds assertion fires on violation."""
        c = _cfg()
        try:
            CompositionModel(c, n_rounds=3, n_experts=4)
            assert False, "Should have raised AssertionError"
        except AssertionError:
            pass


class TestCompositionForward:
    def test_body_shape(self):
        """CompositionModel.body returns [B, T, d_model]."""
        c = _cfg()
        m = CompositionModel(c, n_rounds=3, n_experts=3)
        x = torch.randint(0, c.vocab_size, (2, 8))
        y = m.body(x, None)
        assert y.shape == (2, 8, c.d_model)

    def test_body_finite(self):
        """CompositionModel.body output contains no NaN or Inf."""
        c = _cfg()
        m = CompositionModel(c, n_rounds=3, n_experts=3)
        x = torch.randint(0, c.vocab_size, (2, 8))
        y = m.body(x, None)
        assert torch.isfinite(y).all()

    def test_loss_shape(self):
        """CompositionModel.full_loss returns a scalar tensor."""
        c = _cfg()
        m = CompositionModel(c, n_rounds=3, n_experts=3)
        x = torch.randint(0, c.vocab_size, (2, 8))
        tgt = torch.randint(0, c.vocab_size, (2, 8))
        loss = m.full_loss(x, tgt, None)
        assert loss.shape == torch.Size([])
        assert torch.isfinite(loss)

    def test_gradient_flow(self):
        """CompositionModel.loss.backward() succeeds."""
        c = _cfg()
        m = CompositionModel(c, n_rounds=3, n_experts=3)
        x = torch.randint(0, c.vocab_size, (2, 8))
        tgt = torch.randint(0, c.vocab_size, (2, 8))
        loss = m.full_loss(x, tgt, None)
        loss.backward()
        # Verify gradients exist on key parameters
        assert m.emb.grad is not None
        assert m.blocks[0].mixer.wq.weight.grad is not None


class TestCompositionRouter:
    def test_router_routing_valid(self):
        """MoRRouter produces valid expert selections (in DEPTHS range)."""
        c = _cfg()
        m = CompositionModel(c, n_rounds=3, n_experts=3)
        x = torch.randint(0, c.vocab_size, (2, 8))
        h = m._emb[x]  # hidden states
        expert_depths = m.router.assign(h)  # [B, T] depth values from DEPTHS
        assert expert_depths.shape == (2, 8)
        valid_depths = set(m.router.DEPTHS[: m.n_experts])
        assert set(expert_depths.flatten().unique().tolist()).issubset(valid_depths)

    def test_scale_expert_output(self):
        """Scale expert outputs float in [0.0, 1.0]."""
        c = _cfg()
        m = CompositionModel(c, n_rounds=3, n_experts=3)
        x = torch.randint(0, c.vocab_size, (2, 8))
        h = m._emb[x]
        scale = m.router.get_scale(h)
        assert scale.shape == (2, 8)
        assert scale.min() >= 0.0
        assert scale.max() <= 1.0


class TestCompositionDeepLoop:
    def test_alpha_computed_correctly(self):
        """DeepLoop alpha = sqrt(2N) where N = n_looped * n_rounds."""
        c = _cfg(n_layers=3)
        m = CompositionModel(c, n_rounds=3)
        N = m.n_looped * m.n_rounds  # 2 * 3 = 6
        expected = math.sqrt(2 * N)  # sqrt(12) ≈ 3.46
        assert abs(m.alpha - expected) < 1e-6

    def test_beta_computed_correctly(self):
        """DeepLoop beta = 1/sqrt(8N)."""
        c = _cfg(n_layers=3)
        m = CompositionModel(c, n_rounds=3)
        N = m.n_looped * m.n_rounds
        expected = 1.0 / math.sqrt(8 * N)
        assert abs(m.beta - expected) < 1e-6

    def test_alpha_amplifies_skip(self):
        """Alpha > 1 for any reasonable config."""
        c = _cfg(n_layers=3)
        m = CompositionModel(c, n_rounds=1, n_experts=1)
        # N = 2 * 1 = 2, alpha = sqrt(4) = 2.0
        assert m.alpha > 1.0

    def test_beta_is_small(self):
        """Beta < 0.5 for all configs (gentle tether)."""
        c = _cfg(n_layers=3)
        m = CompositionModel(c, n_rounds=1, n_experts=1)
        assert m.beta < 0.5


class TestCompositionInterface:
    def test_interface_compatibility(self):
        """CompositionModel has all required CoconutModel interface methods."""
        c = _cfg()
        m = CompositionModel(c)
        x = torch.randint(0, c.vocab_size, (2, 8))
        mask = None

        # body
        y = m.body(x, mask)
        assert isinstance(y, torch.Tensor)
        assert y.shape == (2, 8, c.d_model)

        # full_loss
        tgt = torch.randint(0, c.vocab_size, (2, 8))
        loss = m.full_loss(x, tgt, mask)
        assert loss.shape == torch.Size([])

        # tied_logits
        logits = m.tied_logits(y[:, -1, :])  # last token hidden
        assert logits.shape == (2, c.vocab_size)

        # stored_params
        params = m.stored_params()
        assert isinstance(params, int)

        # emb property
        assert isinstance(m.emb, nn.Parameter)
        assert m.emb.shape == (c.vocab_size, c.d_model)

    def test_stored_params_positive(self):
        """stored_params() returns a positive integer."""
        c = _cfg()
        m = CompositionModel(c)
        params = m.stored_params()
        assert params > 0

        # Verify it matches actual registered parameters
        actual = sum(p.numel() for p in m.parameters())
        assert params == actual, f"stored_params={params} != actual params={actual}"


class TestCompositionMorGating:
    """Tests for MoRRouter gating — tokens freeze when depth <= round_i."""

    def test_mor_gating_changes_output(self):
        """Different n_rounds should produce different outputs."""
        c = _cfg()
        torch.manual_seed(42)
        x = torch.randint(0, c.vocab_size, (1, 8))

        m1 = CompositionModel(c, n_rounds=1, n_experts=1)
        m2 = CompositionModel(c, n_rounds=3, n_experts=3)

        with torch.no_grad():
            y1 = m1.body(x, None)
            y2 = m2.body(x, None)

        diff = (y1 - y2).abs().mean().item()
        assert diff > 0.001, f"n_rounds=1 and n_rounds=3 should differ, diff={diff}"

    def test_mor_depth_freezes_correctly(self):
        """Tokens with low depth should produce smaller changes."""
        c = _cfg()
        torch.manual_seed(123)
        x = torch.randint(0, c.vocab_size, (1, 8))

        m1 = CompositionModel(c, n_rounds=1, n_experts=1)
        m2 = CompositionModel(c, n_rounds=2, n_experts=2)

        with torch.no_grad():
            h0 = m1._emb[x]
            y1 = m1.body(x, None)
            y2 = m2.body(x, None)

        diff1 = (y1 - h0).abs().mean().item()
        diff2 = (y2 - h0).abs().mean().item()
        assert diff2 >= diff1, "More rounds should produce more total transformation"

    def test_router_assign_valid_depths(self):
        """MoRRouter assigns depths from valid DEPTHS set."""
        c = _cfg()
        m = CompositionModel(c, n_rounds=3, n_experts=3)
        x = torch.randint(0, c.vocab_size, (1, 8))
        h = m._emb[x]

        depths = m.router.assign(h)
        valid = set(m.router.DEPTHS[: m.n_experts])
        assigned = set(depths.flatten().unique().tolist())

        assert assigned.issubset(valid), f"Invalid depths assigned: {assigned - valid}"
        assert depths.shape == (1, 8)

    def test_mor_gating_with_checkpointing(self):
        """MoR gating works with gradient checkpointing enabled."""
        c = _cfg()
        m = CompositionModel(c, n_rounds=2, n_experts=2)
        x = torch.randint(0, c.vocab_size, (1, 8))
        tgt = torch.randint(0, c.vocab_size, (1, 8))

        loss = m.full_loss(x, tgt, None, use_checkpointing=True)
        assert torch.isfinite(loss)
        loss.backward()
        assert m.emb.grad is not None

    def test_mor_gating_affects_gradient(self):
        """MoR gating changes the gradient signal."""
        c = _cfg()
        torch.manual_seed(99)
        x = torch.randint(0, c.vocab_size, (1, 8))

        m1 = CompositionModel(c, n_rounds=1, n_experts=1)
        m2 = CompositionModel(c, n_rounds=3, n_experts=3)

        tgt = torch.randint(0, c.vocab_size, (1, 8))

        loss1 = m1.full_loss(x, tgt, None)
        loss2 = m2.full_loss(x, tgt, None)

        loss1.backward()
        loss2.backward()

        grad_diff = (m1.emb.grad - m2.emb.grad).abs().sum().item()
        assert grad_diff > 0, f"Gradients should differ for different n_rounds, diff={grad_diff}"


class TestCompositionReinjection:
    """Tests for re-injection behavior."""

    def test_re_inject_default_true(self):
        """Re-injection is enabled by default."""
        c = _cfg()
        m = CompositionModel(c)
        assert m.re_inject is True

    def test_re_inject_false_works(self):
        """Model builds and runs without re-injection."""
        c = _cfg()
        m = CompositionModel(c, re_inject=False)
        x = torch.randint(0, c.vocab_size, (1, 8))
        y = m.body(x, None)
        assert y.shape == (1, 8, c.d_model)
        assert torch.isfinite(y).all()

    def test_re_inject_affects_output(self):
        """Re-injection produces different output than without it."""
        c = _cfg()
        torch.manual_seed(42)
        x = torch.randint(0, c.vocab_size, (1, 8))

        m_on = CompositionModel(c, n_rounds=3, n_experts=3, re_inject=True)
        m_off = CompositionModel(c, n_rounds=3, n_experts=3, re_inject=False)

        # Same weights
        m_off.load_state_dict(m_on.state_dict())

        with torch.no_grad():
            y_on = m_on.body(x, None)
            y_off = m_off.body(x, None)

        diff = (y_on - y_off).abs().mean().item()
        assert diff > 0.001, f"Re-injection should affect output, diff={diff}"
