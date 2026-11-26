"""Tests for context window extension features: YaRN, NoPE, NTK-by-parts.

Covers:
- rope.py: rope_with_ntk(), rope_with_ntk_by_parts()
- swa.py: yarn_temp, yarn_factor, yarn_mode routing, extension_mode, SDPA scale
- codi_model.py: nope_layers wiring, backward compat, mixed blocks
- composition_model.py: same as codi
- simcot_model.py: same as codi
- nope_attention.py: unit tests (currently only benchmark timing)
- config.py: yarn_mode, yarn_factor, yarn_temp, nope_layers, extension_mode fields, roundtrip
- cli.py: --yarn-mode, --yarn-factor, --yarn-temp, --nope-layers, --extension-mode args

Run:
    tinylab/.venv/bin/python -m pytest tinylab/tests/test_context_window_extensions.py -v --tb=short
"""

from __future__ import annotations

import pytest
import torch
import torch.nn.functional as F

from tinylab.config import ModelConfig
from tinylab.model.rope import rope, rope_with_ntk, rope_with_ntk_by_parts
from tinylab.model.swa import SlidingWindowAttention, swa_mask
from tinylab.model.codi_model import CodiModel
from tinylab.model.composition_model import CompositionModel
from tinylab.model.simcot_model import SimCoTModel
from tinylab.model.nope_attention import NoPEAttention


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------


def _make_config(**overrides):
    """Build a small ModelConfig with overrides."""
    defaults = dict(
        d_model=32,
        n_layers=2,
        vocab_size=100,
        q_heads=2,
        d_head=16,
        kv_heads=1,
        window=32,
        d_ff=64,
        rms_eps=1e-6,
        rope_base=10000.0,
        layer_types=("swa", "swa"),
    )
    defaults.update(overrides)
    return ModelConfig(**defaults)


# ---------------------------------------------------------------------------
# TestNTKRoPE — rope.py: rope_with_ntk and rope_with_ntk_by_parts
# ---------------------------------------------------------------------------


class TestNTKRoPE:
    """Tests for NTK and NTK-by-parts RoPE functions."""

    def test_rope_with_ntk_output_shape(self):
        """rope_with_ntk returns tensor of same shape as input."""
        B, T, d = 1, 16, 32
        x = torch.randn(B, T, d)
        pos = torch.arange(T)
        out = rope_with_ntk(x, pos, base=10000.0, ntk_factor=2.0)
        assert out.shape == x.shape

    def test_rope_with_ntk_nonlinear(self):
        """rope_with_ntk with ntk_factor > 1 changes output vs base rope."""
        d = 32
        x = torch.randn(1, 1, d)
        pos = torch.tensor([10])
        out_ntk = rope_with_ntk(x, pos, base=10000.0, ntk_factor=2.0)
        out_base = rope(x, pos)
        assert not torch.allclose(out_ntk, out_base, atol=1e-5)

    def test_rope_with_ntk_by_parts_output_shape(self):
        """rope_with_ntk_by_parts returns tensor of same shape as input."""
        B, T, d = 1, 16, 32
        x = torch.randn(B, T, d)
        pos = torch.arange(T)
        out = rope_with_ntk_by_parts(x, pos, base=10000.0, ntk_factor=2.0)
        assert out.shape == x.shape

    def test_rope_with_ntk_by_parts_nonlinear(self):
        """rope_with_ntk_by_parts with ntk_factor > 1 changes output vs base rope."""
        d = 32
        x = torch.randn(1, 1, d)
        pos = torch.tensor([10])
        out_ntk = rope_with_ntk_by_parts(x, pos, base=10000.0, ntk_factor=2.0)
        out_base = rope(x, pos)
        assert not torch.allclose(out_ntk, out_base, atol=1e-5)

    def test_rope_with_ntk_by_parts_identity(self):
        """rope_with_ntk_by_parts with ntk_factor=1.0 equals rope()."""
        d = 32
        x = torch.randn(1, 8, d)
        pos = torch.arange(8)
        out_ntk1 = rope_with_ntk_by_parts(x, pos, base=10000.0, ntk_factor=1.0)
        out_base = rope(x, pos)
        assert torch.allclose(out_ntk1, out_base, atol=1e-5)

    def test_rope_with_ntk_by_parts_gradient_flow(self):
        """rope_with_ntk_by_parts backward pass works."""
        B, T, d = 1, 16, 32
        x = torch.randn(B, T, d, requires_grad=True)
        pos = torch.arange(T)
        out = rope_with_ntk_by_parts(x, pos, base=10000.0, ntk_factor=2.0)
        loss = out.sum()
        loss.backward()
        assert x.grad is not None
        assert torch.isfinite(x.grad).all()


# ---------------------------------------------------------------------------
# TestYaRNSWA — swa.py: yarn_temp, yarn_factor, yarn_mode routing
# ---------------------------------------------------------------------------


class TestYaRNSWA:
    """Tests for YaRN features in SlidingWindowAttention."""

    def test_swa_yarn_temp_forward(self):
        """SWA forward works with yarn_temp set."""
        c = _make_config(window=8, yarn_temp=0.815)
        attn = SlidingWindowAttention(c)
        x = torch.randn(2, 8, c.d_model)
        mask = swa_mask(c)
        out = attn(x, mask)
        assert out.shape == x.shape
        assert torch.isfinite(out).all()

    def test_swa_yarn_temp_gradient_flow(self):
        """SWA backward works with yarn_temp set."""
        c = _make_config(window=8, yarn_temp=0.815)
        attn = SlidingWindowAttention(c)
        x = torch.randn(2, 8, c.d_model)
        mask = swa_mask(c)
        out = attn(x, mask)
        loss = out.sum()
        loss.backward()
        has_grad = any(p.grad is not None for p in attn.parameters())
        assert has_grad

    def test_swa_yarn_factor_forward(self):
        """SWA forward works with yarn_factor set."""
        c = _make_config(window=8, yarn_factor=2.0)
        attn = SlidingWindowAttention(c)
        x = torch.randn(2, 16, c.d_model)  # seq > window for chunking
        mask = swa_mask(c)
        out = attn(x, mask)
        assert out.shape == x.shape
        assert torch.isfinite(out).all()

    def test_swa_yarn_factor_gradient_flow(self):
        """SWA backward works with yarn_factor set."""
        c = _make_config(window=8, yarn_factor=2.0)
        attn = SlidingWindowAttention(c)
        x = torch.randn(2, 16, c.d_model)
        mask = swa_mask(c)
        out = attn(x, mask)
        loss = out.sum()
        loss.backward()
        has_grad = any(p.grad is not None for p in attn.parameters())
        assert has_grad

    def test_swa_yarn_mode_ntk(self):
        """SWA with yarn_mode='ntk' routes to rope_with_ntk."""
        c = _make_config(window=8, yarn_factor=2.0, yarn_mode="ntk")
        attn = SlidingWindowAttention(c)
        x = torch.randn(2, 8, c.d_model)
        mask = swa_mask(c)
        out = attn(x, mask)
        assert out.shape == x.shape
        assert torch.isfinite(out).all()

    def test_swa_yarn_mode_ntk_by_parts(self):
        """SWA with yarn_mode='ntk_by_parts' routes to rope_with_ntk_by_parts."""
        c = _make_config(window=8, yarn_factor=2.0, yarn_mode="ntk_by_parts")
        attn = SlidingWindowAttention(c)
        x = torch.randn(2, 8, c.d_model)
        mask = swa_mask(c)
        out = attn(x, mask)
        assert out.shape == x.shape
        assert torch.isfinite(out).all()

    def test_swa_yarn_temp_affects_scale(self):
        """Different yarn_temp values produce different outputs."""
        c1 = _make_config(window=8, yarn_temp=0.5)
        c2 = _make_config(window=8, yarn_temp=1.0)
        attn1 = SlidingWindowAttention(c1)
        attn2 = SlidingWindowAttention(c2)
        x = torch.randn(2, 8, c1.d_model)
        mask = swa_mask(c1)
        # Share weights
        attn2.load_state_dict(attn1.state_dict())
        out1 = attn1(x, mask)
        out2 = attn2(x, mask)
        assert not torch.allclose(out1, out2, atol=1e-4), (
            f"yarn_temp should affect output; max diff = {(out1 - out2).abs().max():.6f}"
        )


# ---------------------------------------------------------------------------
# TestCodiNoPE — codi_model.py: nope_layers wiring
# ---------------------------------------------------------------------------


class TestCodiNoPE:
    """Tests for NoPE wiring in CodiModel."""

    def test_codi_nope_layers_zero(self):
        """CodiModel with nope_layers=0 builds all SWA blocks."""
        c = _make_config(n_layers=3, nope_layers=0)
        model = CodiModel(c, n_layers=3, latent_tokens=2)
        for i, blk in enumerate(model.encoder_blocks):
            assert blk.kind == "swa", f"encoder block {i} should be swa, got {blk.kind}"
        for i, blk in enumerate(model.decoder_blocks):
            assert blk.kind == "swa", f"decoder block {i} should be swa, got {blk.kind}"

    def test_codi_nope_layers_one(self):
        """CodiModel with nope_layers=1 has first block as NoPE."""
        c = _make_config(n_layers=3, nope_layers=1)
        model = CodiModel(c, n_layers=3, latent_tokens=2)
        assert model.encoder_blocks[0].kind == "nope"
        assert model.decoder_blocks[0].kind == "nope"

    def test_codi_nope_layers_mixed_sequence(self):
        """CodiModel with nope_layers=2 has correct [nope, nope, swa] sequence."""
        c = _make_config(n_layers=4, nope_layers=2)
        model = CodiModel(c, n_layers=4, latent_tokens=2)
        enc_kinds = [b.kind for b in model.encoder_blocks]
        dec_kinds = [b.kind for b in model.decoder_blocks]
        assert enc_kinds == ["nope", "nope", "swa", "swa"]
        assert dec_kinds == ["nope", "nope", "swa", "swa"]

    def test_codi_nope_forward(self):
        """CodiModel with NoPE blocks forward pass works."""
        c = _make_config(n_layers=3, nope_layers=1)
        model = CodiModel(c, n_layers=3, latent_tokens=2)
        x = torch.randint(0, 100, (2, 8))
        tgt = torch.randint(0, 100, (2, 9))
        loss = model.full_loss(x, tgt, None)
        assert loss.dim() == 0
        assert torch.isfinite(loss)

    def test_codi_nope_gradient_flow(self):
        """CodiModel with NoPE blocks backward pass works."""
        c = _make_config(n_layers=3, nope_layers=1)
        model = CodiModel(c, n_layers=3, latent_tokens=2)
        x = torch.randint(0, 100, (2, 8))
        tgt = torch.randint(0, 100, (2, 9))
        loss = model.full_loss(x, tgt, None)
        loss.backward()
        has_grad = any(p.grad is not None for p in model.parameters())
        assert has_grad

    def test_codi_nope_loss_finite(self):
        """CodiModel loss is finite and positive."""
        c = _make_config(n_layers=3, nope_layers=1)
        model = CodiModel(c, n_layers=3, latent_tokens=2)
        x = torch.randint(0, 100, (2, 8))
        tgt = torch.randint(0, 100, (2, 9))
        loss = model.full_loss(x, tgt, None)
        assert torch.isfinite(loss)
        assert loss > 0


# ---------------------------------------------------------------------------
# TestCompositionNoPE — composition_model.py: nope_layers wiring
# ---------------------------------------------------------------------------


class TestCompositionNoPE:
    """Tests for NoPE wiring in CompositionModel."""

    def test_composition_nope_layers_zero(self):
        """CompositionModel with nope_layers=0 builds all SWA blocks."""
        c = _make_config(n_layers=3, nope_layers=0, layer_types=("swa", "swa", "swa"))
        model = CompositionModel(c, n_rounds=2, n_experts=2, n_shared=1)
        for i, blk in enumerate(model.blocks):
            assert blk.kind == "swa", f"block {i} should be swa, got {blk.kind}"

    def test_composition_nope_layers_one(self):
        """CompositionModel with nope_layers=1 has first block as NoPE."""
        c = _make_config(n_layers=3, nope_layers=1, layer_types=("swa", "swa", "swa"))
        model = CompositionModel(c, n_rounds=2, n_experts=2, n_shared=1)
        assert model.blocks[0].kind == "nope"

    def test_composition_nope_layers_mixed_sequence(self):
        """CompositionModel with nope_layers=2: only layer 0 is NoPE (per model design)."""
        c = _make_config(n_layers=4, nope_layers=2, layer_types=("swa", "swa", "swa", "swa"))
        model = CompositionModel(c, n_rounds=2, n_experts=2, n_shared=1)
        kinds = [b.kind for b in model.blocks]
        # CompositionModel only allows nope_layers on layer 0 (anchor)
        assert kinds == ["nope", "swa", "swa", "swa"]

    def test_composition_nope_forward(self):
        """CompositionModel with NoPE blocks forward pass works."""
        c = _make_config(n_layers=3, nope_layers=1, layer_types=("swa", "swa", "swa"))
        model = CompositionModel(c, n_rounds=2, n_experts=2, n_shared=1)
        x = torch.randint(0, 100, (2, 8))
        tgt = torch.randint(0, 100, (2, 9))
        loss = model.full_loss(x, tgt, None)
        assert loss.dim() == 0
        assert torch.isfinite(loss)

    def test_composition_nope_gradient_flow(self):
        """CompositionModel with NoPE blocks backward pass works."""
        c = _make_config(n_layers=3, nope_layers=1, layer_types=("swa", "swa", "swa"))
        model = CompositionModel(c, n_rounds=2, n_experts=2, n_shared=1)
        x = torch.randint(0, 100, (2, 8))
        tgt = torch.randint(0, 100, (2, 9))
        loss = model.full_loss(x, tgt, None)
        loss.backward()
        has_grad = any(p.grad is not None for p in model.parameters())
        assert has_grad

    def test_composition_nope_loss_finite(self):
        """CompositionModel loss is finite and positive."""
        c = _make_config(n_layers=3, nope_layers=1, layer_types=("swa", "swa", "swa"))
        model = CompositionModel(c, n_rounds=2, n_experts=2, n_shared=1)
        x = torch.randint(0, 100, (2, 8))
        tgt = torch.randint(0, 100, (2, 9))
        loss = model.full_loss(x, tgt, None)
        assert torch.isfinite(loss)
        assert loss > 0


# ---------------------------------------------------------------------------
# TestSimCoTNoPE — simcot_model.py: nope_layers wiring
# ---------------------------------------------------------------------------


class TestSimCoTNoPE:
    """Tests for NoPE wiring in SimCoTModel."""

    def test_simcot_nope_layers_zero(self):
        """SimCoTModel with nope_layers=0 builds all SWA blocks."""
        c = _make_config(n_layers=3, nope_layers=0)
        model = SimCoTModel(c, n_layers=3, d_mem=c.d_model)
        for i, blk in enumerate(model.encoder_blocks):
            assert blk.kind == "swa", f"encoder block {i} should be swa, got {blk.kind}"
        for i, blk in enumerate(model.decoder_blocks):
            assert blk.kind == "swa", f"decoder block {i} should be swa, got {blk.kind}"

    def test_simcot_nope_layers_one(self):
        """SimCoTModel with nope_layers=1 has first block as NoPE."""
        c = _make_config(n_layers=3, nope_layers=1)
        model = SimCoTModel(c, n_layers=3, d_mem=c.d_model)
        assert model.encoder_blocks[0].kind == "nope"
        assert model.decoder_blocks[0].kind == "nope"

    def test_simcot_nope_layers_mixed_sequence(self):
        """SimCoTModel with nope_layers=2 has correct [nope, nope, swa] sequence."""
        c = _make_config(n_layers=4, nope_layers=2)
        model = SimCoTModel(c, n_layers=4, d_mem=c.d_model)
        enc_kinds = [b.kind for b in model.encoder_blocks]
        dec_kinds = [b.kind for b in model.decoder_blocks]
        assert enc_kinds == ["nope", "nope", "swa", "swa"]
        assert dec_kinds == ["nope", "nope", "swa", "swa"]

    def test_simcot_nope_forward(self):
        """SimCoTModel with NoPE blocks forward pass works."""
        c = _make_config(n_layers=3, nope_layers=1)
        model = SimCoTModel(c, n_layers=3, d_mem=c.d_model)
        x = torch.randint(0, 100, (2, 8))
        tgt = torch.randint(0, 100, (2, 9))
        loss = model.full_loss(x, tgt, None)
        assert loss.dim() == 0
        assert torch.isfinite(loss)

    def test_simcot_nope_gradient_flow(self):
        """SimCoTModel with NoPE blocks backward pass works."""
        c = _make_config(n_layers=3, nope_layers=1)
        model = SimCoTModel(c, n_layers=3, d_mem=c.d_model)
        x = torch.randint(0, 100, (2, 8))
        tgt = torch.randint(0, 100, (2, 9))
        loss = model.full_loss(x, tgt, None)
        loss.backward()
        has_grad = any(p.grad is not None for p in model.parameters())
        assert has_grad

    def test_simcot_nope_loss_finite(self):
        """SimCoTModel loss is finite and positive."""
        c = _make_config(n_layers=3, nope_layers=1)
        model = SimCoTModel(c, n_layers=3, d_mem=c.d_model)
        x = torch.randint(0, 100, (2, 8))
        tgt = torch.randint(0, 100, (2, 9))
        loss = model.full_loss(x, tgt, None)
        assert torch.isfinite(loss)
        assert loss > 0


# ---------------------------------------------------------------------------
# TestNoPEAttention — nope_attention.py: unit tests (was only benchmark timing)
# ---------------------------------------------------------------------------


class TestNoPEAttention:
    """Tests for NoPEAttention class."""

    def test_nope_attn_init(self):
        """NoPEAttention initializes with correct attributes."""
        c = _make_config()
        nope = NoPEAttention(c)
        assert nope.wq is not None
        assert nope.wk is not None
        assert nope.wv is not None
        assert nope.wo is not None
        assert nope.log_a == 362.0  # default

    def test_nope_attn_init_custom_log_a(self):
        """NoPEAttention accepts custom log_a."""
        c = _make_config()
        nope = NoPEAttention(c, log_a=100.0)
        assert nope.log_a == 100.0

    def test_nope_attn_forward_shape(self):
        """NoPEAttention forward preserves input shape."""
        c = _make_config()
        nope = NoPEAttention(c)
        x = torch.randn(2, 16, c.d_model)
        out = nope(x)
        assert out.shape == x.shape

    def test_nope_attn_forward_finite(self):
        """NoPEAttention forward produces finite output."""
        c = _make_config()
        nope = NoPEAttention(c)
        x = torch.randn(2, 16, c.d_model)
        out = nope(x)
        assert torch.isfinite(out).all()

    def test_nope_attn_gradient_flow(self):
        """NoPEAttention backward pass works."""
        c = _make_config()
        nope = NoPEAttention(c)
        x = torch.randn(2, 16, c.d_model)
        out = nope(x)
        loss = out.sum()
        loss.backward()
        has_grad = any(p.grad is not None for p in nope.parameters())
        assert has_grad

    def test_nope_attn_log_a_stored(self):
        """NoPEAttention stores log_a correctly for inference-time use."""
        c = _make_config()
        nope = NoPEAttention(c, log_a=42.0)
        assert nope.log_a == 42.0
        # log_a is used during inference extrapolation (not training forward)
        # so we verify it is stored and accessible, not that it changes training output.


# ---------------------------------------------------------------------------
# TestConfigFields — config.py: yarn_mode, yarn_factor, yarn_temp, nope_layers
# ---------------------------------------------------------------------------


class TestConfigFields:
    """Tests for ModelConfig context extension fields."""

    def test_config_yarn_mode_default(self):
        """ModelConfig yarn_mode defaults to 'ntk'."""
        c = _make_config()
        assert c.yarn_mode == "ntk"

    def test_config_yarn_mode_ntk_by_parts(self):
        """ModelConfig accepts yarn_mode='ntk_by_parts'."""
        c = _make_config(yarn_mode="ntk_by_parts")
        assert c.yarn_mode == "ntk_by_parts"

    def test_config_yarn_factor(self):
        """ModelConfig accepts yarn_factor."""
        c = _make_config(yarn_factor=2.0)
        assert c.yarn_factor == 2.0

    def test_config_yarn_temp(self):
        """ModelConfig accepts yarn_temp."""
        c = _make_config(yarn_temp=0.815)
        assert c.yarn_temp == 0.815

    def test_config_nope_layers(self):
        """ModelConfig accepts nope_layers."""
        c = _make_config(nope_layers=2)
        assert c.nope_layers == 2

    def test_config_nope_pattern(self):
        """ModelConfig accepts nope_pattern."""
        c = _make_config(nope_pattern="swan")
        assert c.nope_pattern == "swan"

    def test_config_roundtrip(self):
        """ModelConfig to_dict → from_dict preserves all fields."""
        c = _make_config(
            yarn_mode="ntk_by_parts",
            yarn_factor=2.0,
            yarn_temp=0.815,
            nope_layers=3,
            nope_pattern="swan",
            nope_log_a=100.0,
        )
        d = c.to_dict()
        c2 = ModelConfig.from_dict(d)
        assert c2.yarn_mode == c.yarn_mode
        assert c2.yarn_factor == c.yarn_factor
        assert c2.yarn_temp == c.yarn_temp
        assert c2.nope_layers == c.nope_layers
        assert c2.nope_pattern == c.nope_pattern
        assert c2.nope_log_a == c.nope_log_a


# ---------------------------------------------------------------------------
# TestCLIArgs — cli.py: --yarn-mode, --yarn-factor, --yarn-temp, --nope-layers
# ---------------------------------------------------------------------------


class TestCLIArgs:
    """Tests for CLI argument parsing of context extension flags."""

    def test_cli_yarn_mode_arg(self):
        """--yarn-mode argument is accepted."""
        from tinylab.train.cli import parse_args

        import sys
        old_argv = sys.argv
        try:
            sys.argv = ["train", "--yarn-mode", "ntk_by_parts"]
            args = parse_args()
            assert args.yarn_mode == "ntk_by_parts"
        finally:
            sys.argv = old_argv

    def test_cli_yarn_factor_arg(self):
        """--yarn-factor argument is accepted."""
        from tinylab.train.cli import parse_args

        import sys
        old_argv = sys.argv
        try:
            sys.argv = ["train", "--yarn-factor", "2.0"]
            args = parse_args()
            assert args.yarn_factor == 2.0
        finally:
            sys.argv = old_argv

    def test_cli_yarn_temp_arg(self):
        """--yarn-temp argument is accepted."""
        from tinylab.train.cli import parse_args

        import sys
        old_argv = sys.argv
        try:
            sys.argv = ["train", "--yarn-temp", "0.815"]
            args = parse_args()
            assert args.yarn_temp == 0.815
        finally:
            sys.argv = old_argv

    def test_cli_nope_layers_arg(self):
        """--nope-layers argument is accepted."""
        from tinylab.train.cli import parse_args

        import sys
        old_argv = sys.argv
        try:
            sys.argv = ["train", "--nope-layers", "0,2"]
            args = parse_args()
            assert args.nope_layers == "0,2"
        finally:
            sys.argv = old_argv


# ---------------------------------------------------------------------------
# TestExtensionMode — extension_mode field and YaRN routing
# ---------------------------------------------------------------------------


class TestExtensionMode:
    """Tests for extension_mode config field and YaRN routing."""

    def test_extension_mode_default(self):
        """ModelConfig extension_mode defaults to 'auto'."""
        c = _make_config()
        assert c.extension_mode == "auto"

    def test_extension_mode_training(self):
        """ModelConfig accepts extension_mode='training'."""
        c = _make_config(extension_mode="training")
        assert c.extension_mode == "training"

    def test_extension_mode_inference(self):
        """ModelConfig accepts extension_mode='inference'."""
        c = _make_config(extension_mode="inference")
        assert c.extension_mode == "inference"

    def test_extension_mode_both(self):
        """ModelConfig accepts extension_mode='both'."""
        c = _make_config(extension_mode="both")
        assert c.extension_mode == "both"

    def test_extension_mode_invalid(self):
        """ModelConfig rejects unknown extension_mode values."""
        import pytest
        with pytest.raises(ValueError, match="unknown extension_mode"):
            _make_config(extension_mode="invalid")

    def test_extension_mode_to_dict(self):
        """ModelConfig.to_dict includes extension_mode."""
        c = _make_config(extension_mode="training")
        d = c.to_dict()
        assert d["extension_mode"] == "training"

    def test_extension_mode_from_dict_roundtrip(self):
        """ModelConfig.from_dict → to_dict roundtrip preserves extension_mode."""
        c = _make_config(extension_mode="both")
        d = c.to_dict()
        c2 = ModelConfig.from_dict(d)
        assert c2.extension_mode == "both"

    def test_extension_mode_training_applies_yarn(self):
        """extension_mode='training' activates YaRN in training context."""
        from tinylab.model.swa import _should_apply_yarn

        c = _make_config(extension_mode="training")
        assert _should_apply_yarn(c, in_grad_context=True) is True

    def test_extension_mode_training_no_yarn_outside_grad(self):
        """extension_mode='training' does NOT activate YaRN outside grad context."""
        from tinylab.model.swa import _should_apply_yarn

        c = _make_config(extension_mode="training")
        assert _should_apply_yarn(c, in_grad_context=False) is False

    def test_extension_mode_inference_no_yarn_in_grad(self):
        """extension_mode='inference' does NOT activate YaRN in training context."""
        from tinylab.model.swa import _should_apply_yarn

        c = _make_config(extension_mode="inference")
        assert _should_apply_yarn(c, in_grad_context=True) is False

    def test_extension_mode_inference_applies_yarn_outside_grad(self):
        """extension_mode='inference' activates YaRN outside grad context."""
        from tinylab.model.swa import _should_apply_yarn

        c = _make_config(extension_mode="inference")
        assert _should_apply_yarn(c, in_grad_context=False) is True

    def test_extension_mode_both_always_applies(self):
        """extension_mode='both' activates YaRN in all contexts."""
        from tinylab.model.swa import _should_apply_yarn

        c = _make_config(extension_mode="both")
        assert _should_apply_yarn(c, in_grad_context=True) is True
        assert _should_apply_yarn(c, in_grad_context=False) is True

    def test_extension_mode_auto_no_factor(self):
        """extension_mode='auto' with no yarn_factor does NOT apply YaRN."""
        from tinylab.model.swa import _should_apply_yarn

        c = _make_config(extension_mode="auto")
        assert _should_apply_yarn(c, in_grad_context=True) is False

    def test_extension_mode_auto_with_factor(self):
        """extension_mode='auto' with yarn_factor applies YaRN (backward compat)."""
        from tinylab.model.swa import _should_apply_yarn

        c = _make_config(extension_mode="auto", yarn_factor=2.0)
        assert _should_apply_yarn(c, in_grad_context=True) is True

    def test_extension_mode_training_model_forward(self):
        """extension_mode='training' allows full forward/backward pass."""
        c = _make_config(extension_mode="training", window=8)
        from tinylab.model.core import Model
        model = Model(c)
        x = torch.randint(0, c.vocab_size, (1, 32))
        loss = model.compiled_loss(x, x, None)
        loss.backward()
        assert torch.isfinite(loss)
        has_grad = any(p.grad is not None for p in model.parameters())
        assert has_grad

    def test_extension_mode_both_model_forward(self):
        """extension_mode='both' allows full forward/backward pass."""
        c = _make_config(extension_mode="both", window=8)
        from tinylab.model.core import Model
        model = Model(c)
        x = torch.randint(0, c.vocab_size, (1, 32))
        loss = model.compiled_loss(x, x, None)
        loss.backward()
        assert torch.isfinite(loss)
        has_grad = any(p.grad is not None for p in model.parameters())
        assert has_grad

    def test_cli_extension_mode_arg(self):
        """--extension-mode argument is accepted."""
        from tinylab.train.cli import parse_args

        import sys
        old_argv = sys.argv
        try:
            sys.argv = ["train", "--extension-mode", "training"]
            args = parse_args()
            assert args.extension_mode == "training"
        finally:
            sys.argv = old_argv

    def test_cli_extension_mode_invalid(self):
        """--extension-mode rejects invalid values."""
        from tinylab.train.cli import parse_args

        import sys
        old_argv = sys.argv
        try:
            sys.argv = ["train", "--extension-mode", "invalid"]
            with pytest.raises(SystemExit):
                parse_args()
        finally:
            sys.argv = old_argv


# ---------------------------------------------------------------------------
# TestLoGoYaRN — logo_attention.py: YaRN RoPE support
# ---------------------------------------------------------------------------


class TestLoGoYaRN:
    """Tests for YaRN RoPE support in LoGoAttention."""

    def test_logo_no_yarn_without_config(self):
        """LoGoAttention without config uses plain RoPE."""
        from tinylab.model.logo_attention import LoGoAttention
        att = LoGoAttention(d_model=128, q_heads=2, d_head=32, kv_heads=1, window=64, pool_ratio=4)
        x = torch.randn(1, 64, 128)
        mask = torch.ones(1, 1, 64, 64)
        out = att(x, mask)
        assert out.shape == x.shape
        assert torch.isfinite(out).all()

    def test_logo_yarn_no_config(self):
        """LoGoAttention without config ignores yarn_factor (plain RoPE)."""
        from tinylab.model.logo_attention import LoGoAttention
        att = LoGoAttention(d_model=128, q_heads=2, d_head=32, kv_heads=1, window=64, pool_ratio=4)
        x = torch.randn(1, 64, 128)
        mask = torch.ones(1, 1, 64, 64)
        out = att(x, mask)
        assert out.shape == x.shape
        assert torch.isfinite(out).all()

    def test_logo_yarn_training(self):
        """LoGoAttention applies YaRN when extension_mode='training' and in_grad."""
        from tinylab.model.logo_attention import LoGoAttention
        c = _make_config(
            d_model=128, n_layers=2, vocab_size=256, q_heads=2, d_head=32,
            kv_heads=1, window=64, rms_eps=1e-5, logit_bias="none",
            layer_types=["swa", "swa"], logo=True, logo_pool_ratio=4,
            extension_mode="training", yarn_factor=2.0, yarn_mode="ntk",
        )
        att = LoGoAttention(c.d_model, c.q_heads, c.d_head, c.kv_heads,
                            window=c.window, pool_ratio=c.logo_pool_ratio, c=c)
        x = torch.randn(1, 64, c.d_model)
        mask = torch.ones(1, 1, 64, 64)
        out = att(x, mask)
        assert out.shape == x.shape
        assert torch.isfinite(out).all()

    def test_logo_yarn_training_gradient_flow(self):
        """LoGoAttention backward works with YaRN in training context."""
        from tinylab.model.logo_attention import LoGoAttention
        c = _make_config(
            d_model=128, n_layers=2, vocab_size=256, q_heads=2, d_head=32,
            kv_heads=1, window=64, rms_eps=1e-5, logit_bias="none",
            layer_types=["swa", "swa"], logo=True, logo_pool_ratio=4,
            extension_mode="training", yarn_factor=2.0, yarn_mode="ntk",
        )
        att = LoGoAttention(c.d_model, c.q_heads, c.d_head, c.kv_heads,
                            window=c.window, pool_ratio=c.logo_pool_ratio, c=c)
        x = torch.randn(1, 64, c.d_model, requires_grad=True)
        mask = torch.ones(1, 1, 64, 64)
        out = att(x, mask)
        loss = out.sum()
        loss.backward()
        assert x.grad is not None
        assert torch.isfinite(x.grad).all()

    def test_logo_yarn_ntk_by_parts(self):
        """LoGoAttention with yarn_mode='ntk_by_parts' works."""
        from tinylab.model.logo_attention import LoGoAttention
        c = _make_config(
            d_model=128, n_layers=2, vocab_size=256, q_heads=2, d_head=32,
            kv_heads=1, window=64, rms_eps=1e-5, logit_bias="none",
            layer_types=["swa", "swa"], logo=True, logo_pool_ratio=4,
            extension_mode="training", yarn_factor=2.0, yarn_mode="ntk_by_parts",
        )
        att = LoGoAttention(c.d_model, c.q_heads, c.d_head, c.kv_heads,
                            window=c.window, pool_ratio=c.logo_pool_ratio, c=c)
        x = torch.randn(1, 64, c.d_model)
        mask = torch.ones(1, 1, 64, 64)
        out = att(x, mask)
        assert out.shape == x.shape
        assert torch.isfinite(out).all()

    def test_logo_yarn_gradient_flow_ntk_by_parts(self):
        """LoGoAttention backward works with yarn_mode='ntk_by_parts'."""
        from tinylab.model.logo_attention import LoGoAttention
        c = _make_config(
            d_model=128, n_layers=2, vocab_size=256, q_heads=2, d_head=32,
            kv_heads=1, window=64, rms_eps=1e-5, logit_bias="none",
            layer_types=["swa", "swa"], logo=True, logo_pool_ratio=4,
            extension_mode="training", yarn_factor=2.0, yarn_mode="ntk_by_parts",
        )
        att = LoGoAttention(c.d_model, c.q_heads, c.d_head, c.kv_heads,
                            window=c.window, pool_ratio=c.logo_pool_ratio, c=c)
        x = torch.randn(1, 64, c.d_model, requires_grad=True)
        mask = torch.ones(1, 1, 64, 64)
        out = att(x, mask)
        loss = out.sum()
        loss.backward()
        assert x.grad is not None
        assert torch.isfinite(x.grad).all()

    def test_logo_yarn_both_mode(self):
        """LoGoAttention applies YaRN in both training and inference with mode='both'."""
        from tinylab.model.logo_attention import LoGoAttention
        c = _make_config(
            d_model=128, n_layers=2, vocab_size=256, q_heads=2, d_head=32,
            kv_heads=1, window=64, rms_eps=1e-5, logit_bias="none",
            layer_types=["swa", "swa"], logo=True, logo_pool_ratio=4,
            extension_mode="both", yarn_factor=2.0,
        )
        att = LoGoAttention(c.d_model, c.q_heads, c.d_head, c.kv_heads,
                            window=c.window, pool_ratio=c.logo_pool_ratio, c=c)
        x = torch.randn(1, 64, c.d_model)
        mask = torch.ones(1, 1, 64, 64)
        out = att(x, mask)
        assert out.shape == x.shape
        assert torch.isfinite(out).all()

    def test_logo_yarn_different_factor(self):
        """Different yarn_factor values produce different outputs."""
        from tinylab.model.logo_attention import LoGoAttention
        c1 = _make_config(
            d_model=128, n_layers=2, vocab_size=256, q_heads=2, d_head=32,
            kv_heads=1, window=64, rms_eps=1e-5, logit_bias="none",
            layer_types=["swa", "swa"], logo=True, logo_pool_ratio=4,
            extension_mode="both", yarn_factor=2.0,
        )
        c2 = _make_config(
            d_model=128, n_layers=2, vocab_size=256, q_heads=2, d_head=32,
            kv_heads=1, window=64, rms_eps=1e-5, logit_bias="none",
            layer_types=["swa", "swa"], logo=True, logo_pool_ratio=4,
            extension_mode="both", yarn_factor=4.0,
        )
        att1 = LoGoAttention(c1.d_model, c1.q_heads, c1.d_head, c1.kv_heads,
                             window=c1.window, pool_ratio=c1.logo_pool_ratio, c=c1)
        att2 = LoGoAttention(c2.d_model, c2.q_heads, c2.d_head, c2.kv_heads,
                             window=c2.window, pool_ratio=c2.logo_pool_ratio, c=c2)
        # Share weights
        att2.load_state_dict(att1.state_dict())
        x = torch.randn(1, 64, c1.d_model)
        mask = torch.ones(1, 1, 64, 64)
        out1 = att1(x, mask)
        out2 = att2(x, mask)
        assert not torch.allclose(out1, out2, atol=1e-4), (
            f"yarn_factor should affect output; max diff = {(out1 - out2).abs().max():.6f}"
        )

    def test_logo_block_yarn_forward(self):
        """Block with logo=True and YaRN config forwards correctly."""
        from tinylab.model.core import Block
        c = _make_config(
            d_model=128, n_layers=1, vocab_size=256, q_heads=2, d_head=32,
            kv_heads=1, window=64, rms_eps=1e-5, logit_bias="none",
            layer_types=["swa"], logo=True, logo_pool_ratio=4,
            extension_mode="both", yarn_factor=2.0, yarn_mode="ntk",
        )
        block = Block(c, "swa", logo=True, logo_pool_ratio=4)
        x = torch.randn(1, 64, c.d_model)
        mask = torch.ones(1, 1, 64, 64)
        out = block(x, mask)
        assert out.shape == x.shape
        assert torch.isfinite(out).all()

    def test_logo_block_yarn_gradient_flow(self):
        """Block with logo=True and YaRN backward works."""
        from tinylab.model.core import Block
        c = _make_config(
            d_model=128, n_layers=1, vocab_size=256, q_heads=2, d_head=32,
            kv_heads=1, window=64, rms_eps=1e-5, logit_bias="none",
            layer_types=["swa"], logo=True, logo_pool_ratio=4,
            extension_mode="both", yarn_factor=2.0, yarn_mode="ntk",
        )
        block = Block(c, "swa", logo=True, logo_pool_ratio=4)
        x = torch.randn(1, 64, c.d_model, requires_grad=True)
        mask = torch.ones(1, 1, 64, 64)
        out = block(x, mask)
        loss = out.sum()
        loss.backward()
        assert x.grad is not None
        assert torch.isfinite(x.grad).all()

    def test_composition_model_yarn_forward(self):
        """CompositionModel with logo=True and YaRN forwards correctly."""
        from tinylab.model.composition_model import CompositionModel
        c = _make_config(
            d_model=64, n_layers=3, vocab_size=256, q_heads=2, d_head=16,
            kv_heads=1, window=32, rms_eps=1e-5, logit_bias="none",
            layer_types=["swa", "swa", "swa"], logo=True, logo_pool_ratio=4,
            extension_mode="both", yarn_factor=2.0, yarn_mode="ntk",
        )
        model = CompositionModel(c, n_rounds=2, n_experts=2)
        idx = torch.randint(0, c.vocab_size, (1, 32))
        mask = torch.ones(1, 1, 32, 32)
        h = model.body(idx, mask)
        assert h.shape == (1, 32, c.d_model)
        assert torch.isfinite(h).all()

    def test_composition_model_yarn_loss_backward(self):
        """CompositionModel with logo=True and YaRN loss backward works."""
        from tinylab.model.composition_model import CompositionModel
        c = _make_config(
            d_model=64, n_layers=3, vocab_size=256, q_heads=2, d_head=16,
            kv_heads=1, window=32, rms_eps=1e-5, logit_bias="none",
            layer_types=["swa", "swa", "swa"], logo=True, logo_pool_ratio=4,
            extension_mode="both", yarn_factor=2.0, yarn_mode="ntk",
        )
        model = CompositionModel(c, n_rounds=2, n_experts=2)
        idx = torch.randint(0, c.vocab_size, (1, 32))
        tgt = torch.randint(0, c.vocab_size, (1, 32))
        mask = torch.ones(1, 1, 32, 32)
        loss = model.full_loss(idx, tgt, mask)
        assert torch.isfinite(loss)
        loss.backward()
        has_grad = any(p.grad is not None for p in model.parameters())
        assert has_grad

    def test_composition_model_yarn_loss_finite(self):
        """CompositionModel with logo=True and YaRN loss is finite and positive."""
        from tinylab.model.composition_model import CompositionModel
        c = _make_config(
            d_model=64, n_layers=3, vocab_size=256, q_heads=2, d_head=16,
            kv_heads=1, window=32, rms_eps=1e-5, logit_bias="none",
            layer_types=["swa", "swa", "swa"], logo=True, logo_pool_ratio=4,
            extension_mode="both", yarn_factor=2.0, yarn_mode="ntk",
        )
        model = CompositionModel(c, n_rounds=2, n_experts=2)
        idx = torch.randint(0, c.vocab_size, (1, 32))
        tgt = torch.randint(0, c.vocab_size, (1, 32))
        mask = torch.ones(1, 1, 32, 32)
        loss = model.full_loss(idx, tgt, mask)
        assert torch.isfinite(loss)
        assert loss > 0

    def test_logo_yarn_long_sequence(self):
        """LoGoAttention with YaRN works at longer sequences."""
        from tinylab.model.logo_attention import LoGoAttention
        c = _make_config(
            d_model=128, n_layers=2, vocab_size=256, q_heads=2, d_head=32,
            kv_heads=1, window=64, rms_eps=1e-5, logit_bias="none",
            layer_types=["swa", "swa"], logo=True, logo_pool_ratio=4,
            extension_mode="both", yarn_factor=2.0, yarn_mode="ntk",
        )
        att = LoGoAttention(c.d_model, c.q_heads, c.d_head, c.kv_heads,
                            window=c.window, pool_ratio=c.logo_pool_ratio, c=c)
        x = torch.randn(1, 512, c.d_model)
        mask = torch.ones(1, 1, 512, 512)
        out = att(x, mask)
        assert out.shape == x.shape
        assert torch.isfinite(out).all()
