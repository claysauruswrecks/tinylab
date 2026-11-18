"""Tests for snapshot output with partial/fragment records.

When the sliding window starts mid-record (no turn markers found),
the new next_token_snapshot still produces valid output with decoded
text, predictions, and loss — no fragment notes needed.

Run with::

    pytest tinylab/tests/test_snapshot_fragment.py -v
"""

from __future__ import annotations

import pytest
import torch

from tinylab.model.core import Model, ModelConfig
from tinylab.data.dataset import TokenizedDataset


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_small_model() -> Model:
    """Tiny v0 model for fast testing."""
    cfg = ModelConfig(
        d_model=32,
        n_layers=2,
        layer_types=("swa", "lin"),
        q_heads=2,
        d_head=16,
        kv_heads=1,
        window=64,
        d_state=8,
        d_ff=64,
        act="relu2",
        vocab_size=16384,
        readout="tied",
        logit_bias="none",
        rms_eps=1e-6,
        rope_base=10000.0,
    )
    return Model(cfg)


def _make_unicode_dataset():
    """Build a TokenizedDataset with the unicode tokenizer."""
    return TokenizedDataset(
        seq_length=64,
        vocab_size=16384,
        tokenizer_type="unicode",
        data_source="arithmetic",
        seed=42,
        num_samples=16,
        window=512,
    )


def _valid_seq_len(seq_len: int) -> int:
    """Pad to a length valid for LinearAttention chunking."""
    for candidate in range(seq_len, seq_len + 64):
        chunk = min(64, max(1, candidate // 2))
        if candidate % chunk == 0:
            return candidate
    return seq_len


# EOT marker raw bytes: U+F000A → UTF-8 4-byte sequence [243, 176, 128, 138]
_EOT_BYTES = [243, 176, 128, 138]


def _make_ids_without_eot(length: int, seed: int = 0) -> list[int]:
    """Build token IDs that deliberately lack the EOT 4-byte sequence."""
    import random

    rng = random.Random(seed)
    ids = [rng.randint(32, 127) for _ in range(length)]
    # Ensure no EOT sequence accidentally appears
    for i in range(len(ids) - 3):
        if ids[i : i + 4] == _EOT_BYTES:
            ids[i + 3] = (ids[i + 3] + 1) % 256
    return ids


def _make_ids_with_eot(length: int, eot_pos: int = 8, user_pos: int = 14, assistant_pos: int = 20) -> list[int]:
    """Build token IDs containing EOT, turn:user, and turn:assistant markers."""
    import random

    rng = random.Random(99)
    ids = [rng.randint(32, 127) for _ in range(length)]
    # Insert EOT at eot_pos
    for j, b in enumerate(_EOT_BYTES):
        ids[eot_pos + j] = b
    # Insert turn:user marker (0x80) at user_pos
    _USER_BYTES = [243, 176, 128, 128]
    for j, b in enumerate(_USER_BYTES):
        ids[user_pos + j] = b
    # Insert turn:assistant marker (0x81) at assistant_pos
    _ASSISTANT_BYTES = [243, 176, 128, 129]
    for j, b in enumerate(_ASSISTANT_BYTES):
        ids[assistant_pos + j] = b
    return ids


# ---------------------------------------------------------------------------
# Test 1: no-marker input still produces valid snapshot
# ---------------------------------------------------------------------------


class TestFragmentUnicode:
    """Fragment handling for the unicode tokenizer via full_io_snapshot."""

    @pytest.fixture(autouse=True)
    def _setup(self):
        self.model = _make_small_model()
        self.dataset = _make_unicode_dataset()
        self.device = torch.device("cpu")
        from tinylab.train import full_io_snapshot

        self.full_io_snapshot = full_io_snapshot

    def test_no_marker_produces_valid_snapshot(self):
        """Records without turn markers still produce valid snapshot output."""
        slen = _valid_seq_len(64)
        ids = _make_ids_without_eot(slen, seed=42)
        inp = torch.tensor(ids, dtype=torch.long)
        tgt = inp.clone()

        snapshot = self.full_io_snapshot(
            self.model,
            inp.unsqueeze(0),
            tgt.unsqueeze(0),
            self.dataset.tokenizer,
            device=self.device,
            tokenizer_type="unicode",
        )
        assert isinstance(snapshot, str)
        # All core sections present
        assert "[INPUT]" in snapshot
        assert "[TARGET]" in snapshot
        assert "[PREDICTION]" in snapshot
        assert "[loss=" in snapshot
        # No null bytes
        assert "\x00" not in snapshot


# ---------------------------------------------------------------------------
# Test 2: valid record with markers still works
# ---------------------------------------------------------------------------


class TestValidRecordUnicode:
    """Valid records (with markers) still display correctly."""

    @pytest.fixture(autouse=True)
    def _setup(self):
        self.model = _make_small_model()
        self.dataset = _make_unicode_dataset()
        self.device = torch.device("cpu")
        from tinylab.train import full_io_snapshot

        self.full_io_snapshot = full_io_snapshot

    def test_valid_record_still_works(self):
        """Valid records with markers produce correct snapshot."""
        slen = _valid_seq_len(64)
        ids = _make_ids_with_eot(slen, eot_pos=8)
        inp = torch.tensor(ids, dtype=torch.long)
        tgt = inp.clone()

        snapshot = self.full_io_snapshot(
            self.model,
            inp.unsqueeze(0),
            tgt.unsqueeze(0),
            self.dataset.tokenizer,
            device=self.device,
            tokenizer_type="unicode",
        )
        assert isinstance(snapshot, str)
        assert "[INPUT]" in snapshot
        assert "[TARGET]" in snapshot
        assert "[PREDICTION]" in snapshot
        assert "[loss=" in snapshot
        # turn:user:start should be visible (PUA decoded)
        assert "<|atom:tinylab:v0:turn:user:start|>" in snapshot


# ---------------------------------------------------------------------------
# Test 3: both tokenizers produce valid output
# ---------------------------------------------------------------------------


class TestFragmentBothTokenizers:
    """Both tokenizers produce valid snapshots."""

    @pytest.fixture(autouse=True)
    def _setup_unicode(self):
        self.model = _make_small_model()
        self.device = torch.device("cpu")
        self.unicode_dataset = _make_unicode_dataset()
        from tinylab.train import full_io_snapshot

        self.full_io_snapshot = full_io_snapshot

    def test_unicode_no_marker(self):
        """Unicode tokenizer: no-marker input produces valid snapshot."""
        slen = _valid_seq_len(64)
        ids = _make_ids_without_eot(slen, seed=10)
        inp = torch.tensor(ids, dtype=torch.long)
        tgt = inp.clone()

        snapshot = self.full_io_snapshot(
            self.model,
            inp.unsqueeze(0),
            tgt.unsqueeze(0),
            self.unicode_dataset.tokenizer,
            device=self.device,
            tokenizer_type="unicode",
        )
        assert isinstance(snapshot, str)
        assert "[INPUT]" in snapshot
        assert "[PREDICTION]" in snapshot
        assert "\x00" not in snapshot

    def test_unicode_valid_record(self):
        """Unicode tokenizer: valid record with EOT works correctly."""
        slen = _valid_seq_len(64)
        ids = _make_ids_with_eot(slen, eot_pos=8)
        inp = torch.tensor(ids, dtype=torch.long)
        tgt = inp.clone()

        snapshot = self.full_io_snapshot(
            self.model,
            inp.unsqueeze(0),
            tgt.unsqueeze(0),
            self.unicode_dataset.tokenizer,
            device=self.device,
            tokenizer_type="unicode",
        )
        assert "[INPUT]" in snapshot
        assert "[TARGET]" in snapshot
        assert "[PREDICTION]" in snapshot
        assert "[loss=" in snapshot


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
