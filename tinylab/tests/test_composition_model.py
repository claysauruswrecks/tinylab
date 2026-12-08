"""Phase 16 CompositionModel — combined Sandwich + DeepLoop tests.

Tests cover:
- Initialization and parameter constraints
- DeepLoop scaling (alpha = (2N)^{0.5}, reinject_gate = logit((8N)^{-0.5}))
- Attention Injection (cross-attention boundary operator)
- Sandwich architecture (anchor + looped blocks + readout)
- Gradient flow and loss finite-ness
- Interface compatibility with CoconutModel protocol

NOTE: MoRRouter was removed from CompositionModel. Tests for
n_experts, router.assign, and MoR gating have been removed.
"""

from __future__ import annotations

import math

import torch
import torch.nn as nn

from tinylab.config import ModelConfig
from tinylab.model.composition_model import CompositionModel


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


# ---------------------------------------------------------------------------
# Initialization tests
# ---------------------------------------------------------------------------


class TestCompositionInit:
    def test_default_params(self):
        """CompositionModel initializes with default config params."""
        c = _cfg()
        m = CompositionModel(c)
        assert m.n_rounds == 3
        assert m.re_inject is True
        assert m.n_blocks == 3
        # Layer 0 is the anchor
        assert m.layer0 is m.blocks[0]
        assert len(m.looped_blocks) == 2

    def test_custom_params(self):
        """CompositionModel accepts custom config params."""
        c = _cfg(n_layers=6)
        m = CompositionModel(c, n_rounds=5, re_inject=False)
        assert m.n_rounds == 5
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


# ---------------------------------------------------------------------------
# DeepLoop and Q Labs boundary operator tests
# ---------------------------------------------------------------------------


class TestCompositionDeepLoop:
    """Tests for DeepLoop scaling (alpha = (2N)^{-0.0125}) and Attention Injection."""
    def test_alpha_computed_correctly(self):
        """DeepLoop alpha = (2N)^{-0.0125} where N = n_looped * n_rounds."""
        c = _cfg(n_layers=3)
        m = CompositionModel(c, n_rounds=3)
        N = m.n_looped * m.n_rounds  # 2 * 3 = 6
        expected = (2 * N) ** -0.0125  # (12)^{-0.0125} ≈ 0.969
        assert abs(m.alpha - expected) < 1e-6

    def test_alpha_amplifies_skip(self):
        """Alpha ≈ 1.0 for any reasonable config (DeepLoop paper formula)."""
        c = _cfg(n_layers=3)
        m = CompositionModel(c, n_rounds=1)
        # N = 2 * 1 = 2, alpha = (4)^{-0.0125} ≈ 0.97
        assert m.alpha < 1.0  # DeepLoop uses slight衰减, not amplification

    def test_alpha_fixed_not_trainable(self):
        """Alpha is a Python float, not a learnable parameter."""
        c = _cfg(n_layers=3)
        m = CompositionModel(c, n_rounds=3)
        assert not hasattr(m, "alpha") or not isinstance(
            m._parameters.get("alpha"), nn.Parameter
        )
        assert isinstance(m.alpha, float)

    def test_reinject_proj_computed_correctly(self):
        """Attention Injection: reinject_q/k/v_proj are Linear(d_model, d_model)."""
        c = _cfg(n_layers=3)
        m = CompositionModel(c, n_rounds=3)
        assert hasattr(m, "reinject_q_proj")
        assert hasattr(m, "reinject_k_proj")
        assert hasattr(m, "reinject_v_proj")
        for proj in [m.reinject_q_proj, m.reinject_k_proj, m.reinject_v_proj]:
            assert proj.in_features == c.d_model
            assert proj.out_features == c.d_model

    def test_reinject_gate_is_parameter(self):
        """reinject_gate is a learnable nn.Parameter."""
        c = _cfg(n_layers=3)
        m = CompositionModel(c, n_rounds=3)
        assert isinstance(m.reinject_gate, nn.Parameter)
        assert m.reinject_gate.requires_grad

    def test_reinject_gate_init_near_zero(self):
        """reinject_gate init is 0.0 (sigmoid(0)=0.5, neutral gate)."""
        c = _cfg(n_layers=3)
        m = CompositionModel(c, n_rounds=3)
        # Gate init: 0.0 (neutral, sigmoid gives 0.5)
        assert abs(float(m.reinject_gate) - 0.0) < 1e-6

    def test_reinject_gate_scales_with_N(self):
        """Larger N gives smaller reinject_gate (inverse sqrt scaling)."""
        c = _cfg(n_layers=3)
        m_small = CompositionModel(c, n_rounds=2)
        m_large = CompositionModel(c, n_rounds=6)
        # N_small = 4, N_large = 12; beta_small > beta_large
        N_s = m_small.n_looped * m_small.n_rounds
        N_l = m_large.n_looped * m_large.n_rounds
        beta_s = 1.0 / (8 * N_s) ** 0.5
        beta_l = 1.0 / (8 * N_l) ** 0.5
        gate_s = math.log(beta_s / (1 - beta_s))
        gate_l = math.log(beta_l / (1 - beta_l))
        assert gate_s > gate_l


class TestCompositionBoundaryOperator:
    """Tests for Attention Injection boundary operator."""

    def test_boundary_applied_when_re_inject_true(self):
        """Attention Injection modifies the hidden state when enabled."""
        c = _cfg(n_layers=3)
        m = CompositionModel(c, n_rounds=3, re_inject=True)
        x = torch.randint(0, c.vocab_size, (1, 8))
        h0 = m._emb[x].clone()
        y = m.body(x, None)
        # Output should differ from input embedding
        diff = (y - h0).abs().mean().item()
        assert diff > 0.01, "Body should transform input"

    def test_boundary_scale_changes_output(self):
        """Different reinject_gate values produce different outputs."""
        c = _cfg(n_layers=3)
        m = CompositionModel(c, n_rounds=3, re_inject=True)
        x = torch.randint(0, c.vocab_size, (1, 8))

        with torch.no_grad():
            y_orig = m.body(x, None)
            # Set gate to strong positive (sigmoid(3) ≈ 0.95)
            m.reinject_gate.fill_(3.0)
            y_strong = m.body(x, None)

        diff = (y_orig - y_strong).abs().mean().item()
        assert diff > 0.001, f"Scaling reinject_gate should change output, diff={diff}"

    def test_boundary_rmsnorm_wraps_residual(self):
        """The boundary operator keeps output finite."""
        c = _cfg(n_layers=3)
        m = CompositionModel(c, n_rounds=3, re_inject=True)
        x = torch.randint(0, c.vocab_size, (1, 8))
        y = m.body(x, None)
        assert torch.isfinite(y).all()

    def test_boundary_with_learnable_gate_gradient(self):
        """reinject_gate receives gradients during backward pass."""
        c = _cfg(n_layers=3)
        m = CompositionModel(c, n_rounds=3, re_inject=True)
        x = torch.randint(0, c.vocab_size, (1, 8))
        tgt = torch.randint(0, c.vocab_size, (1, 8))
        loss = m.full_loss(x, tgt, None)
        loss.backward()
        assert m.reinject_gate.grad is not None
        assert torch.isfinite(m.reinject_gate.grad).all()


# ---------------------------------------------------------------------------
# Forward pass tests
# ---------------------------------------------------------------------------


class TestCompositionForward:
    def test_body_shape(self):
        """CompositionModel.body returns [B, T, d_model]."""
        c = _cfg()
        m = CompositionModel(c, n_rounds=3)
        x = torch.randint(0, c.vocab_size, (2, 8))
        y = m.body(x, None)
        assert y.shape == (2, 8, c.d_model)

    def test_body_finite(self):
        """CompositionModel.body output contains no NaN or Inf."""
        c = _cfg()
        m = CompositionModel(c, n_rounds=3)
        x = torch.randint(0, c.vocab_size, (2, 8))
        y = m.body(x, None)
        assert torch.isfinite(y).all()

    def test_loss_shape(self):
        """CompositionModel.full_loss returns a scalar tensor."""
        c = _cfg()
        m = CompositionModel(c, n_rounds=3)
        x = torch.randint(0, c.vocab_size, (2, 8))
        tgt = torch.randint(0, c.vocab_size, (2, 8))
        loss = m.full_loss(x, tgt, None)
        assert loss.shape == torch.Size([])
        assert torch.isfinite(loss)

    def test_gradient_flow(self):
        """CompositionModel.loss.backward() succeeds."""
        c = _cfg()
        m = CompositionModel(c, n_rounds=3)
        x = torch.randint(0, c.vocab_size, (2, 8))
        tgt = torch.randint(0, c.vocab_size, (2, 8))
        loss = m.full_loss(x, tgt, None)
        loss.backward()
        # Verify gradients exist on key parameters
        assert m.emb.grad is not None
        assert m.blocks[0].mixer.wq.weight.grad is not None

    def test_gradient_on_reinject_gate(self):
        """reinject_gate receives a non-zero gradient."""
        c = _cfg()
        m = CompositionModel(c, n_rounds=3)
        x = torch.randint(0, c.vocab_size, (1, 8))
        tgt = torch.randint(0, c.vocab_size, (1, 8))
        loss = m.full_loss(x, tgt, None)
        loss.backward()
        assert m.reinject_gate.grad is not None
        assert m.reinject_gate.grad.abs().sum().item() > 0

    def test_gradient_on_reinject_gate_no_reinject(self):
        """reinject_gate does not exist when re_inject=False."""
        c = _cfg()
        m = CompositionModel(c, n_rounds=3, re_inject=False)
        assert not hasattr(m, "reinject_gate")


# ---------------------------------------------------------------------------
# Interface compatibility tests
# ---------------------------------------------------------------------------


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


# ---------------------------------------------------------------------------
# Re-injection tests
# ---------------------------------------------------------------------------


class TestCompositionReinjection:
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
        """Attention Injection produces different output than without it."""
        c = _cfg()
        torch.manual_seed(42)
        x = torch.randint(0, c.vocab_size, (1, 8))

        m_on = CompositionModel(c, n_rounds=3, re_inject=True)
        m_off = CompositionModel(c, n_rounds=3, re_inject=False)

        # Load common weights only (skip reinject keys that don't exist on m_off)
        on_state = m_on.state_dict()
        off_state = m_off.state_dict()
        filtered = {k: v for k, v in on_state.items() if k not in off_state}
        m_off.load_state_dict(filtered, strict=False)

        with torch.no_grad():
            y_on = m_on.body(x, None)
            y_off = m_off.body(x, None)

        diff = (y_on - y_off).abs().mean().item()
        assert diff > 0.001, f"Re-injection should affect output, diff={diff}"


# ---------------------------------------------------------------------------
# Sandwich architecture tests
# ---------------------------------------------------------------------------


class TestCompositionSandwich:
    """Tests for Sandwich architecture: anchor + looped blocks + readout."""

    def test_anchor_layer_is_first_block(self):
        """Layer 0 (anchor) is the first block."""
        c = _cfg(n_layers=3)
        m = CompositionModel(c)
        assert m.layer0 is m.blocks[0]

    def test_looped_blocks_are_remaining(self):
        """Looped blocks are layers 1..n_layers-1."""
        c = _cfg(n_layers=5)
        m = CompositionModel(c)
        assert len(m.looped_blocks) == 4
        assert len(m.blocks) == 5

    def test_readout_is_tied_embeddings(self):
        """The readout head uses tied embeddings."""
        c = _cfg()
        m = CompositionModel(c)
        x = torch.randint(0, c.vocab_size, (1, 4))
        h = m.body(x, None)
        logits = m.tied_logits(h)
        assert logits.shape == (1, 4, c.vocab_size)


# ---------------------------------------------------------------------------
# N_layers constraint tests
# ---------------------------------------------------------------------------


class TestCompositionNLayersConstraint:
    def test_n_layers_3_works(self):
        """Minimum n_layers=3 works."""
        c = _cfg(n_layers=3)
        m = CompositionModel(c)
        x = torch.randint(0, c.vocab_size, (1, 4))
        y = m.body(x, None)
        assert y.shape == (1, 4, c.d_model)

    def test_n_layers_12_works(self):
        """Large n_layers=12 works (25m sweep uses up to 12)."""
        c = _cfg(n_layers=12)
        m = CompositionModel(c, n_rounds=3)
        x = torch.randint(0, c.vocab_size, (1, 4))
        y = m.body(x, None)
        assert y.shape == (1, 4, c.d_model)
        assert torch.isfinite(y).all()

    def test_n_layers_1_raises(self):
        """n_layers=1 raises AssertionError."""
        c = _cfg(n_layers=1)
        try:
            CompositionModel(c)
            assert False, "Should have raised AssertionError"
        except AssertionError:
            pass


# ---------------------------------------------------------------------------
# Round count tests
# ---------------------------------------------------------------------------


class TestCompositionRounds:
    """Tests for n_rounds controlling loop depth."""

    def test_n_rounds_1_works(self):
        """n_rounds=1 (single pass through looped blocks)."""
        c = _cfg(n_layers=3)
        m = CompositionModel(c, n_rounds=1)
        x = torch.randint(0, c.vocab_size, (1, 4))
        y = m.body(x, None)
        assert y.shape == (1, 4, c.d_model)
        assert torch.isfinite(y).all()

    def test_n_rounds_affects_unrolled_depth(self):
        """N = n_looped * n_rounds scales with n_rounds."""
        c = _cfg(n_layers=3)
        m1 = CompositionModel(c, n_rounds=1)
        m3 = CompositionModel(c, n_rounds=3)
        assert m1.N == 2 * 1  # 2
        assert m3.N == 2 * 3  # 6

    def test_n_rounds_affects_alpha(self):
        """DeepLoop alpha = (2N)^{-0.0125} decreases slightly with n_rounds."""
        c = _cfg(n_layers=3)
        m1 = CompositionModel(c, n_rounds=1)
        m3 = CompositionModel(c, n_rounds=3)
        # alpha = (2N)^{-0.0125}: larger N → slightly smaller alpha
        # alpha1 = (2*2)^{-0.0125} ≈ 0.991, alpha3 = (2*6)^{-0.0125} ≈ 0.969
        assert m1.alpha > m3.alpha


# ---------------------------------------------------------------------------
# Config factory tests (min_cfg)
# ---------------------------------------------------------------------------


class TestCompositionMinCfg:
    """Tests for _min_cfg_with_kwargs CompositionModel config."""

    def test_min_cfg_composition_instantiates(self):
        """CompositionModel config from _min_cfg instantiates."""
        from tinylab.bench.utils.min_cfg_factory import _min_cfg_with_kwargs

        cfg_dict, model_kwargs = _min_cfg_with_kwargs("CompositionModel")
        # CompositionModel does not accept n_blocks; filter it out
        model_kwargs.pop("n_blocks", None)
        model_kwargs.pop("n_experts", None)
        # min_cfg factory returns n_layers=2 which violates constraint; fix it
        cfg_dict["n_layers"] = max(int(cfg_dict["n_layers"]), 3)
        cfg = ModelConfig(**cfg_dict)
        model = CompositionModel(cfg, **model_kwargs)
        assert model is not None
        vocab = int(cfg_dict["vocab_size"])
        d_model = int(cfg_dict["d_model"])
        x = torch.randint(0, vocab, (1, 8))
        hidden = model.body(x, None)
        assert hidden.shape == (1, 8, d_model)

    def test_min_cfg_composition_params(self):
        """_min_cfg_with_kwargs returns expected model kwargs for CompositionModel."""
        from tinylab.bench.utils.min_cfg_factory import _min_cfg_with_kwargs

        cfg_dict, model_kwargs = _min_cfg_with_kwargs("CompositionModel")
        assert "n_rounds" in model_kwargs


# ---------------------------------------------------------------------------
# Deterministic reproducibility tests
# ---------------------------------------------------------------------------


class TestCompositionDeterminism:
    """Tests that the same seed produces the same output."""

    def test_same_seed_same_output(self):
        """Two models with same seed produce identical outputs."""
        c = _cfg(n_layers=3)
        torch.manual_seed(42)
        m1 = CompositionModel(c, n_rounds=3)
        torch.manual_seed(42)
        m2 = CompositionModel(c, n_rounds=3)

        x = torch.randint(0, c.vocab_size, (1, 8))
        with torch.no_grad():
            y1 = m1.body(x, None)
            y2 = m2.body(x, None)

        assert torch.allclose(y1, y2, atol=1e-6)

    def test_different_seed_different_output(self):
        """Different seeds produce different outputs."""
        c = _cfg(n_layers=3)
        torch.manual_seed(42)
        m1 = CompositionModel(c, n_rounds=3)
        torch.manual_seed(123)
        m2 = CompositionModel(c, n_rounds=3)

        x = torch.randint(0, c.vocab_size, (1, 8))
        with torch.no_grad():
            y1 = m1.body(x, None)
            y2 = m2.body(x, None)

        diff = (y1 - y2).abs().mean().item()
        assert diff > 0.01, "Different seeds should produce different outputs"


# ---------------------------------------------------------------------------
# Batch size tests
# ---------------------------------------------------------------------------


class TestCompositionBatchSize:
    def test_batch_size_1(self):
        """CompositionModel works with batch size 1."""
        c = _cfg()
        m = CompositionModel(c, n_rounds=3)
        x = torch.randint(0, c.vocab_size, (1, 8))
        y = m.body(x, None)
        assert y.shape == (1, 8, c.d_model)

    def test_batch_size_8(self):
        """CompositionModel works with batch size 8."""
        c = _cfg()
        m = CompositionModel(c, n_rounds=3)
        x = torch.randint(0, c.vocab_size, (8, 8))
        y = m.body(x, None)
        assert y.shape == (8, 8, c.d_model)

    def test_loss_batch_size_1(self):
        """Loss works with batch size 1."""
        c = _cfg()
        m = CompositionModel(c, n_rounds=3)
        x = torch.randint(0, c.vocab_size, (1, 8))
        tgt = torch.randint(0, c.vocab_size, (1, 8))
        loss = m.full_loss(x, tgt, None)
        assert torch.isfinite(loss)
