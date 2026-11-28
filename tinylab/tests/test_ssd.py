"""Tests for the SSD (Structured State Space Duality) layer.

Verifies:
  - Shape preservation through the forward pass.
  - Linear scaling with sequence length (no O(T^2) blowup).
  - Numerical stability (no NaN/Inf).
  - Gradient flow through the layer.
"""

from __future__ import annotations

import unittest

import torch

from tinylab.model.ssd import SSD
from tinylab.model.logo_attention import LoGoAttention
from tinylab.config import ModelConfig


class TestSSD(unittest.TestCase):
    """Tests for the SSD layer."""

    def setUp(self) -> None:
        """Create a small SSD layer for testing."""
        self.d_model = 64
        self.n_heads = 2
        self.d_head = 32
        self.n_state = 16
        self.chunk_size = 32
        self.ssd = SSD(
            d_model=self.d_model,
            n_heads=self.n_heads,
            d_head=self.d_head,
            n_state=self.n_state,
            chunk_size=self.chunk_size,
        )

    def test_forward_shape(self) -> None:
        """Forward pass preserves shape [B, T, d_model]."""
        for B, T in [(1, 64), (2, 128), (1, 256)]:
            x = torch.randn(B, T, self.d_model)
            with torch.no_grad():
                y = self.ssd(x)
            self.assertEqual(y.shape, (B, T, self.d_model))

    def test_forward_no_nan(self) -> None:
        """Forward pass produces no NaN or Inf values."""
        for T in [32, 64, 128, 256, 512]:
            x = torch.randn(1, T, self.d_model)
            with torch.no_grad():
                y = self.ssd(x)
            self.assertFalse(torch.isnan(y).any(), f"NaN in output at T={T}")
            self.assertFalse(torch.isinf(y).any(), f"Inf in output at T={T}")

    def test_gradient_flow(self) -> None:
        """Gradients flow through the layer without exploding or vanishing."""
        x = torch.randn(1, 64, self.d_model)
        x.requires_grad_(True)
        y = self.ssd(x)
        loss = y.sum()
        loss.backward()
        self.assertIsNotNone(x.grad)
        self.assertFalse(torch.isnan(x.grad).any())
        self.assertFalse(torch.isinf(x.grad).any())
        # Check gradients are not all zeros (meaningful learning signal).
        self.assertGreater(x.grad.abs().mean().item(), 0)

    def test_linear_scaling(self) -> None:
        """Forward time scales approximately linearly with sequence length."""
        times = {}
        for T in [64, 128, 256]:
            x = torch.randn(1, T, self.d_model)
            # Warmup
            with torch.no_grad():
                _ = self.ssd(x)
            # Measure
            import time
            runs = 3
            t0 = time.time()
            for _ in range(runs):
                with torch.no_grad():
                    _ = self.ssd(x)
            avg_ms = (time.time() - t0) / runs * 1000
            times[T] = avg_ms

        # Check that doubling T roughly doubles time (allow 2x tolerance).
        for T in [128, 256]:
            ratio = times[T] / times[T // 2]
            # We expect roughly linear, so ratio ~ 2. Allow 0.5x - 4x.
            self.assertGreater(ratio, 0.5, f"T={T} scaling too fast: {ratio}")
            self.assertLess(ratio, 4.0, f"T={T} scaling too slow: {ratio}")

    def test_padded_sequence(self) -> None:
        """Forward works with sequences not divisible by chunk_size."""
        for T in [30, 33, 65, 97]:
            x = torch.randn(1, T, self.d_model)
            with torch.no_grad():
                y = self.ssd(x)
            self.assertEqual(y.shape, (1, T, self.d_model))

    def test_multi_batch(self) -> None:
        """Forward works with batch size > 1."""
        x = torch.randn(4, 128, self.d_model)
        with torch.no_grad():
            y = self.ssd(x)
        self.assertEqual(y.shape, (4, 128, self.d_model))

    def test_parameter_count(self) -> None:
        """Layer has a reasonable number of parameters."""
        n_params = sum(p.numel() for p in self.ssd.parameters())
        # Should be roughly: in_proj (d_model * in_dim) + out_proj (d_model^2)
        # + readout_proj (n_heads * n_state * d_head)
        expected = (
            self.d_model * (3 * self.d_model + self.n_heads + 2 * self.n_heads * self.n_state)
            + self.d_model ** 2
            + self.n_heads * self.n_state * self.d_head
        )
        self.assertEqual(n_params, expected)


class TestSSDWithConfig(unittest.TestCase):
    """Tests for SSD with ModelConfig (rope_base routing)."""

    def test_with_rope_base(self) -> None:
        """SSD uses config rope_base for intra-chunk RoPE."""
        c = ModelConfig(d_model=64, rope_base=262144)
        ssd = SSD(
            d_model=64,
            n_heads=2,
            d_head=32,
            n_state=16,
            chunk_size=32,
            c=c,
        )
        x = torch.randn(1, 64, 64)
        with torch.no_grad():
            y = ssd(x)
        self.assertEqual(y.shape, (1, 64, 64))
        self.assertFalse(torch.isnan(y).any())


class TestLoGoAttentionSSD(unittest.TestCase):
    """Tests for LoGoAttention with SSD local branch."""

    def test_swa_local(self) -> None:
        """LoGoAttention with SWA local branch works."""
        c = ModelConfig(d_model=64, q_heads=2, d_head=32, kv_heads=2, window=32)
        model = LoGoAttention(d_model=64, q_heads=2, d_head=32, kv_heads=2, window=32, c=c)
        x = torch.randn(2, 64, 64)
        mask = torch.zeros(2, 1, 64, 64, dtype=torch.bool)
        with torch.no_grad():
            y = model(x, mask)
        self.assertEqual(y.shape, (2, 64, 64))
        self.assertFalse(torch.isnan(y).any())

    def test_ssd_local(self) -> None:
        """LoGoAttention with SSD local branch works."""
        c = ModelConfig(d_model=64, q_heads=2, d_head=32, kv_heads=2, window=32)
        model = LoGoAttention(
            d_model=64, q_heads=2, d_head=32, kv_heads=2, window=32, c=c, logo_local_mode="ssd"
        )
        x = torch.randn(2, 64, 64)
        mask = torch.zeros(2, 1, 64, 64, dtype=torch.bool)
        with torch.no_grad():
            y = model(x, mask)
        self.assertEqual(y.shape, (2, 64, 64))
        self.assertFalse(torch.isnan(y).any())

    def test_ssd_local_tied_weights(self) -> None:
        """SSD local branch shares weights with global branch."""
        c = ModelConfig(d_model=64, q_heads=2, d_head=32, kv_heads=2, window=32)
        model = LoGoAttention(
            d_model=64, q_heads=2, d_head=32, kv_heads=2, window=32, c=c, logo_local_mode="ssd"
        )
        self.assertIs(model._ssd_in_proj, model.ssd_global.in_proj)
        self.assertIs(model._ssd_out_proj, model.ssd_global.out_proj)
        self.assertIs(model._ssd_readout, model.ssd_global.readout_proj)

    def test_ssd_local_gradients(self) -> None:
        """Gradients flow through SSD local branch."""
        c = ModelConfig(d_model=64, q_heads=2, d_head=32, kv_heads=2, window=32)
        model = LoGoAttention(
            d_model=64, q_heads=2, d_head=32, kv_heads=2, window=32, c=c, logo_local_mode="ssd"
        )
        x = torch.randn(2, 64, 64, requires_grad=True)
        mask = torch.zeros(2, 1, 64, 64, dtype=torch.bool)
        y = model(x, mask)
        loss = y.sum()
        loss.backward()
        self.assertIsNotNone(x.grad)
        self.assertFalse(torch.isnan(x.grad).any())


if __name__ == "__main__":
    unittest.main()
