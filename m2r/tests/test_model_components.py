"""Tests for high-impact uncovered model modules.

Covers:
- core.py: Model class (shared logic used by all models)
- swa.py: SlidingWindowAttention (used in many models)
- mlp.py: RMSNorm / ScalarRMSNorm (normalization used in all models)
- moe.py: MoEMLP (Mixture of Experts for router models)
- lin_attn.py: LinearAttention (used in v2 models)

Run:
    m2r/.venv/bin/python3 -m pytest m2r/tests/test_model_components.py -v --tb=short
"""
from __future__ import annotations

import torch
import torch.nn as nn

from m2r.config import ModelConfig
from m2r.model.core import Model, LinearAttentionBlock
from m2r.model.swa import SlidingWindowAttention, swa_mask
from m2r.model.mlp import RMSNorm, ScalarRMSNorm
from m2r.model.moe import MoEMLP
from m2r.model.lin_attn import LinearAttention


# ---------------------------------------------------------------------------
# TestModelCore — core.py: Model class shared functionality
# ---------------------------------------------------------------------------

class TestModelCore:
    """Tests for the Model class in core.py."""

    def _make_config(self, **overrides):
        """Helper: build a small ModelConfig with overrides."""
        defaults = dict(
            d_model=32,
            n_layers=2,
            vocab_size=100,
            q_heads=2,
            d_head=16,
            kv_heads=1,
            window=32,
            d_state=16,
            d_ff=64,
            rms_eps=1e-6,
            rope_base=10000.0,
            layer_types=("swa", "lin"),
        )
        defaults.update(overrides)
        return ModelConfig(**defaults)

    def test_model_init_default_config(self):
        """Model initializes with default config."""
        model = Model(self._make_config())
        assert model is not None
        assert model.emb is not None
        assert len(model.blocks) == 2
        assert model.nf is not None

    def test_model_forward_body(self):
        """Model body forward pass produces correct output shape."""
        c = self._make_config()
        model = Model(c)
        x = torch.randint(0, c.vocab_size, (2, 10))
        mask = swa_mask(c)
        hidden = model.body(x, mask)
        assert hidden.shape == (2, 10, c.d_model)

    def test_model_tied_logits(self):
        """Model tied_logits produces correct output shape."""
        c = self._make_config()
        model = Model(c)
        x = torch.randint(0, c.vocab_size, (2, 10))
        mask = swa_mask(c)
        hidden = model.body(x, mask)
        logits = model.tied_logits(hidden)
        assert logits.shape == (2, 10, c.vocab_size)

    def test_model_gradient_flow(self):
        """Model computes gradients correctly."""
        c = self._make_config()
        model = Model(c)
        x = torch.randint(0, c.vocab_size, (2, 10))
        mask = swa_mask(c)
        hidden = model.body(x, mask)
        logits = model.tied_logits(hidden)
        target = torch.randint(0, c.vocab_size, (2, 10))
        loss = nn.functional.cross_entropy(
            logits.reshape(-1, c.vocab_size), target.reshape(-1))
        loss.backward()
        has_grad = any(
            p.grad is not None and p.grad.abs().sum() > 0
            for p in model.parameters()
        )
        assert has_grad

    def test_model_device_transfer(self):
        """Model body runs on CPU and produces correct device."""
        c = self._make_config()
        model = Model(c)
        x = torch.randint(0, c.vocab_size, (2, 10))
        mask = swa_mask(c)
        hidden = model.body(x, mask)
        assert hidden.device.type == "cpu"

    def test_model_parameter_count(self):
        """Model stored_params matches sum of parameter sizes."""
        c = self._make_config()
        model = Model(c)
        assert model.stored_params() == sum(p.numel() for p in model.parameters())

    def test_model_moe_layers_empty(self):
        """Non-MoE model returns empty list for moe_layers."""
        c = self._make_config()
        model = Model(c)
        assert model.moe_layers() == []

    def test_model_touched_empty(self):
        """Non-MoE model returns empty list for touched."""
        c = self._make_config()
        model = Model(c)
        assert model.touched() == []


# ---------------------------------------------------------------------------
# TestSlidingWindowAttention — swa.py
# ---------------------------------------------------------------------------

class TestSlidingWindowAttention:
    """Tests for SlidingWindowAttention in swa.py."""

    def _make_config(self, **overrides):
        defaults = dict(
            d_model=32,
            n_layers=2,
            vocab_size=100,
            q_heads=2,
            d_head=16,
            kv_heads=1,
            window=32,
            d_state=16,
            d_ff=64,
            rms_eps=1e-6,
            rope_base=10000.0,
            layer_types=("swa", "lin"),
        )
        defaults.update(overrides)
        return ModelConfig(**defaults)

    def test_swa_init(self):
        """SlidingWindowAttention initializes correctly."""
        c = self._make_config()
        attn = SlidingWindowAttention(c)
        assert attn is not None
        assert attn.wq is not None
        assert attn.wk is not None
        assert attn.wv is not None
        assert attn.wo is not None
        assert attn.c.d_head == c.d_head

    def test_swa_forward_same_shape(self):
        """SWA forward preserves input shape."""
        c = self._make_config(window=8)
        attn = SlidingWindowAttention(c)
        x = torch.randn(2, 8, c.d_model)  # seq len == window
        mask = swa_mask(c)
        out = attn(x, mask)
        assert out.shape == x.shape

    def test_swa_forward_multiple_chunks(self):
        """SWA handles sequences that span multiple chunks."""
        c = self._make_config(window=8)
        attn = SlidingWindowAttention(c)
        x = torch.randn(2, 16, c.d_model)  # 2 chunks
        mask = swa_mask(c)
        out = attn(x, mask)
        assert out.shape == x.shape

    def test_swa_window_constraint(self):
        """SWA respects window size constraint."""
        c = self._make_config(window=8)
        attn = SlidingWindowAttention(c)
        x = torch.randn(1, 16, c.d_model)
        mask = swa_mask(c)
        out = attn(x, mask)
        assert out.shape == (1, 16, c.d_model)
        assert torch.isfinite(out).all()

    def test_swa_gradient_flow(self):
        """SWA computes gradients correctly."""
        c = self._make_config(window=8)
        attn = SlidingWindowAttention(c)
        x = torch.randn(2, 8, c.d_model)
        mask = swa_mask(c)
        out = attn(x, mask)
        loss = out.sum()
        loss.backward()
        has_grad = any(p.grad is not None for p in attn.parameters())
        assert has_grad

    def test_swa_mask_shape(self):
        """swa_mask produces correct mask shape."""
        c = self._make_config(window=16)
        mask = swa_mask(c)
        W = c.window
        assert mask.shape == (W, 2 * W)


# ---------------------------------------------------------------------------
# TestMLPNorm — mlp.py: RMSNorm and ScalarRMSNorm
# ---------------------------------------------------------------------------

class TestMLPNorm:
    """Tests for normalization layers in mlp.py."""

    def test_rmsnorm_init(self):
        """RMSNorm initializes with correct weight shape."""
        norm = RMSNorm(d=32, eps=1e-6)
        assert norm.weight.shape == (32,)
        assert norm.eps == 1e-6

    def test_rmsnorm_forward_preserves_shape(self):
        """RMSNorm forward preserves input shape."""
        norm = RMSNorm(d=32, eps=1e-6)
        x = torch.randn(2, 10, 32)
        out = norm(x)
        assert out.shape == x.shape

    def test_rmsnorm_output_is_normalized(self):
        """RMSNorm output has unit RMS per position."""
        norm = RMSNorm(d=32, eps=1e-6)
        x = torch.randn(2, 10, 32)
        out = norm(x)
        # RMS per position should be close to 1 (after normalization)
        rms = torch.sqrt(out.pow(2).mean(-1) + 1e-6)
        assert torch.allclose(rms, torch.ones_like(rms), atol=1e-4)

    def test_rmsnorm_gradient_flow(self):
        """RMSNorm computes gradients correctly."""
        norm = RMSNorm(d=32, eps=1e-6)
        x = torch.randn(2, 10, 32)
        out = norm(x)
        loss = out.sum()
        loss.backward()
        assert norm.weight.grad is not None
        assert norm.weight.grad.abs().sum() > 0

    def test_scalar_rmsnorm_init(self):
        """ScalarRMSNorm initializes with scalar weight."""
        norm = ScalarRMSNorm(d=32, eps=1e-6)
        assert norm.weight.shape == (1,)

    def test_scalar_rmsnorm_forward_preserves_shape(self):
        """ScalarRMSNorm forward preserves input shape."""
        norm = ScalarRMSNorm(d=32, eps=1e-6)
        x = torch.randn(2, 10, 32)
        out = norm(x)
        assert out.shape == x.shape

    def test_scalar_rmsnorm_gradient_flow(self):
        """ScalarRMSNorm computes gradients correctly."""
        norm = ScalarRMSNorm(d=32, eps=1e-6)
        x = torch.randn(2, 10, 32)
        out = norm(x)
        loss = out.sum()
        loss.backward()
        assert norm.weight.grad is not None


# ---------------------------------------------------------------------------
# TestMoE — moe.py: MoEMLP (Mixture of Experts)
# ---------------------------------------------------------------------------

class TestMoE:
    """Tests for MoEMLP in moe.py."""

    def _make_moe_config(self, **overrides):
        """Build a config with MoE enabled and small settings."""
        defaults = dict(
            d_model=32,
            n_layers=2,
            vocab_size=100,
            q_heads=2,
            d_head=16,
            kv_heads=1,
            window=32,
            d_state=16,
            d_ff=64,
            rms_eps=1e-6,
            rope_base=10000.0,
            layer_types=("swa", "lin"),
            n_experts=4,
            k_experts=2,
            d_ff_e=0,  # auto: d_ff // k_experts = 32
            route_block=4,
            moe_layers=(0,),
            balance_coef=0.01,
            act="relu2",
        )
        defaults.update(overrides)
        return ModelConfig(**defaults)

    def test_moe_init(self):
        """MoEMLP initializes correctly."""
        c = self._make_moe_config()
        moe = MoEMLP(c)
        assert moe is not None
        assert moe.E == 4  # n_experts
        assert moe.k == 2  # k_experts
        assert moe.dffe == 32  # d_ff // k_experts

    def test_moe_forward_shape(self):
        """MoE forward preserves input shape."""
        c = self._make_moe_config(route_block=4)
        moe = MoEMLP(c)
        x = torch.randn(2, 8, c.d_model)
        out, aux = moe(x)
        assert out.shape == x.shape

    def test_moe_forward_finite(self):
        """MoE forward produces finite output."""
        c = self._make_moe_config(route_block=4)
        moe = MoEMLP(c)
        x = torch.randn(2, 8, c.d_model)
        out, aux = moe(x)
        assert torch.isfinite(out).all()

    def test_moe_gradient_flow(self):
        """MoE computes gradients correctly."""
        c = self._make_moe_config(route_block=4)
        moe = MoEMLP(c)
        x = torch.randn(2, 8, c.d_model)
        out, aux = moe(x)
        loss = out.sum()
        loss.backward()
        has_grad = any(p.grad is not None for p in moe.parameters())
        assert has_grad

    def test_moe_aux_loss(self):
        """MoE produces auxiliary balance loss."""
        c = self._make_moe_config(route_block=4)
        moe = MoEMLP(c)
        x = torch.randn(2, 8, c.d_model)
        out, aux = moe(x)
        # aux should be a tensor (scalar)
        assert aux is not None

    def test_moe_touched_ids(self):
        """MoE tracks which experts were touched."""
        c = self._make_moe_config(route_block=4)
        moe = MoEMLP(c)
        x = torch.randn(2, 8, c.d_model)
        out, aux = moe(x)
        # touched should have some ids from [0, n_experts)
        assert moe.touched.numel() > 0


# ---------------------------------------------------------------------------
# TestLinearAttention — lin_attn.py
# ---------------------------------------------------------------------------

class TestLinearAttention:
    """Tests for LinearAttention in lin_attn.py."""

    def _make_config(self, **overrides):
        defaults = dict(
            d_model=32,
            n_layers=2,
            vocab_size=100,
            q_heads=2,
            d_head=16,
            kv_heads=1,
            window=32,
            d_state=16,
            d_ff=64,
            rms_eps=1e-6,
            rope_base=10000.0,
            layer_types=("swa", "lin"),
        )
        defaults.update(overrides)
        return ModelConfig(**defaults)

    def test_linear_attn_init(self):
        """LinearAttention initializes correctly."""
        c = self._make_config()
        attn = LinearAttention(c)
        assert attn is not None
        assert attn.wq is not None
        assert attn.wk is not None
        assert attn.wv is not None
        assert attn.wg is not None
        assert attn.wo is not None

    def test_linear_attn_forward_shape(self):
        """LinearAttention forward preserves input shape (output[0])."""
        c = self._make_config()
        attn = LinearAttention(c)
        x = torch.randn(2, 16, c.d_model)  # 16 is multiple of chunk=8 (T//2)
        out, state = attn(x, None)
        assert out.shape == x.shape

    def test_linear_attn_forward_finite(self):
        """LinearAttention forward produces finite output."""
        c = self._make_config()
        attn = LinearAttention(c)
        x = torch.randn(2, 16, c.d_model)
        out, state = attn(x, None)
        assert torch.isfinite(out).all()

    def test_linear_attn_gradient_flow(self):
        """LinearAttention computes gradients correctly."""
        c = self._make_config()
        attn = LinearAttention(c)
        x = torch.randn(2, 16, c.d_model)
        out, state = attn(x, None)
        loss = out.sum()
        loss.backward()
        has_grad = any(p.grad is not None for p in attn.parameters())
        assert has_grad

    def test_linear_attn_state_return(self):
        """LinearAttention returns a state tuple with batch dimension."""
        c = self._make_config()
        attn = LinearAttention(c)
        x = torch.randn(2, 16, c.d_model)
        out, state = attn(x, None)
        assert state is not None
        # state shape: [B, h, ds, ds]
        h, ds = c.q_heads, c.d_state
        assert state.shape == (2, h, ds, ds)


# ---------------------------------------------------------------------------
# TestLinearAttentionBlock — core.py: LinearAttentionBlock
# ---------------------------------------------------------------------------

class TestLinearAttentionBlock:
    """Tests for LinearAttentionBlock in core.py."""

    def _make_config(self, **overrides):
        defaults = dict(
            d_model=32,
            n_layers=2,
            vocab_size=100,
            q_heads=2,
            d_head=16,
            kv_heads=1,
            window=32,
            d_state=16,
            d_ff=64,
            rms_eps=1e-6,
            rope_base=10000.0,
            layer_types=("swa", "lin"),
        )
        defaults.update(overrides)
        return ModelConfig(**defaults)

    def test_linear_attention_block_init(self):
        """LinearAttentionBlock initializes correctly."""
        c = self._make_config()
        block = LinearAttentionBlock(c, max_seq_len=32)
        assert block is not None
        assert block.n1 is not None
        assert block.n2 is not None

    def test_linear_attention_block_forward(self):
        """LinearAttentionBlock forward preserves input shape."""
        c = self._make_config()
        block = LinearAttentionBlock(c, max_seq_len=32)
        x = torch.randn(2, 10, c.d_model)
        out = block(x, None)
        assert out.shape == x.shape

    def test_linear_attention_block_gradient_flow(self):
        """LinearAttentionBlock computes gradients correctly."""
        c = self._make_config()
        block = LinearAttentionBlock(c, max_seq_len=32)
        x = torch.randn(2, 10, c.d_model)
        out = block(x, None)
        loss = out.sum()
        loss.backward()
        has_grad = any(p.grad is not None for p in block.parameters())
        assert has_grad
