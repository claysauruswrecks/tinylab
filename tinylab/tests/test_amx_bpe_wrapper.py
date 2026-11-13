"""Tests for AMX BPE tokenizer wrapper.

Covers wrapper creation, encoding, token_to_id, and repr.
Skipped if the AMX tokenizer JSON file is missing.
"""

from __future__ import annotations

import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).parents[1]))

from pathlib import Path

import pytest


class TestAmxBpeWrapper:
    """Verify AMX BPE tokenizer wrapper behavior."""

    @pytest.fixture
    def amx_tokenizer_path(self):
        # tests/ -> tinylab/ -> tinylab/data/tokenizer/
        return Path(__file__).parents[1] / "data" / "tokenizer" / "amx-v1-16k-bpe.json"

    def test_wrapper_imports(self):
        from tinylab.data.dataset import TokenizedDataset
        assert TokenizedDataset is not None

    def test_amx_tokenizer_file_exists(self, amx_tokenizer_path):
        """AMX tokenizer file should exist for tests to run."""
        assert amx_tokenizer_path.exists(), f"AMX tokenizer not found at {amx_tokenizer_path}"

    @pytest.mark.skipif(
        not (Path(__file__).parents[1] / "data" / "tokenizer" / "amx-v1-16k-bpe.json").exists(),
        reason="AMX tokenizer file not found",
    )
    def test_amx_wrapper_creation(self):
        """Creating a TokenizedDataset with amx_bpe loads the wrapper."""
        from tinylab.data.dataset import TokenizedDataset
        ds = TokenizedDataset(
            seq_length=64,
            vocab_size=16384,
            tokenizer_type="amx_bpe",
            data_source="arithmetic",
            seed=42,
            num_samples=1,
            window=128,
        )
        assert ds.tokenizer is not None
        assert hasattr(ds.tokenizer, "vocab_size")
        assert ds.tokenizer.vocab_size == 16384

    @pytest.mark.skipif(
        not (Path(__file__).parents[1] / "data" / "tokenizer" / "amx-v1-16k-bpe.json").exists(),
        reason="AMX tokenizer file not found",
    )
    def test_amx_wrapper_encode(self):
        """AMX wrapper encodes text to token IDs."""
        from tinylab.data.dataset import TokenizedDataset
        ds = TokenizedDataset(
            seq_length=64,
            vocab_size=16384,
            tokenizer_type="amx_bpe",
            data_source="arithmetic",
            seed=42,
            num_samples=1,
            window=128,
        )
        result = ds.tokenizer(["hello"])
        assert "input_ids" in result
        assert len(result["input_ids"]) == 1
        assert len(result["input_ids"][0]) > 0

    @pytest.mark.skipif(
        not (Path(__file__).parents[1] / "data" / "tokenizer" / "amx-v1-16k-bpe.json").exists(),
        reason="AMX tokenizer file not found",
    )
    def test_amx_wrapper_token_to_id(self):
        """AMX wrapper token_to_id returns integer or None."""
        from tinylab.data.dataset import TokenizedDataset
        ds = TokenizedDataset(
            seq_length=64,
            vocab_size=16384,
            tokenizer_type="amx_bpe",
            data_source="arithmetic",
            seed=42,
            num_samples=1,
            window=128,
        )
        tid = ds.tokenizer.token_to_id("hello")
        assert tid is None or isinstance(tid, int)

    @pytest.mark.skipif(
        not (Path(__file__).parents[1] / "data" / "tokenizer" / "amx-v1-16k-bpe.json").exists(),
        reason="AMX tokenizer file not found",
    )
    def test_amx_wrapper_repr(self):
        """AMX wrapper repr shows vocab size."""
        from tinylab.data.dataset import TokenizedDataset
        ds = TokenizedDataset(
            seq_length=64,
            vocab_size=16384,
            tokenizer_type="amx_bpe",
            data_source="arithmetic",
            seed=42,
            num_samples=1,
            window=128,
        )
        assert "AmxBpeTokenizer" in repr(ds.tokenizer)
        assert "16384" in repr(ds.tokenizer)
