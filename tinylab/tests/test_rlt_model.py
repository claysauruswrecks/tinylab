"""Tests for RLTModel — Recurrent Looped Transformer.

Verifies encoder, decoder, sliding-window cache, tied readout,
parameter counting, and gradient flow.
"""

from __future__ import annotations

import torch

from tinylab.config import ModelConfig
from tinylab.model.rlt_model import RLTModel

# Small config for fast tests
CFG = ModelConfig(
    d_model=64,
    n_layers=2,
    layer_types=("swa", "swa"),
    vocab_size=256,
    q_heads=2,
    d_head=32,
    kv_heads=1,
    d_ff=128,
    rms_eps=1e-6,
    logit_bias="none",
)


def _make_model(**kwargs) -> RLTModel:
    c = CFG.clone() if hasattr(CFG, "clone") else CFG
    return RLTModel(c, **kwargs)


class TestRLTModel:
    """RLTModel functional tests."""

    def test_init(self):
        """Model initializes without error, correct layer counts."""
        model = RLTModel(CFG, encoder_layers=4, decoder_layers=2, sliding_window=64)
        assert model.encoder_layers == 4
        assert model.decoder_layers == 2
        assert model.sliding_window == 64
        assert len(model.encoder_blocks) == 4
        assert len(model.decoder_blocks) == 2
        assert len(model.decoder_caches) == 2

    def test_encode_shape(self):
        """Encoder output shape [B, d_model]."""
        model = _make_model()
        B, T = 2, 8
        idx = torch.randint(0, CFG.vocab_size, (B, T))
        mask = torch.ones(B, T, dtype=torch.float32)
        h = model.encode(idx, mask)
        assert h.shape == (B, CFG.d_model)

    def test_body_shape(self):
        """Body output shape [B, d_model]."""
        model = _make_model()
        B, T = 2, 8
        idx = torch.randint(0, CFG.vocab_size, (B, T))
        mask = torch.ones(B, T, dtype=torch.float32)
        h = model.body(idx, mask)
        assert h.shape == (B, CFG.d_model)

    def test_loss_shape(self):
        """full_loss returns scalar tensor."""
        model = _make_model()
        B, T = 2, 8
        idx = torch.randint(0, CFG.vocab_size, (B, T))
        tgt = torch.randint(0, CFG.vocab_size, (B, T))
        mask = torch.ones(B, T, dtype=torch.float32)
        loss = model.full_loss(idx, tgt, mask)
        assert loss.shape == ()
        assert torch.isfinite(loss)

    def test_sliding_window_cache_update(self):
        """Cache size grows correctly."""
        model = _make_model(sliding_window=32)
        B, T = 2, 10
        tgt = torch.randint(0, CFG.vocab_size, (B, T))
        mask = torch.ones(B, T, dtype=torch.float32)

        # Reset caches and decode
        for cache in model.decoder_caches:
            cache.reset()

        h = model.decode(tgt, mask, teacher_forcing=True)

        # Each step appends [B, d_model] — T steps → B*T entries
        assert len(model.decoder_caches[0].buffer) == B * T

    def test_sliding_window_cache_capacity(self):
        """Cache caps at W * 4."""
        window = 16
        cap = 4 * window  # 64
        model = _make_model(sliding_window=window)
        B, T = 2, 100  # More steps than capacity
        tgt = torch.randint(0, CFG.vocab_size, (B, T))
        mask = torch.ones(B, T, dtype=torch.float32)

        h = model.decode(tgt, mask, teacher_forcing=True)

        # Cache should be capped at capacity
        assert len(model.decoder_caches[0].buffer) == cap

    def test_tied_logits_shape(self):
        """tied_logits returns [B, vocab]."""
        model = _make_model()
        B, d = 3, CFG.d_model
        hidden = torch.randn(B, d)
        logits = model.tied_logits(hidden)
        assert logits.shape == (B, CFG.vocab_size)

    def test_stored_params(self):
        """Parameter count is positive and matches estimate."""
        model = RLTModel(CFG, encoder_layers=3, decoder_layers=3, sliding_window=128)
        count = model.stored_params()
        assert count > 0
        # Verify parameter count matches actual parameters
        actual = sum(p.numel() for p in model.parameters())
        assert count == actual

    def test_autoregressive_generation(self):
        """Decode with teacher_forcing=False works."""
        model = _make_model()
        B, T = 2, 5
        tgt = torch.randint(0, CFG.vocab_size, (B, T))
        mask = torch.ones(B, T, dtype=torch.float32)

        # Teacher forcing
        h_tf = model.decode(tgt, mask, teacher_forcing=True)
        assert h_tf.shape == (B, CFG.d_model)

        # Autoregressive (no gradient needed)
        with torch.no_grad():
            h_ar = model.decode(tgt, mask, teacher_forcing=False)
        assert h_ar.shape == (B, CFG.d_model)

    def test_encoder_decoder_different_weights(self):
        """Encoder and decoder params are independent."""
        model = _make_model(encoder_layers=2, decoder_layers=2)
        # Check attention weights (not norms — norms init to ones identically)
        enc_wq = model.encoder_blocks[0].mixer.wq.weight
        dec_wq = model.decoder_blocks[0].mixer.wq.weight
        assert not torch.allclose(enc_wq, dec_wq, atol=1e-5), "Encoder and decoder share weights"

    def test_multi_layer_sliding_cache(self):
        """All decoder layers maintain separate caches."""
        model = _make_model(decoder_layers=3, sliding_window=32)
        B, T = 2, 10
        tgt = torch.randint(0, CFG.vocab_size, (B, T))
        mask = torch.ones(B, T, dtype=torch.float32)

        h = model.decode(tgt, mask, teacher_forcing=True)

        # Each layer should have independent cache state — B*T entries
        for cache in model.decoder_caches:
            assert len(cache.buffer) == B * T

        # Caches should not be identical references
        c0_data = model.decoder_caches[0].buffer.clone()
        c1_data = model.decoder_caches[1].buffer.clone()
        c2_data = model.decoder_caches[2].buffer.clone()
        assert not torch.allclose(c0_data, c1_data, atol=1e-5)
        assert not torch.allclose(c1_data, c2_data, atol=1e-5)

    def test_gradient_flow(self):
        """loss.backward() works without errors."""
        model = _make_model()
        B, T = 2, 8
        idx = torch.randint(0, CFG.vocab_size, (B, T))
        tgt = torch.randint(0, CFG.vocab_size, (B, T))
        mask = torch.ones(B, T, dtype=torch.float32)

        loss = model.full_loss(idx, tgt, mask)
        loss.backward()

        # Check gradients exist on embedding and block params
        assert model._emb.grad is not None
        # Check at least one decoder block parameter has gradient
        # (encoder output is passed to decode but the decoder path carries the loss gradient)
        assert any(p.grad is not None for p in model.decoder_blocks[0].parameters())
