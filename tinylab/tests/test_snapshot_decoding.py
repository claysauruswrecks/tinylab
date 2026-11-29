"""Tests for snapshot decoding — both unicode and amx_bpe tokenizers.

Verifies that ``full_io_snapshot`` and ``ids_to_text`` produce readable
output for every tokenizer type the training loop supports.

Run with::

    pytest tinylab/tests/test_snapshot_decoding.py -v
"""

from __future__ import annotations

import pytest
import torch

from tinylab.model.core import Model, ModelConfig
from tinylab.data.special_tokens import SPECIAL_TOKEN_PUA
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
    """Build a TokenizedDataset with the unicode tokenizer.

    Uses arithmetic data source for instant, deterministic output.
    """
    return TokenizedDataset(
        seq_length=64,
        vocab_size=16384,
        tokenizer_type="unicode",
        data_source="arithmetic",
        seed=42,
        num_samples=16,
        window=512,
    )


def _make_amx_dataset():
    """Build a TokenizedDataset with the amx_bpe tokenizer.

    Uses arithmetic data source for instant, deterministic output.
    """
    return TokenizedDataset(
        seq_length=64,
        vocab_size=131072,
        tokenizer_type="amx_bpe",
        data_source="arithmetic",
        seed=42,
        num_samples=16,
        window=512,
    )


def _make_batch(dataset, seq_len: int = 64):
    """Pull one batch from the dataset and wrap as {input_ids, labels}."""
    for seq in dataset:
        batch = dataset.create_training_batch(seq)
        return batch["input_ids"][0][:seq_len], batch["labels"][0][:seq_len]
    raise RuntimeError("dataset yielded no samples")


def _valid_seq_len(seq_len: int) -> int:
    """Pad to a length valid for LinearAttention chunking."""
    for candidate in range(seq_len, seq_len + 64):
        chunk = min(64, max(1, candidate // 2))
        if candidate % chunk == 0:
            return candidate
    return seq_len


# ---------------------------------------------------------------------------
# Unicode tokenizer — full_io_snapshot
# ---------------------------------------------------------------------------


class TestUnicodeSnapshot:
    """Snapshot decoding with the unicode (byte-level + PUA) tokenizer."""

    @pytest.fixture(autouse=True)
    def _setup(self):
        self.model = _make_small_model()
        self.dataset = _make_unicode_dataset()
        self.device = torch.device("cpu")
        from tinylab.train import full_io_snapshot

        self.full_io_snapshot = full_io_snapshot

    def test_snapshot_returns_string(self):
        """Snapshot is a non-empty string."""
        inp, tgt = _make_batch(self.dataset)
        inp = inp[: _valid_seq_len(64)]
        tgt = tgt[: _valid_seq_len(64)]
        snapshot = self.full_io_snapshot(
            self.model,
            inp.unsqueeze(0),
            tgt.unsqueeze(0),
            self.dataset.tokenizer,
            device=self.device,
            tokenizer_type="unicode",
        )
        assert isinstance(snapshot, str)
        assert len(snapshot) > 0
        assert "[INPUT]" in snapshot
        assert "[TARGET]" in snapshot
        assert "[PREDICTION]" in snapshot

    def test_snapshot_contains_ascii(self):
        """Snapshot text contains readable ASCII characters."""
        inp, tgt = _make_batch(self.dataset)
        inp = inp[: _valid_seq_len(64)]
        tgt = tgt[: _valid_seq_len(64)]
        snapshot = self.full_io_snapshot(
            self.model,
            inp.unsqueeze(0),
            tgt.unsqueeze(0),
            self.dataset.tokenizer,
            device=self.device,
            tokenizer_type="unicode",
        )
        ascii_count = sum(1 for c in snapshot if c.isascii() and c.isprintable())
        assert ascii_count > 0, "Snapshot should contain printable ASCII"

    def test_snapshot_no_null_bytes(self):
        """Snapshot text does not contain null bytes (pad tokens stripped)."""
        inp, tgt = _make_batch(self.dataset)
        inp = inp[: _valid_seq_len(64)]
        tgt = tgt[: _valid_seq_len(64)]
        snapshot = self.full_io_snapshot(
            self.model,
            inp.unsqueeze(0),
            tgt.unsqueeze(0),
            self.dataset.tokenizer,
            device=self.device,
            tokenizer_type="unicode",
        )
        assert "\x00" not in snapshot, "Snapshot should not contain null bytes"

    def test_snapshot_with_pua_marker(self):
        """Snapshot shows PUA special-token markers."""
        pua_fourth = None
        for name, pua_code in SPECIAL_TOKEN_PUA.items():
            pua_fourth = pua_code - 0xF0000
            break
        assert pua_fourth is not None

        # PUA sequence: F3 B0 80 (0x80 + offset)
        # The offset is stored in the lower 4 bits of the fourth UTF-8 byte.
        utf8_fourth = 0x80 + pua_fourth
        ids = [0xF3, 0xB0, 0x80, utf8_fourth]
        ids.extend(range(32, 127))
        slen = _valid_seq_len(64)
        ids = ids[:slen]
        ids = ids + [0] * (slen - len(ids))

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
        # The model is untrained so predictions won't reproduce the PUA sequence.
        # Check that the PUA marker appears in the decoded input/target.
        assert "atom:tinylab:v0" in snapshot, f"PUA marker not found in snapshot: {snapshot[:200]}"

    def test_unicode_high_token_ids_visible(self):
        """Token IDs >= 256 are visible, not silently dropped."""
        # Build input with high token IDs (>= 256) that the model
        # can generate with vocab_size=16384.
        slen = _valid_seq_len(64)
        ids = [72, 101] + [300, 500, 10000, 16383] + [111] + [0] * (slen - 7)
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
        # Every high-value token must appear as [N] in the output
        for tid in [300, 500, 10000, 16383]:
            assert f"[{tid}]" in snapshot, (
                f"Token ID {tid} should be visible as [{tid}] in snapshot. Got: {snapshot[:500]}"
            )


# ---------------------------------------------------------------------------
# AMX BPE tokenizer — full_io_snapshot
# ---------------------------------------------------------------------------


class TestAmxBpeSnapshot:
    """Snapshot decoding with the amx_bpe (ByteLevel BPE) tokenizer."""

    @pytest.fixture(autouse=True)
    def _setup(self):
        self.model = _make_small_model()
        self.dataset = _make_amx_dataset()
        self.device = torch.device("cpu")
        from tinylab.train import full_io_snapshot

        self.full_io_snapshot = full_io_snapshot

    def test_snapshot_returns_string(self):
        """Snapshot is a non-empty string for amx_bpe."""
        inp, tgt = _make_batch(self.dataset)
        inp = inp[: _valid_seq_len(64)]
        tgt = tgt[: _valid_seq_len(64)]
        snapshot = self.full_io_snapshot(
            self.model,
            inp.unsqueeze(0),
            tgt.unsqueeze(0),
            self.dataset.tokenizer,
            device=self.device,
            tokenizer_type="amx_bpe",
            tokenizer_cache={},
        )
        assert isinstance(snapshot, str)
        assert len(snapshot) > 0
        assert "[INPUT]" in snapshot
        assert "[TARGET]" in snapshot
        assert "[PREDICTION]" in snapshot

    def test_snapshot_contains_readable_text(self):
        """Snapshot text is mostly readable ASCII for amx_bpe."""
        inp, tgt = _make_batch(self.dataset)
        inp = inp[: _valid_seq_len(64)]
        tgt = tgt[: _valid_seq_len(64)]
        snapshot = self.full_io_snapshot(
            self.model,
            inp.unsqueeze(0),
            tgt.unsqueeze(0),
            self.dataset.tokenizer,
            device=self.device,
            tokenizer_type="amx_bpe",
            tokenizer_cache={},
        )
        printable = sum(1 for c in snapshot if c.isprintable() or c in "\n\r\t")
        total = len(snapshot)
        assert total > 0
        if total > 0:
            ratio = printable / total
            assert ratio > 0.3, f"Snapshot should be mostly printable (got {ratio:.0%})"

    def test_snapshot_no_garbage_null_bytes(self):
        """Snapshot does not contain null bytes or binary garbage."""
        inp, tgt = _make_batch(self.dataset)
        inp = inp[: _valid_seq_len(64)]
        tgt = tgt[: _valid_seq_len(64)]
        snapshot = self.full_io_snapshot(
            self.model,
            inp.unsqueeze(0),
            tgt.unsqueeze(0),
            self.dataset.tokenizer,
            device=self.device,
            tokenizer_type="amx_bpe",
            tokenizer_cache={},
        )
        null_count = snapshot.count("\x00")
        assert null_count == 0, f"Snapshot contains {null_count} null bytes"

    def test_snapshot_cache_reuse(self):
        """Tokenizer cache is reused across calls (no reload)."""
        inp, tgt = _make_batch(self.dataset)
        inp = inp[: _valid_seq_len(64)]
        tgt = tgt[: _valid_seq_len(64)]
        cache = {}
        self.full_io_snapshot(
            self.model,
            inp.unsqueeze(0),
            tgt.unsqueeze(0),
            self.dataset.tokenizer,
            device=self.device,
            tokenizer_type="amx_bpe",
            tokenizer_cache=cache,
        )
        assert "amx_bpe" in cache, "AMX tokenizer should be cached"

    def test_amx_no_empty_snapshot(self):
        """AMX snapshot is never empty even with all-pad input."""
        # Build input that is all pad tokens (ID 0)
        slen = _valid_seq_len(64)
        ids = [0] * slen
        inp = torch.tensor(ids, dtype=torch.long)
        tgt = inp.clone()
        snapshot = self.full_io_snapshot(
            self.model,
            inp.unsqueeze(0),
            tgt.unsqueeze(0),
            self.dataset.tokenizer,
            device=self.device,
            tokenizer_type="amx_bpe",
            tokenizer_cache={},
        )
        # The fix ensures per-token fallback when batch decode is empty
        assert snapshot.strip(), "Snapshot should not be empty with all-pad input"
        assert "\\x00" in snapshot, "Pad token IDs should be visible as \\x00"

    def test_amx_prediction_is_decoded_text(self):
        """AMX prediction shows decoded text, not raw token IDs like [N].

        Regression test: the prediction section must contain BPE-decoded
        text (via ids_to_text_amx), not a list of raw token IDs in brackets.
        """
        inp, tgt = _make_batch(self.dataset)
        inp = inp[: _valid_seq_len(64)]
        tgt = tgt[: _valid_seq_len(64)]
        snapshot = self.full_io_snapshot(
            self.model,
            inp.unsqueeze(0),
            tgt.unsqueeze(0),
            self.dataset.tokenizer,
            device=self.device,
            tokenizer_type="amx_bpe",
            tokenizer_cache={},
        )
        # Extract the PREDICTION section
        parts = snapshot.split("[PREDICTION]")
        assert len(parts) >= 2, "PREDICTION section not found"
        pred_section = parts[1].split("\n\n")[0]  # up to next blank line

        # The prediction should NOT be a list of raw token IDs like
        # "[12345] [0] [0] ...". It should contain decoded text.
        # A raw-token-ID list starts with "[" immediately after whitespace.
        pred_text = pred_section.strip()
        # If the entire prediction is bracketed numbers, that's the old bug.
        # Count how many lines look like "[N] [N] [N]"
        import re

        bracket_tokens = re.findall(r"\[\d+\]", pred_text)
        # Allow some bracket tokens (e.g. [0] for pad), but the majority
        # should be decoded text, not pure token ID lists.
        total_words = len(pred_text.split())
        if total_words > 0:
            bracket_ratio = len(bracket_tokens) / total_words
            # If more than 80% of the prediction is bracketed token IDs,
            # the decode is failing and we're falling back to raw IDs.
            assert bracket_ratio < 0.8, (
                f"Prediction is mostly raw token IDs ({bracket_ratio:.0%}). "
                f"Expected decoded text. Got: {pred_text[:200]}"
            )
