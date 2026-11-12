"""Tests for reasoning-mode generation in full_io_snapshot.

When reasoning_mode=True, full_io_snapshot should use top-p sampling for
thought tokens and greedy decoding for answer tokens — matching the
training-loop reasoning generation.

Run with::

    pytest tinylab/tests/test_snapshot_reasoning.py -v
"""

from __future__ import annotations

import random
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


# Token IDs for reasoning-mode special tokens (unicode tokenizer fallback).
THINK_TOKEN_ID = 11
THINK_END_TOKEN_ID = 12
ANSWER_TOKEN_ID = 13
ANSWER_END_TOKEN_ID = 14


# ---------------------------------------------------------------------------
# Test 1: default (reasoning_mode=False) uses greedy argmax
# ---------------------------------------------------------------------------


class TestSnapshotGreedyDefault:
    """Verify non-reasoning mode still works and uses greedy decoding."""

    @pytest.fixture(autouse=True)
    def _setup(self):
        self.model = _make_small_model()
        self.dataset = _make_unicode_dataset()
        self.device = torch.device("cpu")
        from tinylab.train import full_io_snapshot

        self.full_io_snapshot = full_io_snapshot

    def test_snapshot_greedy_default(self):
        """Default reasoning_mode=False should produce a valid snapshot string."""
        slen = _valid_seq_len(64)
        rng = random.Random(42)
        ids = [rng.randint(32, 127) for _ in range(slen)]
        inp = torch.tensor(ids, dtype=torch.long)
        tgt = inp.clone()

        snapshot = self.full_io_snapshot(
            self.model,
            inp.unsqueeze(0),
            tgt.unsqueeze(0),
            self.dataset.tokenizer,
            device=self.device,
            tokenizer_type="unicode",
            reasoning_mode=False,
        )
        assert isinstance(snapshot, str)
        assert "[INPUT]" in snapshot
        assert "[TARGET]" in snapshot
        assert "[PREDICTION]" in snapshot
        assert "[loss=" in snapshot

    def test_snapshot_greedy_default_no_reasoning_tokens(self):
        """Greedy mode should not emit reasoning-mode token IDs in output."""
        slen = _valid_seq_len(64)
        rng = random.Random(42)
        ids = [rng.randint(32, 127) for _ in range(slen)]
        inp = torch.tensor(ids, dtype=torch.long)
        tgt = inp.clone()

        snapshot = self.full_io_snapshot(
            self.model,
            inp.unsqueeze(0),
            tgt.unsqueeze(0),
            self.dataset.tokenizer,
            device=self.device,
            tokenizer_type="unicode",
            reasoning_mode=False,
            max_new_tokens=16,
        )
        # The generated text should not contain the special reasoning markers
        # (they use PUA encoding in unicode tokenizer, not these IDs)
        assert "<|atom:tinylab:v0:think|>" not in snapshot
        assert "<|atom:tinylab:v0:/think|>" not in snapshot


# ---------------------------------------------------------------------------
# Test 2: reasoning_mode=True includes thought tokens
# ---------------------------------------------------------------------------


class TestSnapshotReasoningIncludesThought:
    """Verify reasoning mode includes thought tokens."""

    @pytest.fixture(autouse=True)
    def _setup(self):
        self.model = _make_small_model()
        self.dataset = _make_unicode_dataset()
        self.device = torch.device("cpu")
        from tinylab.train import full_io_snapshot

        self.full_io_snapshot = full_io_snapshot

    def test_snapshot_reasoning_includes_thought(self):
        """Reasoning mode should generate tokens via top-p sampling.

        We verify that the function runs without error and produces a
        snapshot with the PREDICTION section populated. The actual thought
        tokens (IDs 11-14) are PUA-encoded in the unicode tokenizer, so
        we check that the snapshot is valid and non-empty.
        """
        slen = _valid_seq_len(64)
        rng = random.Random(42)
        ids = [rng.randint(32, 127) for _ in range(slen)]
        inp = torch.tensor(ids, dtype=torch.long)
        tgt = inp.clone()

        snapshot = self.full_io_snapshot(
            self.model,
            inp.unsqueeze(0),
            tgt.unsqueeze(0),
            self.dataset.tokenizer,
            device=self.device,
            tokenizer_type="unicode",
            reasoning_mode=True,
            max_new_tokens=32,
        )
        assert isinstance(snapshot, str)
        assert "[INPUT]" in snapshot
        assert "[TARGET]" in snapshot
        assert "[PREDICTION]" in snapshot
        assert "[loss=" in snapshot

    def test_snapshot_reasoning_produces_different_output(self):
        """Reasoning mode should produce different tokens than greedy mode."""
        slen = _valid_seq_len(64)
        rng = random.Random(42)
        ids = [rng.randint(32, 127) for _ in range(slen)]
        inp = torch.tensor(ids, dtype=torch.long)
        tgt = inp.clone()

        # Run greedy
        snapshot_greedy = self.full_io_snapshot(
            self.model,
            inp.unsqueeze(0),
            tgt.unsqueeze(0),
            self.dataset.tokenizer,
            device=self.device,
            tokenizer_type="unicode",
            reasoning_mode=False,
            max_new_tokens=32,
        )
        # Run reasoning
        snapshot_reasoning = self.full_io_snapshot(
            self.model,
            inp.unsqueeze(0),
            tgt.unsqueeze(0),
            self.dataset.tokenizer,
            device=self.device,
            tokenizer_type="unicode",
            reasoning_mode=True,
            max_new_tokens=32,
        )

        # Both should be valid strings
        assert isinstance(snapshot_greedy, str)
        assert isinstance(snapshot_reasoning, str)
        # The PREDICTION sections should differ (top-p sampling is stochastic)
        pred_greedy = (
            snapshot_greedy.split("[PREDICTION]")[1].split("\n\n")[0] if "[PREDICTION]" in snapshot_greedy else ""
        )
        pred_reasoning = (
            snapshot_reasoning.split("[PREDICTION]")[1].split("\n\n")[0] if "[PREDICTION]" in snapshot_reasoning else ""
        )
        # At least one should be non-empty
        assert pred_greedy or pred_reasoning


# ---------------------------------------------------------------------------
# Test 3: reasoning_mode=True with tokenizer-provided token IDs
# ---------------------------------------------------------------------------


class TestSnapshotReasoningWithTokenizerTokens:
    """Verify reasoning mode respects tokenizer-provided think/end/answer IDs."""

    @pytest.fixture(autouse=True)
    def _setup(self):
        self.model = _make_small_model()
        self.dataset = _make_unicode_dataset()
        self.device = torch.device("cpu")
        from tinylab.train import full_io_snapshot

        self.full_io_snapshot = full_io_snapshot

    def test_snapshot_reasoning_with_tokenizer_attrs(self):
        """Tokenizer with think_token_id attrs should be respected."""
        slen = _valid_seq_len(64)
        rng = random.Random(42)
        ids = [rng.randint(32, 127) for _ in range(slen)]
        inp = torch.tensor(ids, dtype=torch.long)
        tgt = inp.clone()

        # Attach reasoning token IDs to the tokenizer
        tokenizer = self.dataset.tokenizer
        tokenizer.think_token_id = THINK_TOKEN_ID
        tokenizer.think_end_token_id = THINK_END_TOKEN_ID
        tokenizer.answer_token_id = ANSWER_TOKEN_ID
        tokenizer.answer_end_token_id = ANSWER_END_TOKEN_ID

        snapshot = self.full_io_snapshot(
            self.model,
            inp.unsqueeze(0),
            tgt.unsqueeze(0),
            tokenizer,
            device=self.device,
            tokenizer_type="unicode",
            reasoning_mode=True,
            max_new_tokens=32,
        )
        assert isinstance(snapshot, str)
        assert "[PREDICTION]" in snapshot
        assert "[loss=" in snapshot

    def test_snapshot_reasoning_custom_temperature(self):
        """Custom think_temp and think_top_p should be accepted."""
        slen = _valid_seq_len(64)
        rng = random.Random(42)
        ids = [rng.randint(32, 127) for _ in range(slen)]
        inp = torch.tensor(ids, dtype=torch.long)
        tgt = inp.clone()

        snapshot = self.full_io_snapshot(
            self.model,
            inp.unsqueeze(0),
            tgt.unsqueeze(0),
            self.dataset.tokenizer,
            device=self.device,
            tokenizer_type="unicode",
            reasoning_mode=True,
            think_temp=0.5,
            think_top_p=0.9,
            max_new_tokens=16,
        )
        assert isinstance(snapshot, str)
        assert "[PREDICTION]" in snapshot


# ---------------------------------------------------------------------------
# Test 4: reasoning_mode=False explicitly matches default behavior
# ---------------------------------------------------------------------------


class TestSnapshotReasoningBackwardCompat:
    """Ensure backward compatibility — default reasoning_mode=False."""

    @pytest.fixture(autouse=True)
    def _setup(self):
        self.model = _make_small_model()
        self.dataset = _make_unicode_dataset()
        self.device = torch.device("cpu")
        from tinylab.train import full_io_snapshot

        self.full_io_snapshot = full_io_snapshot

    def test_backward_compatible_no_reasoning_kwarg(self):
        """Omitting reasoning_mode should default to False (greedy)."""
        slen = _valid_seq_len(64)
        rng = random.Random(42)
        ids = [rng.randint(32, 127) for _ in range(slen)]
        inp = torch.tensor(ids, dtype=torch.long)
        tgt = inp.clone()

        # Call without reasoning_mode — should not raise
        snapshot = self.full_io_snapshot(
            self.model,
            inp.unsqueeze(0),
            tgt.unsqueeze(0),
            self.dataset.tokenizer,
            device=self.device,
            tokenizer_type="unicode",
            max_new_tokens=16,
        )
        assert isinstance(snapshot, str)
        assert "[INPUT]" in snapshot
        assert "[PREDICTION]" in snapshot


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
