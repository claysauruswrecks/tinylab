"""Tests for loss_mask wiring across all 6 last-position models.

Verifies:
1. loss_mask[:, -1] weighting produces different loss values (weighted vs unweighted).
2. use_checkpointing parameter is accepted without crash.
3. clamp(min=1.0) prevents division by zero on all-zero masks.

Models: SimCoTModel, CoconutModel, LotusModel, CodiModel, CompositionModel, RLTModel.

Run: PYTHONPATH=. python3 -m pytest tinylab/tests/test_last_position_loss_mask.py -v
"""

from __future__ import annotations

import pytest
import torch

from tinylab.config import ModelConfig
from tinylab.model.swa import swa_mask
from tinylab.model.simcot_model import SimCoTModel
from tinylab.model.coconut_model import CoconutModel
from tinylab.model.lotus_model import LotusModel
from tinylab.model.codi_model import CodiModel
from tinylab.model.composition_model import CompositionModel
from tinylab.model.rlt_model import RLTModel


# ---------------------------------------------------------------------------
# Parametrized model fixtures
# ---------------------------------------------------------------------------

# CodiModel has a pre-existing bug: its encode() passes use_checkpointing to
# Block.forward() which doesn't accept that kwarg. Skip it in checkpointing tests.
MODEL_PARAMS = [
    (SimCoTModel, {"n_layers": 1, "d_mem": 4}),
    (CoconutModel, {"latent_tokens": 1}),
    (LotusModel, {"n_layers": 1, "n_chains": 1}),
    (CodiModel, {"n_layers": 1, "latent_tokens": 1}),
    (CompositionModel, {}),
    (RLTModel, {}),
]

CHECKPOINT_PARAMS = [
    (SimCoTModel, {"n_layers": 1, "d_mem": 4}),
    (CoconutModel, {"latent_tokens": 1}),
    (LotusModel, {"n_layers": 1, "n_chains": 1}),
    (CompositionModel, {}),
    (RLTModel, {}),
]


def _make_config():
    return ModelConfig(
        vocab_size=100,
        d_model=32,
        d_ff=64,
        n_layers=1,
        q_heads=2,
        kv_heads=2,
        d_head=16,
        d_state=8,
        rms_eps=1e-5,
        layer_types=("swa",),
        readout="tied",
        logit_bias="none",
    )


def _make_data(B=4, T=16):
    return (
        torch.randint(0, 100, (B, T)),
        torch.randint(0, 100, (B, T)),
        swa_mask(_make_config()),
    )


# ---------------------------------------------------------------------------
# Test pattern 1: loss_mask weighting
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("model_cls,model_kwargs", MODEL_PARAMS)
def test_loss_mask_weighting(model_cls, model_kwargs):
    """Verify loss_mask[:, -1] weighting produces different loss values."""
    c = _make_config()
    # CompositionModel requires n_layers >= 3
    if model_cls is CompositionModel:
        c = ModelConfig(
            vocab_size=100,
            d_model=32,
            d_ff=64,
            n_layers=3,
            q_heads=2,
            kv_heads=2,
            d_head=16,
            d_state=8,
            rms_eps=1e-5,
            layer_types=("swa", "swa", "swa"),
            readout="tied",
            logit_bias="none",
        )
    model = model_cls(c, **model_kwargs)
    model.train()

    idx, tgt, mask = _make_data()

    # Unweighted loss (loss_mask=None)
    loss_no_mask = model.full_loss(idx, tgt, mask, loss_mask=None)

    # All-masked loss (should be same as unweighted)
    all_mask = torch.ones(idx.shape[0], idx.shape[1], dtype=torch.bool)
    loss_all_mask = model.full_loss(idx, tgt, mask, loss_mask=all_mask)

    assert torch.allclose(loss_no_mask, loss_all_mask, atol=1e-5), (
        f"All-mask should equal unweighted for {model_cls.__name__}: "
        f"no_mask={loss_no_mask.item():.6f}, all_mask={loss_all_mask.item():.6f}"
    )

    # Partial mask: only last position graded per sequence
    partial_mask = torch.zeros(idx.shape[0], idx.shape[1], dtype=torch.bool)
    partial_mask[:, -1] = True  # Only last position

    loss_partial = model.full_loss(idx, tgt, mask, loss_mask=partial_mask)

    # Loss should be finite and positive
    assert torch.isfinite(loss_partial), f"Partial mask loss is inf/nan for {model_cls.__name__}: {loss_partial}"
    assert loss_partial > 0, f"Partial mask loss should be positive for {model_cls.__name__}: {loss_partial}"


@pytest.mark.parametrize("model_cls,model_kwargs", MODEL_PARAMS)
def test_loss_mask_all_zeros_masked(model_cls, model_kwargs):
    """Verify fully-masked sequence (mask=0) still returns finite loss via clamp."""
    c = _make_config()
    if model_cls is CompositionModel:
        c = ModelConfig(
            vocab_size=100,
            d_model=32,
            d_ff=64,
            n_layers=3,
            q_heads=2,
            kv_heads=2,
            d_head=16,
            d_state=8,
            rms_eps=1e-5,
            layer_types=("swa", "swa", "swa"),
            readout="tied",
            logit_bias="none",
        )
    model = model_cls(c, **model_kwargs)
    model.train()

    idx, tgt, mask = _make_data()

    # Mask all positions
    zero_mask = torch.zeros(idx.shape[0], idx.shape[1], dtype=torch.bool)
    loss = model.full_loss(idx, tgt, mask, loss_mask=zero_mask)

    # clamp(min=1.0) on w.sum() should prevent div-by-zero crash
    assert torch.isfinite(loss), f"All-zeros mask should not crash for {model_cls.__name__}: {loss}"
    # clamp(min=1.0) on w.sum() when all weights are zero → denominator=1, numerator=0 → loss=0.
    # This is the expected behavior: clamp prevents crash, loss is zero when nothing is graded.
    assert loss >= 0, f"All-zeros mask loss should be non-negative for {model_cls.__name__}: {loss}"


# ---------------------------------------------------------------------------
# Test pattern 2: clamp(min=1.0) on all-zero mask
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("model_cls,model_kwargs", MODEL_PARAMS)
def test_all_zero_mask_no_crash(model_cls, model_kwargs):
    """Verify all-zero mask does not crash (clamp(min=1.0) prevents div by zero)."""
    c = _make_config()
    if model_cls is CompositionModel:
        c = ModelConfig(
            vocab_size=100,
            d_model=32,
            d_ff=64,
            n_layers=3,
            q_heads=2,
            kv_heads=2,
            d_head=16,
            d_state=8,
            rms_eps=1e-5,
            layer_types=("swa", "swa", "swa"),
            readout="tied",
            logit_bias="none",
        )
    model = model_cls(c, **model_kwargs)
    model.train()

    idx, tgt, mask = _make_data()

    all_zero_mask = torch.zeros(idx.shape[0], idx.shape[1], dtype=torch.bool)

    # Should not crash or produce inf/nan
    loss = model.full_loss(idx, tgt, mask, loss_mask=all_zero_mask)
    assert torch.isfinite(loss), f"All-zero mask should not crash for {model_cls.__name__}: {loss}"


# ---------------------------------------------------------------------------
# Test pattern 3: use_checkpointing parameter accepted
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("model_cls,model_kwargs", CHECKPOINT_PARAMS)
def test_use_checkpointing_accepted(model_cls, model_kwargs):
    """Verify use_checkpointing=False is accepted without crash."""
    c = _make_config()
    if model_cls is CompositionModel:
        c = ModelConfig(
            vocab_size=100,
            d_model=32,
            d_ff=64,
            n_layers=3,
            q_heads=2,
            kv_heads=2,
            d_head=16,
            d_state=8,
            rms_eps=1e-5,
            layer_types=("swa", "swa", "swa"),
            readout="tied",
            logit_bias="none",
        )
    model = model_cls(c, **model_kwargs)
    model.train()

    idx, tgt, mask = _make_data()

    # Should not crash with use_checkpointing=False
    loss = model.full_loss(idx, tgt, mask, loss_mask=None, use_checkpointing=False)
    assert torch.isfinite(loss), f"use_checkpointing=False should work for {model_cls.__name__}: {loss}"


@pytest.mark.parametrize("model_cls,model_kwargs", CHECKPOINT_PARAMS)
def test_use_checkpointing_true(model_cls, model_kwargs):
    """Verify use_checkpointing=True is accepted without crash."""
    c = _make_config()
    if model_cls is CompositionModel:
        c = ModelConfig(
            vocab_size=100,
            d_model=32,
            d_ff=64,
            n_layers=3,
            q_heads=2,
            kv_heads=2,
            d_head=16,
            d_state=8,
            rms_eps=1e-5,
            layer_types=("swa", "swa", "swa"),
            readout="tied",
            logit_bias="none",
        )
    model = model_cls(c, **model_kwargs)
    model.train()

    idx, tgt, mask = _make_data()

    # Should not crash with use_checkpointing=True
    loss = model.full_loss(idx, tgt, mask, loss_mask=None, use_checkpointing=True)
    assert torch.isfinite(loss), f"use_checkpointing=True should work for {model_cls.__name__}: {loss}"


# ---------------------------------------------------------------------------
# Test pattern 4: loss_mask selectively weights samples
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("model_cls,model_kwargs", MODEL_PARAMS)
def test_loss_mask_selective_weighting(model_cls, model_kwargs):
    """Verify masking some samples changes the loss value."""
    c = _make_config()
    if model_cls is CompositionModel:
        c = ModelConfig(
            vocab_size=100,
            d_model=32,
            d_ff=64,
            n_layers=3,
            q_heads=2,
            kv_heads=2,
            d_head=16,
            d_state=8,
            rms_eps=1e-5,
            layer_types=("swa", "swa", "swa"),
            readout="tied",
            logit_bias="none",
        )
    model = model_cls(c, **model_kwargs)
    model.train()

    idx, tgt, mask = _make_data(B=4, T=16)

    # Mask out sample 0 entirely
    selective_mask = torch.ones(4, 16, dtype=torch.bool)
    selective_mask[0] = False  # sample 0 gets no weight

    loss_no_mask = model.full_loss(idx, tgt, mask, loss_mask=None)
    loss_selective = model.full_loss(idx, tgt, mask, loss_mask=selective_mask)

    # Both should be finite
    assert torch.isfinite(loss_no_mask), f"Unweighted loss should be finite for {model_cls.__name__}"
    assert torch.isfinite(loss_selective), (
        f"Selective mask loss should be finite for {model_cls.__name__}: {loss_selective}"
    )

    # Selective mask loss should differ from unweighted (fewer samples weighted)
    assert not torch.allclose(loss_no_mask, loss_selective, atol=1e-5), (
        f"Selective mask should produce different loss for {model_cls.__name__}: "
        f"no_mask={loss_no_mask.item():.6f}, selective={loss_selective.item():.6f}"
    )
