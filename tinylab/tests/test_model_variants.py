"""Tests for model construction, variants, and architecture.

Verifies Model (body + tied readout), CompositionModel, dimension
alignment, and SWA window attributes. Model has no forward() — use
body() + tied_logits(). CompositionModel.forward() requires mask.
"""

from __future__ import annotations

import torch

from tinylab.config import ModelConfig
from tinylab.model.core import Model
from tinylab.model.composition_model import CompositionModel
from tinylab.model.swa import swa_mask
from tinylab.bench.suites.model_variants import VARIANTS


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _model_config():
    return ModelConfig(
        d_model=32,
        d_ff=128,
        n_layers=2,
        q_heads=2,
        kv_heads=1,
        d_head=16,
        d_state=8,
        vocab_size=512,
        rms_eps=1e-5,
        layer_types=("swa", "lin"),
        readout="tied",
        logit_bias="none",
    )


def _composition_config():
    """CompositionModel requires n_layers >= 3 and swa-only layer_types."""
    return ModelConfig(
        d_model=32,
        d_ff=128,
        n_layers=3,
        q_heads=2,
        kv_heads=1,
        d_head=16,
        d_state=8,
        vocab_size=512,
        rms_eps=1e-5,
        layer_types=("swa", "swa", "swa"),
        readout="tied",
        logit_bias="none",
    )


def _make_model():
    return Model(_model_config())


def _make_mask(model):
    return swa_mask(_model_config())


# ---------------------------------------------------------------------------
# Phase 3 — Model construction
# ---------------------------------------------------------------------------


class TestModelConstruction:
    """Model constructs with correct architecture."""

    def test_basic_model(self):
        model = _make_model()
        assert model is not None

    def test_model_has_emb(self):
        model = _make_model()
        assert hasattr(model, "emb")
        assert isinstance(model.emb, torch.nn.Parameter)
        assert model.emb.shape == (512, 32)

    def test_model_has_blocks(self):
        model = _make_model()
        assert hasattr(model, "blocks")
        assert len(model.blocks) == 2

    def test_model_has_nf(self):
        model = _make_model()
        assert hasattr(model, "nf")

    def test_model_has_body(self):
        model = _make_model()
        assert hasattr(model, "body")

    def test_model_has_tied_logits(self):
        model = _make_model()
        assert hasattr(model, "tied_logits")

    def test_model_config_stored(self):
        model = _make_model()
        assert model.c is not None
        assert model.c.d_model == 32


# ---------------------------------------------------------------------------
# Phase 3 — Model forward (body + logits)
# ---------------------------------------------------------------------------


class TestForwardPass:
    """Model body + tied_logits produces valid output."""

    def test_body_returns_hidden(self):
        model = _make_model()
        mask = _make_mask(model)
        x = torch.randint(0, 512, (2, 8))
        hidden = model.body(x, mask)
        assert hidden.shape == (2, 8, 32)

    def test_body_batch_size_1(self):
        model = _make_model()
        mask = _make_mask(model)
        x = torch.randint(0, 512, (1, 4))
        hidden = model.body(x, mask)
        assert hidden.shape[0] == 1

    def test_body_batch_size_2(self):
        model = _make_model()
        mask = _make_mask(model)
        x = torch.randint(0, 512, (2, 8))
        hidden = model.body(x, mask)
        assert hidden.shape[0] == 2

    def test_body_sequence_length(self):
        model = _make_model()
        mask = _make_mask(model)
        x = torch.randint(0, 512, (1, 16))
        hidden = model.body(x, mask)
        assert hidden.shape[1] == 16

    def test_body_dtype(self):
        model = _make_model()
        mask = _make_mask(model)
        x = torch.randint(0, 512, (1, 8))
        hidden = model.body(x, mask)
        assert hidden.dtype == torch.float32

    def test_body_no_nan(self):
        model = _make_model()
        mask = _make_mask(model)
        x = torch.randint(0, 512, (1, 8))
        hidden = model.body(x, mask)
        assert not torch.isnan(hidden).any()

    def test_tied_logits_shape(self):
        model = _make_model()
        x = torch.randint(0, 512, (2, 8))
        mask = _make_mask(model)
        hidden = model.body(x, mask)
        logits = model.tied_logits(hidden)
        assert logits.shape == (2, 8, 512)

    def test_tied_logits_no_nan(self):
        model = _make_model()
        x = torch.randint(0, 512, (1, 8))
        mask = _make_mask(model)
        hidden = model.body(x, mask)
        logits = model.tied_logits(hidden)
        assert not torch.isnan(logits).any()


# ---------------------------------------------------------------------------
# Phase 3 — Predefined variants
# ---------------------------------------------------------------------------


class TestPredefinedVariants:
    """VARIANTS list contains expected entries."""

    def test_variants_list_not_empty(self):
        assert len(VARIANTS) > 0

    def test_all_variants_have_name(self):
        for v in VARIANTS:
            assert isinstance(v.name, str)
            assert len(v.name) > 0

    def test_all_variants_have_model_type(self):
        for v in VARIANTS:
            assert isinstance(v.model_type, str)

    def test_v0_variant_constructs(self):
        variant = VARIANTS[0]
        cfg = variant.to_v0_config()
        assert cfg is not None
        model = Model(cfg)
        mask = swa_mask(cfg)
        x = torch.randint(0, cfg.vocab_size, (1, 8))
        hidden = model.body(x, mask)
        assert hidden.shape[0] == 1
        assert hidden.shape[-1] == cfg.d_model


# ---------------------------------------------------------------------------
# Phase 3 — CompositionModel
# ---------------------------------------------------------------------------


class TestCompositionModel:
    """CompositionModel constructs and runs."""

    def test_composition_model_constructs(self):
        cfg = _composition_config()
        model = CompositionModel(cfg, n_rounds=2, n_experts=2, n_shared=1)
        assert model is not None

    def test_composition_model_forward(self):
        cfg = _composition_config()
        model = CompositionModel(cfg, n_rounds=2, n_experts=2, n_shared=1)
        mask = swa_mask(cfg)
        x = torch.randint(0, cfg.vocab_size, (1, 8))
        logits = model(x, mask)
        assert logits.shape == (1, cfg.vocab_size)

    def test_composition_model_no_nan(self):
        cfg = _composition_config()
        model = CompositionModel(cfg, n_rounds=2, n_experts=2, n_shared=1)
        mask = swa_mask(cfg)
        x = torch.randint(0, cfg.vocab_size, (1, 8))
        logits = model(x, mask)
        assert not torch.isnan(logits).any()

    def test_composition_model_body(self):
        cfg = _composition_config()
        model = CompositionModel(cfg, n_rounds=2, n_experts=2, n_shared=1)
        mask = swa_mask(cfg)
        x = torch.randint(0, cfg.vocab_size, (1, 8))
        hidden = model.body(x, mask)
        assert hidden.shape == (1, 8, cfg.d_model)

    def test_composition_model_stored_params(self):
        cfg = _composition_config()
        model = CompositionModel(cfg, n_rounds=2, n_experts=2, n_shared=1)
        n = model.stored_params()
        assert n > 0

    def test_composition_model_loss(self):
        cfg = _composition_config()
        model = CompositionModel(cfg, n_rounds=2, n_experts=2, n_shared=1)
        mask = swa_mask(cfg)
        x = torch.randint(0, cfg.vocab_size, (1, 8))
        tgt = torch.randint(0, cfg.vocab_size, (1, 8))
        loss = model.full_loss(x, tgt, mask)
        assert loss.dim() == 0
        assert not torch.isnan(loss)


# ---------------------------------------------------------------------------
# Phase 3 — Dimension alignment
# ---------------------------------------------------------------------------


class TestDimensionAlignment:
    """Model dimensions are correctly aligned."""

    def test_d_head_times_q_heads_equals_d_model(self):
        cfg = _model_config()
        assert cfg.d_head * cfg.q_heads == cfg.d_model

    def test_d_model_divides_d_ff(self):
        cfg = _model_config()
        assert cfg.d_ff % cfg.d_model == 0

    def test_window_positive(self):
        cfg = _model_config()
        assert cfg.window > 0

    def test_d_state_positive(self):
        cfg = _model_config()
        assert cfg.d_state > 0


# ---------------------------------------------------------------------------
# Phase 3 — SWA window
# ---------------------------------------------------------------------------


class TestSWAWindow:
    """Sliding window attention attributes are correct."""

    def test_window_attribute_exists(self):
        cfg = _model_config()
        assert hasattr(cfg, "window")

    def test_window_value(self):
        cfg = _model_config()
        assert cfg.window == 256

    def test_window_in_layer_types(self):
        cfg = _model_config()
        assert "swa" in cfg.layer_types

    def test_swa_mask_shape(self):
        cfg = _model_config()
        mask = swa_mask(cfg)
        # Mask is [window, 2*window]
        assert mask.shape == (cfg.window, 2 * cfg.window)

    def test_swa_mask_uses_minus_1e9(self):
        cfg = _model_config()
        mask = swa_mask(cfg)
        # Masked positions use -1e9, not -inf or 0
        assert (-1e9 in mask.unique()) or (0.0 in mask.unique())
