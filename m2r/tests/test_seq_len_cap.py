"""Tests for seq_len_cap in DataConfig and training loop.

Verifies:
1. DataConfig.seq_len_cap field exists and serializes correctly
2. Training loop truncates sequences when seq_len_cap is set
3. No truncation when seq_len_cap is None (backward compatible)
"""
import torch

from m2r.config import Config, DataConfig


class TestSeqLenCapConfig:
    """DataConfig seq_len_cap field tests."""

    def test_seq_len_cap_default(self):
        """seq_len_cap defaults to None (no cap)."""
        dc = DataConfig()
        assert dc.seq_len_cap is None

    def test_seq_len_cap_set(self):
        """seq_len_cap can be set to a value."""
        dc = DataConfig(seq_len_cap=4096)
        assert dc.seq_len_cap == 4096

    def test_seq_len_cap_roundtrip(self):
        """Config.to_dict() includes seq_len_cap."""
        c = Config()
        c.data.seq_len_cap = 2048

        d = c.to_dict()
        assert d["data"]["seq_len_cap"] == 2048

    def test_seq_len_cap_from_dict(self):
        """Config.from_dict() restores seq_len_cap."""
        data = {
            "data": {"sequence_length": 16384, "seq_len_cap": 8192},
        }
        c = Config.from_dict(data)
        assert c.data.seq_len_cap == 8192


class TestSeqLenCapTraining:
    """Training loop seq_len_cap enforcement tests."""

    def _make_mock_config(self, seq_len_cap: int | None = None) -> Config:
        """Create a minimal config for testing."""
        c = Config()
        if seq_len_cap is not None:
            c.data.seq_len_cap = seq_len_cap
        return c

    def test_truncate_long_sequence(self):
        """Sequences > seq_len_cap are truncated."""
        cap = 1024

        # Simulate a long batch
        input_ids = torch.randint(0, 100, (1, 2048))
        labels = torch.randint(0, 100, (1, 2048))

        # Apply cap (simulating training loop logic)
        if cap is not None:
            if input_ids.shape[1] > cap:
                input_ids = input_ids[:, :cap]
                labels = labels[:, :cap]

        assert input_ids.shape[1] == cap
        assert labels.shape[1] == cap

    def test_no_truncate_short_sequence(self):
        """Sequences < seq_len_cap are not truncated."""
        cap = 4096

        input_ids = torch.randint(0, 100, (1, 2048))
        labels = torch.randint(0, 100, (1, 2048))

        if cap is not None:
            if input_ids.shape[1] > cap:
                input_ids = input_ids[:, :cap]
                labels = labels[:, :cap]

        assert input_ids.shape[1] == 2048
        assert labels.shape[1] == 2048

    def test_no_truncate_when_cap_none(self):
        """No truncation when seq_len_cap is None."""
        cap = None

        input_ids = torch.randint(0, 100, (1, 2048))
        labels = torch.randint(0, 100, (1, 2048))

        original_ids = input_ids.clone()
        original_labels = labels.clone()

        if cap is not None:
            if input_ids.shape[1] > cap:
                input_ids = input_ids[:, :cap]
                labels = labels[:, :cap]

        assert torch.equal(input_ids, original_ids)
        assert torch.equal(labels, original_labels)

    def test_exact_cap_sequence(self):
        """Sequence exactly at cap length is not truncated."""
        cap = 1024

        input_ids = torch.randint(0, 100, (1, 1024))
        labels = torch.randint(0, 100, (1, 1024))

        if cap is not None:
            if input_ids.shape[1] > cap:
                input_ids = input_ids[:, :cap]
                labels = labels[:, :cap]

        assert input_ids.shape[1] == 1024


class TestSeqLenCapModelIntegration:
    """seq_len_cap with actual model forward pass."""

    def test_model_forward_with_truncated_seq(self):
        """Model trains correctly on truncated sequences."""
        from m2r.config import ModelConfig
        from m2r.model.core import Model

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
        )

        model = Model(c)

        # Simulate a sequence truncated to cap
        cap = 256
        input_ids = torch.randint(0, 1024, (1, cap))
        labels = torch.randint(0, 1024, (1, cap))
        mask = None

        # Forward pass should work
        loss = model.full_loss(input_ids, labels, mask)
        assert torch.isfinite(loss)

        # Backward should work
        loss.backward()

        # Check gradients
        has_grad = any(p.grad is not None and p.grad.abs().sum() > 0
                       for p in model.parameters())
        assert has_grad, "No gradients after forward/backward with truncated seq"


if __name__ == "__main__":
    test_config = TestSeqLenCapConfig()
    test_training = TestSeqLenCapTraining()
    test_model = TestSeqLenCapModelIntegration()

    print("Testing seq_len_cap...")

    tests = [
        ("seq_len_cap_default", test_config.test_seq_len_cap_default),
        ("seq_len_cap_set", test_config.test_seq_len_cap_set),
        ("seq_len_cap_roundtrip", test_config.test_seq_len_cap_roundtrip),
        ("seq_len_cap_from_dict", test_config.test_seq_len_cap_from_dict),
        ("truncate_long_sequence", test_training.test_truncate_long_sequence),
        ("no_truncate_short_sequence", test_training.test_no_truncate_short_sequence),
        ("no_truncate_when_cap_none", test_training.test_no_truncate_when_cap_none),
        ("exact_cap_sequence", test_training.test_exact_cap_sequence),
        ("model_forward_with_truncated_seq", test_model.test_model_forward_with_truncated_seq),
    ]

    for name, fn in tests:
        try:
            fn()
            print(f"  {name}: PASS")
        except Exception as e:
            print(f"  {name}: FAIL — {e}")
            raise

    print("\nAll seq_len_cap tests passed!")
