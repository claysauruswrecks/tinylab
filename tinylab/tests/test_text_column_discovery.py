"""Tests for TokenizedDataset text column discovery logic.

Covers arithmetic, local, mathcamps (no network).
HF column discovery is tested via unit logic, not live datasets.
"""

from __future__ import annotations

import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).parents[1]))

import pytest
from unittest.mock import patch, MagicMock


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

    def test_hf_column_discovery_messages(self):
        """_find_text_column returns 'messages' when dataset has 'messages'."""
        from tinylab.data.dataset import TokenizedDataset

        mock_sample = {"messages": [...], "extra": "col"}

        def mock_load_dataset(*args, **kwargs):
            mock_ds = MagicMock()
            mock_iter = iter([mock_sample])
            mock_ds.__getitem__ = MagicMock(return_value=mock_iter)
            return mock_ds

        with patch("datasets.load_dataset", side_effect=mock_load_dataset):
            ds = TokenizedDataset(
                seq_length=64,
                vocab_size=16384,
                tokenizer_type="unicode",
                data_source="huggingface",
                dataset_name="nvidia/Nemotron-SFT-Math-v4",
                seed=42,
                num_samples=1,
                window=128,
            )
            assert ds.text_column == "messages"

    def test_hf_column_discovery_input(self):
        """_find_text_column returns 'input' for OpenCodeReasoning."""
        from tinylab.data.dataset import TokenizedDataset

        mock_sample = {"input": "code here", "other": "col"}

        def mock_load_dataset(*args, **kwargs):
            mock_ds = MagicMock()
            mock_iter = iter([mock_sample])
            mock_ds.__getitem__ = MagicMock(return_value=mock_iter)
            return mock_ds

        with patch("datasets.load_dataset", side_effect=mock_load_dataset):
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

    def test_hf_column_discovery_pretrain_returns_text(self):
        """_find_text_column returns 'text' for Nemotron pretrain."""
        from tinylab.data.dataset import TokenizedDataset

        mock_sample = {"text": "formal logic content"}

        def mock_load_dataset(*args, **kwargs):
            mock_ds = MagicMock()
            mock_iter = iter([mock_sample])
            mock_ds.__getitem__ = MagicMock(return_value=mock_iter)
            return mock_ds

        with patch("datasets.load_dataset", side_effect=mock_load_dataset):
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

    def test_hf_column_discovery_problem_priority(self):
        """_find_text_column returns 'problem' when both problem and text exist."""
        from tinylab.data.dataset import TokenizedDataset

        mock_sample = {"problem": "Q", "solution": "S", "text": "fallback"}

        def mock_load_dataset(*args, **kwargs):
            mock_ds = MagicMock()
            mock_iter = iter([mock_sample])
            mock_ds.__getitem__ = MagicMock(return_value=mock_iter)
            return mock_ds

        with patch("datasets.load_dataset", side_effect=mock_load_dataset):
            ds = TokenizedDataset(
                seq_length=64,
                vocab_size=16384,
                tokenizer_type="unicode",
                data_source="huggingface",
                dataset_name="some/dataset",
                seed=42,
                num_samples=1,
                window=128,
            )
            assert ds.text_column == "problem"

    def test_hf_column_discovery_fallback_chain(self):
        """_find_text_column tries messages, input, text, content, etc."""
        from tinylab.data.dataset import TokenizedDataset

        for col_name in ("messages", "input", "text", "content", "message",
                         "dialogue", "summary"):
            mock_sample = {col_name: "data", "other": "col"}

            def mock_load_dataset(*args, **kwargs):
                mock_ds = MagicMock()
                mock_iter = iter([mock_sample])
                mock_ds.__getitem__ = MagicMock(return_value=mock_iter)
                return mock_ds

            with patch("datasets.load_dataset", side_effect=mock_load_dataset):
                ds = TokenizedDataset(
                    seq_length=64,
                    vocab_size=16384,
                    tokenizer_type="unicode",
                    data_source="huggingface",
                    dataset_name="some/dataset",
                    seed=42,
                    num_samples=1,
                    window=128,
                )
                assert ds.text_column == col_name, (
                    f"Expected {col_name}, got {ds.text_column}"
                )

    def test_hf_column_discovery_raises_on_missing(self):
        """_find_text_column raises ValueError when no known column exists."""
        from tinylab.data.dataset import TokenizedDataset

        mock_sample = {"random_col": "value"}

        def mock_load_dataset(*args, **kwargs):
            mock_ds = MagicMock()
            mock_iter = iter([mock_sample])
            mock_ds.__getitem__ = MagicMock(return_value=mock_iter)
            return mock_ds

        with pytest.raises(ValueError, match="Cannot find text column"):
            with patch("datasets.load_dataset", side_effect=mock_load_dataset):
                TokenizedDataset(
                    seq_length=64,
                    vocab_size=16384,
                    tokenizer_type="unicode",
                    data_source="huggingface",
                    dataset_name="some/dataset",
                    seed=42,
                    num_samples=1,
                    window=128,
                )
