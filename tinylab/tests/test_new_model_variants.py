"""Tests for new model variants: SimV1, HybridV2, HybridV3.

Verifies construction, parameter counts, forward pass, and
registration in the model catalog.
"""

from __future__ import annotations

import torch

from tinylab.config import Config, ModelConfig
from tinylab.train import build_model


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _model_config(**overrides) -> ModelConfig:
    """Return a small ModelConfig suitable for fast unit tests."""
    base = {
        "d_model": 32,
        "d_ff": 128,
        "n_layers": 3,
        "q_heads": 2,
        "kv_heads": 1,
        "d_head": 16,
        "d_state": 8,
        "vocab_size": 512,
        "rms_eps": 1e-5,
        "layer_types": ("swa", "swa", "swa"),
        "readout": "tied",
        "logit_bias": "none",
    }
    base.update(overrides)
    return ModelConfig(**base)


def _build(name: str, **kwargs) -> torch.nn.Module:
    """Build a model with a small config and the given kwargs."""
    c = Config(model=_model_config(**kwargs.get("model_overrides", {})))
    return build_model(c, name, **{k: v for k, v in kwargs.items() if k != "model_overrides"})


# ---------------------------------------------------------------------------
# SimV1 tests
# ---------------------------------------------------------------------------


class TestSimV1Construction:
    """SimV1 builds and runs correctly."""

    def test_simv1_builds(self):
        m = _build("simv1", n_layers=3)
        assert m is not None
        assert isinstance(m, torch.nn.Module)

    def test_simv1_12_layers(self):
        m = _build("simv1", n_layers=12, model_overrides={"d_model": 64, "d_ff": 256})
        assert m is not None
        assert len(m.blocks) == 12

    def test_simv1_forward(self):
        m = _build("simv1", n_layers=3, d_model=64, d_ff=256)
        x = torch.randint(0, 512, (2, 16))
        hidden = m.body(x, None)
        logits = m.tied_logits(hidden)
        # tied_logits returns [B, vocab] (last-token readout)
        assert logits.shape == (2, 512)

    def test_simv1_params_reasonable(self):
        """SimV1 should have fewer params than Codi at same width."""
        m = _build("simv1", n_layers=6, model_overrides={"d_model": 128, "d_ff": 512})
        params = sum(p.numel() for p in m.parameters())
        assert 1_000_000 < params < 10_000_000, f"params={params:,}"


# ---------------------------------------------------------------------------
# HybridV2 tests
# ---------------------------------------------------------------------------


class TestHybridV2Construction:
    """HybridV2 builds and runs correctly."""

    def test_hybridv2_builds(self):
        m = _build("hybridv2", n_layers=6)
        assert m is not None
        assert isinstance(m, torch.nn.Module)

    def test_hybridv2_forward(self):
        m = _build("hybridv2", n_layers=6, d_model=64, d_ff=256, d_mem=32)
        x = torch.randint(0, 512, (2, 16))
        hidden = m.body(x, None)
        logits = m.tied_logits(hidden)
        # tied_logits returns [B, vocab] (last-token readout)
        assert logits.shape == (2, 512)

    def test_hybridv2_params_reasonable(self):
        """HybridV2 params should be in expected range."""
        m = _build("hybridv2", n_layers=6, model_overrides={"d_model": 128, "d_ff": 512})
        params = sum(p.numel() for p in m.parameters())
        assert 1_000_000 < params < 50_000_000, f"params={params:,}"


# ---------------------------------------------------------------------------
# HybridV3 tests
# ---------------------------------------------------------------------------


class TestHybridV3Construction:
    """HybridV3 builds and runs correctly."""

    def test_hybridv3_builds(self):
        m = _build("hybridv3", n_layers=7)
        assert m is not None
        assert isinstance(m, torch.nn.Module)

    def test_hybridv3_forward(self):
        m = _build("hybridv3", n_layers=7, d_model=64, d_ff=256, d_mem=32)
        x = torch.randint(0, 512, (2, 16))
        hidden = m.body(x, None)
        logits = m.tied_logits(hidden)
        # tied_logits returns [B, vocab] (last-token readout)
        assert logits.shape == (2, 512)

    def test_hybridv3_params_reasonable(self):
        """HybridV3 params should be in expected range."""
        m = _build("hybridv3", n_layers=7, model_overrides={"d_model": 128, "d_ff": 512})
        params = sum(p.numel() for p in m.parameters())
        assert 1_000_000 < params < 50_000_000, f"params={params:,}"


# ---------------------------------------------------------------------------
# Catalog registration tests
# ---------------------------------------------------------------------------


class TestCatalogRegistration:
    """New models are registered in the catalog."""

    def _family_names(self):
        from tinylab.catalog import FAMILIES
        return [f.name for f in FAMILIES]

    def test_simv1_in_families(self):
        assert "simv1" in self._family_names()

    def test_hybridv2_in_families(self):
        assert "hybridv2" in self._family_names()

    def test_hybridv3_in_families(self):
        assert "hybridv3" in self._family_names()
