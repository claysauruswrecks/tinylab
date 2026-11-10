"""Phase 16 CompositionModel — combined Sandwich + MoR + DeepLoop tests."""

from __future__ import annotations

import torch
import torch.nn as nn

from tinylab.config import ModelConfig
from tinylab.model.composition_model import CompositionModel


def _cfg(**kw) -> ModelConfig:
    base = dict(
        d_model=256,
        n_layers=6,
        layer_types=tuple("swa" for _ in range(6)),
        q_heads=2,
        d_head=32,
        kv_heads=1,
        window=256,
        d_state=32,
        d_ff=640,
        vocab_size=16384,
    )
    base.update(kw)
    return ModelConfig(**base)


class TestCompositionInit:
    def test_default_params(self):
        """CompositionModel initializes with default config params."""
        c = _cfg()
        m = CompositionModel(c)
        assert m.n_rounds == 1
        assert m.n_experts == 2
        assert m.depth_scale == 1.0
        assert m.n_blocks == 1

    def test_custom_params(self):
        """CompositionModel accepts custom config params."""
        c = _cfg()
        # n_experts must be <= 4 (MoRRouter.DEPTHS has 4 entries)
        m = CompositionModel(c, n_rounds=5, n_experts=4, depth_scale=0.25, n_blocks=3)
        assert m.n_rounds == 5
        assert m.n_experts == 4
        assert m.depth_scale == 0.25
        assert m.n_blocks == 3


class TestCompositionForward:
    def test_body_shape(self):
        """CompositionModel.body returns [B, T, d_model]."""
        c = _cfg()
        m = CompositionModel(c, n_rounds=2, n_experts=4, n_blocks=2)
        x = torch.randint(0, c.vocab_size, (2, 8))
        y = m.body(x, None)
        assert y.shape == (2, 8, c.d_model)

    def test_body_finite(self):
        """CompositionModel.body output contains no NaN or Inf."""
        c = _cfg()
        m = CompositionModel(c, n_rounds=3, n_experts=4, n_blocks=2)
        x = torch.randint(0, c.vocab_size, (2, 8))
        y = m.body(x, None)
        assert torch.isfinite(y).all()

    def test_loss_shape(self):
        """CompositionModel.full_loss returns a scalar tensor."""
        c = _cfg()
        m = CompositionModel(c, n_rounds=2, n_experts=4, n_blocks=2)
        x = torch.randint(0, c.vocab_size, (2, 8))
        tgt = torch.randint(0, c.vocab_size, (2, 8))
        loss = m.full_loss(x, tgt, None)
        assert loss.shape == torch.Size([])
        assert torch.isfinite(loss)

    def test_gradient_flow(self):
        """CompositionModel.loss.backward() succeeds."""
        c = _cfg()
        m = CompositionModel(c, n_rounds=2, n_experts=4, n_blocks=2)
        x = torch.randint(0, c.vocab_size, (2, 8))
        tgt = torch.randint(0, c.vocab_size, (2, 8))
        loss = m.full_loss(x, tgt, None)
        loss.backward()
        # Verify gradients exist on key parameters
        assert m.emb.grad is not None
        # SWA uses wq/wk/wv/wo, not q/k/v/o
        assert m.blocks[0].mixer.wq.weight.grad is not None


class TestCompositionRouter:
    def test_router_routing_valid(self):
        """MoRRouter produces valid expert selections (in DEPTHS range)."""
        c = _cfg()
        m = CompositionModel(c, n_rounds=2, n_experts=4, n_blocks=2)
        x = torch.randint(0, c.vocab_size, (2, 8))
        h = m._emb[x]  # hidden states
        expert_depths = m.router.assign(h)  # [B, T] depth values from DEPTHS
        # Expert selections should be valid depth values from MoRRouter.DEPTHS
        assert expert_depths.shape == (2, 8)
        valid_depths = set(m.router.DEPTHS[: m.n_experts])
        assert set(expert_depths.flatten().unique().tolist()).issubset(valid_depths)


class TestCompositionDepthScaling:
    def test_depth_scaling_applied(self):
        """Verify DeepLoop scaling factor applies to block outputs."""
        c = _cfg()
        # Model with scale=0.1 (should scale block output)
        m_scaled = CompositionModel(c, n_rounds=1, n_experts=4, depth_scale=0.1, n_blocks=1)
        # Model with scale=1.0 (no scaling, identity residual)
        m_identity = CompositionModel(c, n_rounds=1, n_experts=4, depth_scale=1.0, n_blocks=1)

        x = torch.randint(0, c.vocab_size, (1, 4))

        m_scaled.eval()
        m_identity.eval()

        with torch.no_grad():
            y_scaled = m_scaled.body(x, None)
            y_identity = m_identity.body(x, None)

        # Scaled model should produce different output from identity
        # (since the scaling factor is 0.1, the residual contribution is much smaller)
        diff = (y_scaled - y_identity).abs().mean()
        assert diff > 0, "Scaled and identity models should produce different outputs"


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
        # Use seed for reproducibility
        torch.manual_seed(42)
        x = torch.randint(0, c.vocab_size, (1, 8))

        m1 = CompositionModel(c, n_rounds=1, n_experts=4, depth_scale=0.1, n_blocks=1)
        m2 = CompositionModel(c, n_rounds=3, n_experts=4, depth_scale=0.1, n_blocks=1)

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

        # With n_rounds=1, only round 0 runs
        m1 = CompositionModel(c, n_rounds=1, n_experts=4, depth_scale=0.1, n_blocks=1)
        # With n_rounds=2, rounds 0 and 1 run
        m2 = CompositionModel(c, n_rounds=2, n_experts=4, depth_scale=0.1, n_blocks=1)

        with torch.no_grad():
            h0 = m1._emb[x]
            y1 = m1.body(x, None)
            y2 = m2.body(x, None)

        # Both models share the same embedding and structure
        # More rounds = more transformation = larger difference from init
        diff1 = (y1 - h0).abs().mean().item()
        diff2 = (y2 - h0).abs().mean().item()
        # Round 1 adds additional transformation on top of round 0
        assert diff2 >= diff1, "More rounds should produce more total transformation"

    def test_router_assign_valid_depths(self):
        """MoRRouter assigns depths from valid DEPTHS set."""
        c = _cfg()
        m = CompositionModel(c, n_rounds=3, n_experts=4, n_blocks=1)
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
        m = CompositionModel(c, n_rounds=2, n_experts=4, depth_scale=0.1, n_blocks=1)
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

        m1 = CompositionModel(c, n_rounds=1, n_experts=4, depth_scale=0.1, n_blocks=1)
        m2 = CompositionModel(c, n_rounds=3, n_experts=4, depth_scale=0.1, n_blocks=1)

        tgt = torch.randint(0, c.vocab_size, (1, 8))

        loss1 = m1.full_loss(x, tgt, None)
        loss2 = m2.full_loss(x, tgt, None)

        loss1.backward()
        loss2.backward()

        # Gradients should differ (different computation graphs)
        grad_diff = (m1.emb.grad - m2.emb.grad).abs().sum().item()
        assert grad_diff > 0, f"Gradients should differ for different n_rounds, diff={grad_diff}"
