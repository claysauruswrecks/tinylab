"""Tests for TokenizedDataset text column discovery logic.

Covers arithmetic, local, mathcamps (no network).
HF datasets use real cached data — fail hard if not downloaded.
"""

from __future__ import annotations

import os
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).parents[1]))

# Enable offline mode so cached datasets work without network
os.environ["HF_DATASETS_OFFLINE"] = "1"

import pytest


class TestFindTextColumn:
    """Verify text column detection for each data source."""

    def test_arithmetic_returns_text(self):
        """Arithmetic data source returns 'text'."""
        from tinylab.data.dataset import TokenizedDataset
        ds = TokenizedDataset(
            seq_length=64,
            vocab_size=16384,
            tokenizer_type="unicode",
            data_source="arithmetic",
            seed=42,
            num_samples=1,
            window=128,
        )
        assert ds.text_column == "text"

    def test_local_jsonl_returns_text(self):
        """Local data source returns 'text'."""
        from tinylab.data.dataset import TokenizedDataset
        ds = TokenizedDataset(
            seq_length=64,
            vocab_size=16384,
            tokenizer_type="unicode",
            data_source="local",
            data_file="/tmp/test.jsonl",
            seed=42,
            num_samples=1,
            window=128,
        )
        assert ds.text_column == "text"

    def test_mathcamps_returns_statement(self):
        """Mathcamps data source returns 'statement'."""
        from tinylab.data.dataset import TokenizedDataset
        ds = TokenizedDataset(
            seq_length=64,
            vocab_size=16384,
            tokenizer_type="unicode",
            data_source="mathcamps",
            seed=42,
            num_samples=1,
            window=128,
        )
        assert ds.text_column == "statement"

    def test_hf_sft_math_returns_messages(self):
        """_find_text_column returns 'messages' for Nemotron-SFT-Math-v4.

        SFT-Math has both 'problem' and 'messages' columns.
        Our explicit mapping returns 'messages' for SFT datasets so the
        model sees the full conversation with reasoning trace.
        """
        from tinylab.data.dataset import TokenizedDataset
        ds = TokenizedDataset(
            seq_length=64,
            vocab_size=16384,
            tokenizer_type="unicode",
            data_source="huggingface",
            dataset_name="nvidia/Nemotron-SFT-Math-v4",
            dataset_config=None,
            seed=42,
            num_samples=1,
            window=128,
        )
        assert ds.text_column == "messages"

    def test_hf_opencode_reasoning_returns_input(self):
        """_find_text_column returns 'input' for OpenCodeReasoning."""
        from tinylab.data.dataset import TokenizedDataset
        ds = TokenizedDataset(
            seq_length=64,
            vocab_size=16384,
            tokenizer_type="unicode",
            data_source="huggingface",
            dataset_name="nvidia/OpenCodeReasoning",
            dataset_config="split_0",
            seed=42,
            num_samples=1,
            window=128,
        )
        assert ds.text_column == "input"

    def test_hf_pretrain_returns_text(self):
        """_find_text_column returns 'text' for Nemotron pretrain."""
        from tinylab.data.dataset import TokenizedDataset
        ds = TokenizedDataset(
            seq_length=64,
            vocab_size=16384,
            tokenizer_type="unicode",
            data_source="huggingface",
            dataset_name="nvidia/Nemotron-Pretraining-Specialized-v1.1",
            dataset_config="Nemotron-Pretraining-Formal-Logic",
            seed=42,
            num_samples=1,
            window=128,
        )
        assert ds.text_column == "text"

    def test_hf_pretrain_economics_returns_text(self):
        """_find_text_column returns 'text' for Economics config."""
        from tinylab.data.dataset import TokenizedDataset
        ds = TokenizedDataset(
            seq_length=64,
            vocab_size=16384,
            tokenizer_type="unicode",
            data_source="huggingface",
            dataset_name="nvidia/Nemotron-Pretraining-Specialized-v1.1",
            dataset_config="Nemotron-Pretraining-Economics",
            seed=42,
            num_samples=1,
            window=128,
        )
        assert ds.text_column == "text"

    def test_hf_pretrain_multiple_choice_returns_text(self):
        """_find_text_column returns 'text' for Multiple-Choice config."""
        from tinylab.data.dataset import TokenizedDataset
        ds = TokenizedDataset(
            seq_length=64,
            vocab_size=16384,
            tokenizer_type="unicode",
            data_source="huggingface",
            dataset_name="nvidia/Nemotron-Pretraining-Specialized-v1.1",
            dataset_config="Nemotron-Pretraining-Multiple-Choice",
            seed=42,
            num_samples=1,
            window=128,
        )
        assert ds.text_column == "text"

    def test_hf_pretrain_unconditional_algorithmic_returns_text(self):
        """_find_text_column returns 'text' for Unconditional-Algorithmic config."""
        from tinylab.data.dataset import TokenizedDataset
        ds = TokenizedDataset(
            seq_length=64,
            vocab_size=16384,
            tokenizer_type="unicode",
            data_source="huggingface",
            dataset_name="nvidia/Nemotron-Pretraining-Specialized-v1.1",
            dataset_config="Nemotron-Pretraining-Unconditional-Algorithmic",
            seed=42,
            num_samples=1,
            window=128,
        )
        assert ds.text_column == "text"
