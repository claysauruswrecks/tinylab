"""Tests for RoPE looping (cyclic positional encoding).

Verifies:
1. rope() loops positions when rope_window is set
2. rope() works without rope_window (backward compatible)
3. Model forward pass works with rope_window configured
4. Positions wrap correctly at window boundary
"""
import torch

from m2r.config import ModelConfig
from m2r.model.rope import rope


class TestRoPELooping:
    """RoPE cyclic position wrapping tests."""

    def test_rope_without_window(self):
        """rope() works without rope_window (backward compatible)."""
        B, T, d = 1, 32, 64
        x = torch.randn(B, T, d)
        pos = torch.arange(T)  # [0, 1, ..., 31]
        
        result = rope(x, pos, rope_window=None)
        assert result.shape == x.shape
        assert not torch.allclose(x, result), "RoPE should modify input"

    def test_rope_with_window(self):
        """rope() wraps positions when rope_window is set."""
        B, T, d = 1, 64, 64
        x = torch.randn(B, T, d)
        pos = torch.arange(T)  # [0, 1, ..., 63]
        
        # With rope_window=32, positions should cycle: [0,1,...,31,0,1,...,31]
        result = rope(x, pos, rope_window=32)
        assert result.shape == x.shape

        # Verify RoPE actually modifies the input
        assert not torch.allclose(x, result), "RoPE should modify input"

    def test_rope_positions_wrap(self):
        """Positions wrap at rope_window boundary."""
        # Create simple input where we can verify the wrapping
        B, d = 1, 8  # Small for debugging
        window = 4
        
        # Position 0 and position 4 should get identical cos/sin
        pos0 = torch.tensor([0])
        pos4 = torch.tensor([4])  # 4 % 4 = 0
        
        x = torch.eye(d)  # Identity matrix for easy tracking
        r0 = rope(x[0:1, :], pos0, rope_window=window)
        r4 = rope(x[0:1, :], pos4, rope_window=window)
        
        # With window=4, pos 0 and pos 4 should produce identical rotations
        assert torch.allclose(r0, r4, atol=1e-5), (
            f"Positions 0 and 4 should wrap identically with window=4, "
            f"got r0={r0[0, :4]}, r4={r4[0, :4]}"
        )

    def test_rope_window_256(self):
        """rope_window=256 works for long sequences."""
        B, d = 1, 64  # Single position
        window = 256
        
        # Same input tensor at two different positions that wrap to same value
        x = torch.randn(B, 1, d)
        
        pos0 = torch.tensor([0])   # 0 % 256 = 0
        pos256 = torch.tensor([256])  # 256 % 256 = 0
        
        r0 = rope(x, pos0, rope_window=window)
        r256 = rope(x, pos256, rope_window=window)
        
        # Same input + same wrapped position → identical output
        assert torch.allclose(r0, r256, atol=1e-5), (
            "Same input at positions 0 and 256 should produce identical output with window=256"
        )

    def test_rope_no_window_different_positions(self):
        """Without rope_window, all positions get unique rotations."""
        B, d = 1, 64
        x = torch.randn(B, 1, d)
        
        pos0 = torch.tensor([0])
        pos1 = torch.tensor([1])
        
        r0 = rope(x, pos0)
        r1 = rope(x, pos1)
        
        # Different positions should produce different rotations
        assert not torch.allclose(r0, r1), (
            "Without window, different positions should get different rotations"
        )


class TestRoPEModelIntegration:
    """RoPE looping integrated with model."""

    def test_model_with_rope_window(self):
        """Model forward pass works with rope_window in config."""
        c = ModelConfig(
            n_layers=2,
            layer_types=("swa", "lin"),
            d_model=64,
            d_ff=128,
            window=32,
            q_heads=2,
            d_head=32,
            kv_heads=1,
            d_state=16,
            vocab_size=1024,
            rms_eps=1e-6,
            rope_base=10000.0,
            readout="tied",
            logit_bias="none",
            rope_window=128,  # Cycle positions every 128 tokens
        )

        from m2r.model.core import Model
        
        model = Model(c)
        idx = torch.randint(0, 1024, (1, 64))
        mask = None

        # Forward pass should not raise
        h = model.body(idx, mask)
        assert h.shape == (1, 64, 64)

        # Backward should work
        loss = h.mean()
        loss.backward()

        # Check gradients
        has_grad = any(p.grad is not None and p.grad.abs().sum() > 0
                       for p in model.parameters())
        assert has_grad, "No gradients with rope_window"

    def test_v1_model_with_rope_window(self):
        """V1Model forward pass works with rope_window in config."""
        from m2r.model.v1.core import V1Model
        from m2r.model.v1.config import V1Config
        
        c = V1Config(
            n_layers=2,
            layer_types=("banded_swa", "vectorized_lin"),
            d_model=64,
            d_ff=128,
            window=32,
            q_heads=2,
            d_head=32,
            kv_heads=1,
            d_state=16,
            vocab_size=1024,
            rms_eps=1e-6,
            rope_base=10000.0,
            readout="tied",
            logit_bias="none",
            rope_window=64,  # Cycle at 64
            bottleneck_ffn=False,
            casted_linear=False,
            spectral_norm=False,
            qk_norm=False,
        )

        model = V1Model(c)
        idx = torch.randint(0, 1024, (1, 64))
        mask = None

        # Forward pass
        h = model.body(idx, mask)
        assert h.shape == (1, 64, 64)

        # Backward
        loss = h.mean()
        loss.backward()

        # Check gradients
        has_grad = any(p.grad is not None and p.grad.abs().sum() > 0
                       for p in model.parameters())
        assert has_grad, "No gradients with rope_window on V1Model"


if __name__ == "__main__":
    test_rope = TestRoPELooping()
    test_model = TestRoPEModelIntegration()

    print("Testing RoPE looping...")
    
    tests = [
        ("rope_without_window", test_rope.test_rope_without_window),
        ("rope_with_window", test_rope.test_rope_with_window),
        ("rope_positions_wrap", test_rope.test_rope_positions_wrap),
        ("rope_window_256", test_rope.test_rope_window_256),
        ("rope_no_window_different_positions", test_rope.test_rope_no_window_different_positions),
        ("model_with_rope_window", test_model.test_model_with_rope_window),
        ("v1_model_with_rope_window", test_model.test_v1_model_with_rope_window),
    ]

    for name, fn in tests:
        try:
            fn()
            print(f"  {name}: PASS")
        except Exception as e:
            print(f"  {name}: FAIL — {e}")
            raise

    print("\nAll RoPE looping tests passed!")
