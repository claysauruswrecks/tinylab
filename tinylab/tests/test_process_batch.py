"""Tests for TokenizedDataset._process_batch message extraction.

Covers LC format rows (problem/solution/answer dicts), plain strings,
and edge cases. Uses short seq_length so formatted output fits in one
sequence.
"""

from __future__ import annotations

import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).parents[1]))

import pytest

from tinylab.data.special_tokens import SPECIAL_TOKEN_PUA


class TestProcessBatch:
    """Verify _process_batch handles different input formats."""

    def _make_ds(self, seq_length=32):
        from tinylab.data.dataset import TokenizedDataset
        return TokenizedDataset(
            seq_length=seq_length,
            vocab_size=16384,
            tokenizer_type="unicode",
            data_source="arithmetic",
            seed=42,
            num_samples=1,
            window=128,
        )

    def test_process_batch_lc_format_with_all_keys(self):
        """_process_batch formats LC rows with problem/solution/answer."""
        ds = self._make_ds(seq_length=32)
        ds._buffer = []  # reset buffer
        batch_texts = [{
            "problem": "What is 3+4?",
            "solution": "3 plus 4 equals 7.",
            "answer": "7",
        }]
        results = list(ds._process_batch(batch_texts))
        assert len(results) > 0
        assert results[0].shape == (32,)
        # PUA markers are encoded as 4-byte sequences: [243, 176, 128, LAST]
        # turn:user:start = [243, 176, 128, 128]
        ids = results[0].tolist()
        assert ids[0:4] == [243, 176, 128, 128], "First marker should be turn:user:start"

    def test_process_batch_lc_format_missing_answer(self):
        """_process_batch handles LC rows missing 'answer' key."""
        ds = self._make_ds(seq_length=32)
        ds._buffer = []
        batch_texts = [{
            "problem": "What is 3+4?",
            "solution": "3 plus 4 equals 7.",
        }]
        results = list(ds._process_batch(batch_texts))
        assert len(results) > 0

    def test_process_batch_lc_format_missing_solution(self):
        """_process_batch handles LC rows missing 'solution' key."""
        ds = self._make_ds(seq_length=32)
        ds._buffer = []
        batch_texts = [{
            "problem": "What is 3+4?",
            "answer": "7",
        }]
        results = list(ds._process_batch(batch_texts))
        assert len(results) > 0

    def test_process_batch_plain_string(self):
        """_process_batch handles plain strings (no dict)."""
        ds = self._make_ds(seq_length=32)
        ds._buffer = []
        text = "hello world " * 20
        results = list(ds._process_batch([text]))
        assert len(results) > 0
        assert all(0 <= t < 16384 for t in results[0].tolist())

    def test_process_batch_empty_batch(self):
        """_process_batch returns nothing for empty batch."""
        ds = self._make_ds()
        results = list(ds._process_batch([]))
        assert len(results) == 0

    def test_process_batch_multiple_lc_rows(self):
        """_process_batch handles a batch of LC rows."""
        ds = self._make_ds(seq_length=32)
        ds._buffer = []
        batch_texts = [
            {"problem": "Q1", "solution": "S1", "answer": "A1"},
            {"problem": "Q2", "solution": "S2", "answer": "A2"},
            {"problem": "Q3", "solution": "S3", "answer": "A3"},
        ]
        results = list(ds._process_batch(batch_texts))
        assert len(results) >= 2  # 3 LC rows * ~28 tokens each / 32 = at least 2

    def test_process_batch_lc_marker_sequence(self):
        """LC formatted output has correct PUA marker token sequence."""
        ds = self._make_ds(seq_length=32)
        ds._buffer = []
        batch_texts = [{
            "problem": "Q",
            "solution": "S",
            "answer": "A",
        }]
        results = list(ds._process_batch(batch_texts))
        assert len(results) > 0
        ids = results[0].tolist()
        # turn:user:start = [243, 176, 128, 128]
        assert ids[0:4] == [243, 176, 128, 128]
        # Find turn:assistant:start = [243, 176, 128, 129]
        ta_pos = None
        for i in range(len(ids) - 3):
            if ids[i:i+4] == [243, 176, 128, 129]:
                ta_pos = i
                break
        assert ta_pos is not None, "turn:assistant:start marker not found"
