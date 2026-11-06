"""Test suite for Coconut latent-CoT variants: LOTUS, CODI, SIM-CoT.

Tests all three models for:
- Correct initialization
- Correct output shapes
- Correct loss computation
- Interface compatibility with CoconutModel
- stored_params() returns positive counts
- Gradient flow

Each model should match CoconutModel's exact interface:
    body(idx, mask) -> [B, d_model]
    full_loss(idx, tgt, mask) -> scalar loss
    tied_logits(hidden) -> [B, vocab]
    stored_params() -> int > 0
    emb -> nn.Parameter
"""

from __future__ import annotations

import torch
import torch.nn as nn

import pytest

from tinylab.config import ModelConfig
from tinylab.model.lotus_model import LotusModel
from tinylab.model.codi_model import CodiModel
from tinylab.model.simcot_model import SimCoTModel


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def config():
    """Small ModelConfig for fast tests."""
    return ModelConfig(
        d_model=64,
        n_layers=2,
        layer_types=("swa", "swa"),
        q_heads=2,
        d_head=16,
        kv_heads=1,
        d_ff=128,
        vocab_size=128,
        rms_eps=1e-6,
        rope_base=10000.0,
    )


@pytest.fixture
def small_batch():
    """[B=2, T=8] token sequence."""
    return torch.randint(0, 128, (2, 8))


@pytest.fixture
def small_target():
    """[B=2, T=9] target sequence."""
    return torch.randint(0, 128, (2, 9))


@pytest.fixture
def lotus_model(config):
    return LotusModel(config, n_layers=2, n_chains=4)


@pytest.fixture
def codi_model(config):
    return CodiModel(config, n_layers=2, latent_tokens=4, discovery_lambda=0.1)


@pytest.fixture
def simcot_model(config):
    return SimCoTModel(config, n_layers=2, d_mem=config.d_model)


# ---------------------------------------------------------------------------
# LOTUS tests
# ---------------------------------------------------------------------------


class TestLotusInit:
    """Test LotusModel initialization."""

    def test_lotus_init(self, lotus_model, config):
        """LotusModel initializes without error, correct chain count."""
        assert hasattr(lotus_model, "n_chains")
        assert lotus_model.n_chains == 4
        assert hasattr(lotus_model, "decoder_blocks")
        assert len(lotus_model.decoder_blocks) == 4  # 4 chains
        assert hasattr(lotus_model, "pool_attn")
        # Each chain has 2 decoder blocks
        for chain_blocks in lotus_model.decoder_blocks:
            assert len(chain_blocks) == 2


class TestLotusBodyShape:
    """Test LotusModel body output shapes."""

    def test_lotus_body_shape(self, lotus_model, small_batch):
        """LotusModel body output is [B, d_model]."""
        B, T = small_batch.shape
        h = lotus_model.body(small_batch, None)
        assert h.shape == (B, lotus_model.c.d_model)


class TestLotusLossShape:
    """Test LotusModel loss computation."""

    def test_lotus_loss_shape(self, lotus_model, small_batch, small_target):
        """LotusModel full_loss returns a scalar tensor."""
        loss = lotus_model.full_loss(small_batch, small_target, None)
        assert loss.dim() == 0  # scalar
        assert torch.isfinite(loss)


# ---------------------------------------------------------------------------
# CODI tests
# ---------------------------------------------------------------------------


class TestCodiInit:
    """Test CodiModel initialization."""

    def test_codi_init(self, codi_model, config):
        """CodiModel initializes, discovery head exists."""
        assert hasattr(codi_model, "discovery_head")
        assert isinstance(codi_model.discovery_head, nn.Linear)
        assert codi_model.discovery_head.in_features == config.d_model
        assert codi_model.discovery_head.out_features == config.vocab_size
        assert codi_model.discovery_lambda == 0.1


class TestCodiLossComputation:
    """Test CodiModel loss computation with both latent and discovery."""

    def test_codi_loss_computation(self, codi_model, small_batch, small_target):
        """CodiModel full_loss includes both latent and discovery losses."""
        loss = codi_model.full_loss(small_batch, small_target, None)
        assert loss.dim() == 0
        assert torch.isfinite(loss)
        assert loss > 0  # loss should be positive (cross-entropy)


class TestCodiLambdaWeight:
    """Test that lambda weight affects the loss ratio in CodiModel."""

    def test_codi_lambda_weight(self, config):
        """Increasing lambda increases the discovery loss component ratio."""
        # Model with lambda=0.0 (no discovery loss)
        model_zero = CodiModel(config, n_layers=2, latent_tokens=4, discovery_lambda=0.0)
        # Model with lambda=1.0 (equal discovery loss)
        model_high = CodiModel(config, n_layers=2, latent_tokens=4, discovery_lambda=1.0)

        x = torch.randint(0, 128, (2, 8))
        t = torch.randint(0, 128, (2, 9))

        loss_zero = model_zero.full_loss(x, t, None)
        loss_high = model_high.full_loss(x, t, None)

        # Higher lambda should give higher total loss (discovery adds overhead)
        assert loss_high > loss_zero
        # Both should be finite
        assert torch.isfinite(loss_zero)
        assert torch.isfinite(loss_high)


# ---------------------------------------------------------------------------
# SIM-CoT tests
# ---------------------------------------------------------------------------


class TestSimCoTInit:
    """Test SimCoTModel initialization."""

    def test_simcot_init(self, simcot_model, config):
        """SimCoTModel initializes with memory cell."""
        assert hasattr(simcot_model, "d_mem")
        assert simcot_model.d_mem == config.d_model
        assert hasattr(simcot_model, "gru_wz")
        assert hasattr(simcot_model, "gru_wr")
        assert hasattr(simcot_model, "gru_wn")
        assert hasattr(simcot_model, "readout")
        assert isinstance(simcot_model.readout, nn.Linear)
        assert simcot_model.readout.in_features == 2 * config.d_model + config.q_heads * config.d_head
        assert simcot_model.readout.out_features == config.d_model


class TestSimCoTBodyShape:
    """Test SimCoTModel body output shapes."""

    def test_simcot_body_shape(self, simcot_model, small_batch):
        """SimCoTModel body output is [B, d_model]."""
        B, T = small_batch.shape
        h = simcot_model.body(small_batch, None)
        assert h.shape == (B, simcot_model.c.d_model)


class TestSimCoTLossShape:
    """Test SimCoTModel loss computation."""

    def test_simcot_loss_shape(self, simcot_model, small_batch, small_target):
        """SimCoTModel full_loss returns a scalar tensor."""
        loss = simcot_model.full_loss(small_batch, small_target, None)
        assert loss.dim() == 0
        assert torch.isfinite(loss)
        assert loss > 0


class TestSimCoTGradientFlow:
    """Test SimCoTModel gradient flow."""

    def test_simcot_gradient_flow(self, simcot_model, small_batch, small_target):
        """SimCoTModel loss.backward() succeeds without errors."""
        loss = simcot_model.full_loss(small_batch, small_target, None)
        loss.backward()
        # Verify gradients exist for parameters actually in the loss path
        # (bce_head is only used when bce_loss=True, so skip it)
        for name, param in simcot_model.named_parameters():
            if param.requires_grad and "bce_head" not in name:
                assert param.grad is not None, f"No gradient for {name}"
                assert torch.isfinite(param.grad).all(), f"Non-finite gradient for {name}"
        # Clean up gradients
        simcot_model.zero_grad()


# ---------------------------------------------------------------------------
# Interface compatibility tests
# ---------------------------------------------------------------------------


class TestAllInterfaceCompatibility:
    """All three models have the same core interface as CoconutModel."""

    def test_lotus_interface(self, lotus_model):
        """LotusModel has all required interface methods and attributes."""
        assert callable(lotus_model.body)
        assert callable(lotus_model.full_loss)
        assert callable(lotus_model.tied_logits)
        assert callable(lotus_model.stored_params)
        assert hasattr(lotus_model, "emb")
        assert isinstance(lotus_model.emb, nn.Parameter)

    def test_codi_interface(self, codi_model):
        """CodiModel has all required interface methods and attributes."""
        assert callable(codi_model.body)
        assert callable(codi_model.full_loss)
        assert callable(codi_model.tied_logits)
        assert callable(codi_model.stored_params)
        assert hasattr(codi_model, "emb")
        assert isinstance(codi_model.emb, nn.Parameter)

    def test_simcot_interface(self, simcot_model):
        """SimCoTModel has all required interface methods and attributes."""
        assert callable(simcot_model.body)
        assert callable(simcot_model.full_loss)
        assert callable(simcot_model.tied_logits)
        assert callable(simcot_model.stored_params)
        assert hasattr(simcot_model, "emb")
        assert isinstance(simcot_model.emb, nn.Parameter)


class TestInterfaceSignatureConsistency:
    """All models accept the same signatures for core methods."""

    def test_body_signature(self, config):
        """All models accept (idx, mask) for body."""
        x = torch.randint(0, 128, (2, 8))

        for ModelClass in [LotusModel, CodiModel, SimCoTModel]:
            model = ModelClass(config, n_layers=2)
            h = model.body(x, None)
            assert h.shape == (2, config.d_model)

    def test_tied_logits_signature(self, config):
        """All models accept (hidden) for tied_logits."""
        h_test = torch.randn(2, config.d_model)

        for ModelClass in [LotusModel, CodiModel, SimCoTModel]:
            model = ModelClass(config, n_layers=2)
            logits = model.tied_logits(h_test)
            assert logits.shape == (2, config.vocab_size)

    def test_full_loss_signature(self, config):
        """All models accept (idx, tgt, mask) for full_loss."""
        x = torch.randint(0, 128, (2, 8))
        t = torch.randint(0, 128, (2, 9))

        for ModelClass in [LotusModel, CodiModel, SimCoTModel]:
            model = ModelClass(config, n_layers=2)
            loss = model.full_loss(x, t, None)
            assert loss.dim() == 0


# ---------------------------------------------------------------------------
# stored_params tests
# ---------------------------------------------------------------------------


class TestStoredParamsPositive:
    """stored_params() returns positive counts for all models."""

    def test_lotus_stored_params_positive(self, lotus_model):
        """LotusModel has positive parameter count."""
        params = lotus_model.stored_params()
        assert params > 0, f"LotusModel.stored_params() returned {params}"

    def test_codi_stored_params_positive(self, codi_model):
        """CodiModel has positive parameter count."""
        params = codi_model.stored_params()
        assert params > 0, f"CodiModel.stored_params() returned {params}"

    def test_simcot_stored_params_positive(self, simcot_model):
        """SimCoTModel has positive parameter count."""
        params = simcot_model.stored_params()
        assert params > 0, f"SimCoTModel.stored_params() returned {params}"

    def test_lotus_stored_params_matches_actual(self, config):
        """LotusModel stored_params() matches actual parameter count."""
        model = LotusModel(config, n_layers=2)
        reported = model.stored_params()
        actual = sum(p.numel() for p in model.parameters())
        assert reported == actual, f"LotusModel: stored_params()={reported}, actual sum={actual}"

    def test_codi_stored_params_matches_actual(self, config):
        """CodiModel stored_params() matches actual parameter count."""
        model = CodiModel(config, n_layers=2)
        reported = model.stored_params()
        actual = sum(p.numel() for p in model.parameters())
        assert reported == actual, f"CodiModel: stored_params()={reported}, actual sum={actual}"

    def test_simcot_stored_params_matches_actual(self, config):
        """SimCoTModel stored_params() matches actual parameter count."""
        model = SimCoTModel(config, n_layers=2, d_mem=config.d_model)
        reported = model.stored_params()
        actual = sum(p.numel() for p in model.parameters())
        assert reported == actual, f"SimCoTModel: stored_params()={reported}, actual sum={actual}"
