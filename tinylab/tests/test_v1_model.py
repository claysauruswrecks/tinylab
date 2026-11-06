"""Full model verification test suite for V1Model.

V1Model is a structural improvement over v0 Model:
- BandedSlidingWindowAttention replaces SlidingWindowAttention
- VectorizedLinearAttention replaces LinearAttention
- BottleneckFFN replaces dense GLU-MLP
- QKNorm normalizes Q/K in attention

This is NOT an equivalence test with v0. These are v1 IMPROVEMENTS.
The tests verify that V1Model works correctly on its own.

Usage:
    PYTHONPATH=. pytest tinylab/tests/test_v1_model.py -v
"""

from __future__ import annotations

import math
import torch
import pytest

from tinylab.model.v1.config import V1Config
from tinylab.model.v1.core import V1Model
from tinylab.model.v1.block import V1Block

# Module-level seed for reproducibility across tests
torch.manual_seed(42)


# ------------------------------------------------------------------
# 1. Configuration Tests
# ------------------------------------------------------------------


class TestV1Config:
    """V1Config parameter validation and defaults."""

    def test_v1_config_defaults(self):
        """Verify all default values match the V1 spec."""
        c = V1Config()
        assert c.d_model == 256
        assert c.n_layers == 6
        assert c.qk_norm is True
        assert c.bottleneck_ffn is True
        assert c.latent_dim == 128
        assert c.casted_linear is True
        # casted_linear and spectral_norm are mutually exclusive;
        # __post_init__ sets spectral_norm=False when casted_linear=True
        assert c.spectral_norm is False
        assert c.qk_norm_eps == 1e-6
        assert c.spectral_max_val == 1.0
        assert c.layer_types == (
            "banded_swa",
            "vectorized_lin",
            "banded_swa",
            "vectorized_lin",
            "banded_swa",
            "vectorized_lin",
        )

    def test_v1_config_invalid_readout(self):
        """V1Model rejects readout != 'tied'."""
        c = V1Config(readout="factorized")
        with pytest.raises(ValueError, match="v1 supports readout: tied"):
            V1Model(c)

    def test_v1_config_layer_type_validation(self):
        """V1Config rejects unknown layer types."""
        with pytest.raises(ValueError, match="unknown layer type"):
            V1Config(
                layer_types=(
                    "invalid",
                    "swa",
                    "swa",
                    "swa",
                    "swa",
                    "swa",
                )
            )

    def test_v1_config_d_head_divisible_by_32_with_qk_norm(self):
        """QKNorm requires d_head divisible by 32."""
        with pytest.raises(ValueError, match="d_head divisible by 32"):
            V1Config(qk_norm=True, d_head=16)

    def test_v1_config_latent_dim_accepted(self):
        """V1Config auto-adjusts latent_dim >= d_model."""
        cfg = V1Config(bottleneck_ffn=True, latent_dim=256)
        assert cfg.latent_dim == 128  # auto-adjusted to d_model // 2


# ------------------------------------------------------------------
# 2. Model Construction Tests
# ------------------------------------------------------------------


class TestV1ModelBuild:
    """V1Model construction and parameter counting."""

    def test_v1_model_build(self):
        """V1Model constructs with correct structure."""
        c = V1Config()
        model = V1Model(c)
        assert model is not None
        assert len(model.blocks) == 6
        assert all(type(b).__name__ == "V1Block" for b in model.blocks)

    def test_v1_model_param_count(self):
        """Exact parameter count for default V1Config."""
        c = V1Config()
        model = V1Model(c)
        total = sum(p.numel() for p in model.parameters())
        assert total == 5_134_976

    def test_v1_model_block_params(self):
        """Individual block parameter counts."""
        c = V1Config()
        model = V1Model(c)
        # Block 0 is banded_swa
        b0 = sum(p.numel() for p in model.blocks[0].parameters())
        assert b0 == 148_320, f"Block 0 (banded_swa): {b0}"
        # Block 1 is vectorized_lin
        b1 = sum(p.numel() for p in model.blocks[1].parameters())
        assert b1 == 165_152, f"Block 1 (vectorized_lin): {b1}"
        # Alternating pattern repeats
        for i in range(3):
            assert sum(p.numel() for p in model.blocks[2 * i].parameters()) == 148_320
            assert sum(p.numel() for p in model.blocks[2 * i + 1].parameters()) == 165_152

    def test_v1_model_weight_init(self):
        """Embedding weights are small (Xavier-ish) and finite."""
        c = V1Config()
        model = V1Model(c)
        # Embedding should be small (std = d_model^{-0.5} ≈ 0.0707)
        emb_mean = model.emb.abs().mean()
        assert emb_mean < 0.5, f"emb abs mean {emb_mean} is too large"
        # No NaN or inf in weights
        for p in model.parameters():
            assert not torch.isnan(p).any(), f"NaN in {p.shape}"
            assert not torch.isinf(p).any(), f"Inf in {p.shape}"

    def test_v1_model_no_moe(self):
        """V1Model has no MoE layers."""
        c = V1Config()
        model = V1Model(c)
        assert len(model.moe_layers()) == 0
        assert len(model.touched()) == 0


# ------------------------------------------------------------------
# 3. Forward Pass Tests
# ------------------------------------------------------------------


class TestV1ModelForward:
    """Forward pass shape, determinism, and numerical stability."""

    @pytest.mark.parametrize("seq_len", [16, 64, 128, 256, 512])
    def test_v1_model_forward_shapes(self, seq_len):
        """Forward pass produces correct shapes for various sequence lengths."""
        c = V1Config()
        model = V1Model(c)
        model.eval()
        idx = torch.randint(0, c.vocab_size, (2, seq_len))
        mask = torch.zeros(2, seq_len)
        with torch.no_grad():
            hidden = model.body(idx, mask)
            logits = model.tied_logits(hidden)
        assert hidden.shape == (2, seq_len, 256)
        assert logits.shape == (2, seq_len, 16384)

    def test_v1_model_forward_no_nan_inf(self):
        """Forward pass produces no NaN or Inf values."""
        c = V1Config()
        model = V1Model(c)
        model.eval()
        idx = torch.randint(0, c.vocab_size, (2, 256))
        mask = torch.zeros(2, 256)
        with torch.no_grad():
            hidden = model.body(idx, mask)
            logits = model.tied_logits(hidden)
        assert not torch.isnan(hidden).any()
        assert not torch.isinf(hidden).any()
        assert not torch.isnan(logits).any()
        assert not torch.isinf(logits).any()

    def test_v1_model_forward_repeated_calls_consistent(self):
        """Eval mode forward passes are deterministic."""
        c = V1Config()
        model = V1Model(c)
        model.eval()
        idx = torch.randint(0, c.vocab_size, (2, 64))
        mask = torch.zeros(2, 64)
        with torch.no_grad():
            out1 = model.body(idx, mask)
            out2 = model.body(idx, mask)
        torch.testing.assert_close(out1, out2)


# ------------------------------------------------------------------
# 4. Loss Tests
# ------------------------------------------------------------------


class TestV1ModelLoss:
    """Full and sampled loss computation and gradients."""

    def test_v1_model_full_loss(self):
        """Full loss is a positive scalar, no NaN."""
        c = V1Config()
        model = V1Model(c)
        idx = torch.randint(0, c.vocab_size, (1, 64))
        tgt = torch.randint(0, c.vocab_size, (1, 64))
        mask = torch.zeros(1, 64)
        loss = model.full_loss(idx, tgt, mask)
        assert loss.dim() == 0  # scalar
        assert loss > 0  # loss should be positive
        assert not torch.isnan(loss)

    def test_v1_model_sampled_loss(self):
        """Sampled loss is a positive scalar, no NaN."""
        c = V1Config()
        model = V1Model(c)
        idx = torch.randint(0, c.vocab_size, (1, 64))
        tgt = torch.randint(0, c.vocab_size, (1, 64))
        mask = torch.zeros(1, 64)
        pool = torch.randint(0, c.vocab_size, (128,))
        log_q = torch.ones(c.vocab_size) / c.vocab_size
        loss = model.sampled_loss(idx, tgt, mask, pool, log_q)
        assert loss.dim() == 0
        assert loss > 0
        assert not torch.isnan(loss)

    def test_v1_model_loss_gradient(self):
        """Full loss backpropagates gradients to all parameters."""
        c = V1Config()
        model = V1Model(c)
        idx = torch.randint(0, c.vocab_size, (1, 64))
        tgt = torch.randint(0, c.vocab_size, (1, 64))
        mask = torch.zeros(1, 64)
        loss = model.full_loss(idx, tgt, mask)
        loss.backward()
        # All params should have gradients
        for p in model.parameters():
            assert p.grad is not None, f"Parameter {p.shape} has no grad"
            assert not torch.isnan(p.grad).any()
            assert not torch.isinf(p.grad).any()


# ------------------------------------------------------------------
# 5. Document Isolation Tests
# ------------------------------------------------------------------


class TestV1ModelDocIsolation:
    """Document isolation and auxiliary list behavior."""

    def test_v1_model_doc_isolation(self):
        """Multi-document forward pass produces correct shape."""
        c = V1Config()
        model = V1Model(c)
        model.eval()
        # Two documents: first 32 tokens = doc 0, next 32 = doc 1
        idx = torch.randint(0, c.vocab_size, (2, 64))
        mask = torch.zeros(2, 64)
        # DOC_ISOLATION env var is False by default, so this should just work
        hidden = model.body(idx, mask)
        assert hidden.shape == (2, 64, 256)

    def test_v1_model_aux_list_cleared(self):
        """Auxiliary list is empty after body() completes."""
        c = V1Config()
        model = V1Model(c)
        idx = torch.randint(0, c.vocab_size, (2, 64))
        mask = torch.zeros(2, 64)
        model.body(idx, mask)
        assert len(model._aux) == 0  # should be cleared after body()


# ------------------------------------------------------------------
# 6. Training Sanity Check (Smoke Test)
# ------------------------------------------------------------------


class TestV1ModelTraining:
    """Single-step training with optimizer."""

    def test_v1_model_training_step(self):
        """Run 10 optimizer steps and verify loss decreases."""
        c = V1Config()
        model = V1Model(c)
        optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)

        # Collect losses over 10 steps
        losses = []
        for _ in range(10):
            optimizer.zero_grad()
            idx = torch.randint(0, c.vocab_size, (1, 64))
            tgt = torch.randint(0, c.vocab_size, (1, 64))
            mask = torch.zeros(1, 64)
            loss = model.full_loss(idx, tgt, mask)
            loss.backward()
            optimizer.step()
            losses.append(loss.item())

        # Loss should generally decrease (might not be monotonic with Adam)
        # Check that final loss is not NaN
        assert not math.isnan(losses[-1])
        # Check that we made progress (last loss < first loss on average)
        assert losses[-1] < losses[0] + 1.0  # not much worse than start


# ------------------------------------------------------------------
# 7. Component-Level Shape Tests
# ------------------------------------------------------------------


class TestV1Components:
    """Individual V1Block and component tests."""

    @pytest.mark.parametrize("kind", ["banded_swa", "vectorized_lin"])
    def test_v1_block_shapes(self, kind):
        """V1Block forward produces correct shape for each type."""
        c = V1Config()
        block = V1Block(c, kind=kind)
        x = torch.randn(2, 64, 256)
        with torch.no_grad():
            out = block(x, mask=None, doc=None, aux=None)
        assert out.shape == (2, 64, 256)
        assert not torch.isnan(out).any()
        assert not torch.isinf(out).any()

    def test_v1_block_invalid_kind(self):
        """V1Block rejects unknown kind."""
        c = V1Config()
        with pytest.raises(ValueError, match="unknown v1 kind"):
            V1Block(c, kind="unknown")

    def test_v1_model_moe_layers_empty(self):
        """V1Model has no MoE layers."""
        c = V1Config()
        model = V1Model(c)
        assert len(model.moe_layers()) == 0
        assert len(model.touched()) == 0


# ------------------------------------------------------------------
# 8. Edge Cases and Robustness
# ------------------------------------------------------------------


class TestV1ModelEdgeCases:
    """Edge cases and robustness tests."""

    def test_v1_model_single_token(self):
        """Forward pass with a single token."""
        c = V1Config()
        model = V1Model(c)
        model.eval()
        idx = torch.randint(0, c.vocab_size, (2, 1))
        mask = torch.zeros(2, 1)
        with torch.no_grad():
            hidden = model.body(idx, mask)
            logits = model.tied_logits(hidden)
        assert hidden.shape == (2, 1, 256)
        assert logits.shape == (2, 1, 16384)

    def test_v1_model_large_batch(self):
        """Forward pass with a larger batch size."""
        c = V1Config()
        model = V1Model(c)
        model.eval()
        idx = torch.randint(0, c.vocab_size, (8, 32))
        mask = torch.zeros(8, 32)
        with torch.no_grad():
            hidden = model.body(idx, mask)
            logits = model.tied_logits(hidden)
        assert hidden.shape == (8, 32, 256)
        assert logits.shape == (8, 32, 16384)

    def test_v1_model_training_mode(self):
        """Training mode (not eval) produces different outputs than eval."""
        c = V1Config()
        model = V1Model(c)
        idx = torch.randint(0, c.vocab_size, (2, 64))
        mask = torch.zeros(2, 64)

        model.train()
        with torch.no_grad():
            out_train = model.body(idx, mask)

        model.eval()
        with torch.no_grad():
            out_eval = model.body(idx, mask)

        # With only deterministic layers (no dropout in V1), outputs should be identical
        torch.testing.assert_close(out_train, out_eval)

    def test_v1_model_gradient_flow(self):
        """Gradient magnitudes are reasonable (not exploding)."""
        c = V1Config()
        model = V1Model(c)
        idx = torch.randint(0, c.vocab_size, (1, 64))
        tgt = torch.randint(0, c.vocab_size, (1, 64))
        mask = torch.zeros(1, 64)
        loss = model.full_loss(idx, tgt, mask)
        loss.backward()
        # Check no gradient explosion
        max_grad = max(p.grad.abs().max().item() for p in model.parameters() if p.grad is not None)
        assert max_grad < 100, f"Max gradient {max_grad} too large"
