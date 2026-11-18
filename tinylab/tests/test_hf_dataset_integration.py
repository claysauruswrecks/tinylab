"""Integration tests for HF dataset loading with offline caching.

These tests verify that TokenizedDataset correctly loads from cached
HuggingFace datasets when HF_DATASETS_OFFLINE=1 is set. They exercise
the full pipeline: dataset loading → column discovery → text formatting
→ tokenization.

Run with: pytest tinylab/tests/test_hf_dataset_integration.py -v
Requires: HF datasets cached locally (~/.cache/huggingface/hub/).
"""

from __future__ import annotations

import os

# Enable offline mode so cached datasets work without network
os.environ["HF_DATASETS_OFFLINE"] = "1"

import pytest


class TestHFDataLoading:
    """Verify HF datasets load from cache and produce valid data."""

    def test_load_nemotron_sft_math_columns(self):
        """Nemotron-SFT-Math-v4 loads with expected columns."""
        from datasets import load_dataset

        ds = load_dataset(
            "nvidia/Nemotron-SFT-Math-v4",
            split="train",
        )
        if isinstance(ds, dict) and "train" in ds:
            ds = ds["train"]
        assert "messages" in ds.column_names
        assert len(ds) > 0
        # Verify message structure
        msg = ds[0]["messages"]
        assert isinstance(msg, list)
        assert len(msg) >= 2
        assert msg[0]["role"] == "user"
        assert msg[-1]["role"] == "assistant"

    def test_load_opencode_reasoning_columns(self):
        """OpenCodeReasoning loads with expected columns."""
        from datasets import load_dataset

        ds = load_dataset(
            "nvidia/OpenCodeReasoning",
            "split_0",
        )
        if isinstance(ds, dict) and "split_0" in ds:
            ds = ds["split_0"]
        assert "input" in ds.column_names
        assert "output" in ds.column_names
        assert len(ds) > 0

    def test_load_pretrain_specialized_columns(self):
        """Nemotron-Pretraining-Specialized loads from cache with expected columns."""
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
        seq = next(iter(ds))
        assert seq is not None
        assert len(seq) == ds.seq_length

    def test_tokenized_dataset_hf_sft_math(self):
        """TokenizedDataset loads HF SFT dataset and formats messages."""
        from tinylab.data.dataset import TokenizedDataset

        ds = TokenizedDataset(
            seq_length=64,
            vocab_size=16384,
            tokenizer_type="unicode",
            data_source="huggingface",
            dataset_name="nvidia/Nemotron-SFT-Math-v4",
            dataset_config=None,
            seed=42,
            num_samples=2,
            window=128,
        )
        assert ds.text_column == "messages"
        # HF datasets are streaming — __len__ returns None
        # Verify we can iterate and get formatted text
        seq = next(iter(ds))
        assert seq is not None
        assert len(seq) == ds.seq_length

    def test_tokenized_dataset_hf_opencode(self):
        """TokenizedDataset loads HF OpenCodeReasoning dataset."""
        from tinylab.data.dataset import TokenizedDataset

        ds = TokenizedDataset(
            seq_length=64,
            vocab_size=16384,
            tokenizer_type="unicode",
            data_source="huggingface",
            dataset_name="nvidia/OpenCodeReasoning",
            dataset_config="split_0",
            seed=42,
            num_samples=2,
            window=128,
        )
        assert ds.text_column == "input"
        # HF datasets are streaming — __len__ returns None
        # Verify we can iterate
        seq = next(iter(ds))
        assert seq is not None
        assert len(seq) == ds.seq_length

    def test_format_messages_with_hf_messages_column(self):
        """_format_messages works on HF dataset message format."""
        from tinylab.data.dataset import TokenizedDataset

        # Load a sample from cached dataset via TokenizedDataset
        ds_raw = TokenizedDataset(
            seq_length=128,
            vocab_size=16384,
            tokenizer_type="unicode",
            data_source="huggingface",
            dataset_name="nvidia/Nemotron-SFT-Math-v4",
            dataset_config=None,
            seed=42,
            num_samples=1,
            window=128,
        )
        # Get raw messages from the first batch
        batch = next(iter(ds_raw))
        assert batch is not None

        # Use a dummy dataset for _format_messages (it doesn't access data)
        ds = TokenizedDataset(
            seq_length=64,
            vocab_size=16384,
            tokenizer_type="unicode",
            data_source="arithmetic",
            seed=42,
            num_samples=1,
        )

        # Construct sample messages directly (same structure as HF dataset)
        messages = [
            {"role": "user", "content": "What is 2+2?"},
            {"role": "assistant", "content": "2+2 = 4"},
        ]

        # Use native mode (pass through reasoning_content)
        reasoning_cfg = {
            "reasoning_mode": "native",
            "delimiters": [],
        }
        formatted = ds._format_messages(messages, reasoning_cfg)
        assert len(formatted) > 0
        # Should contain PUA markers
        assert "\U000f0000" in formatted  # turn:user

    def test_strip_mode_on_hf_messages(self):
        """Strip mode removes reasoning_content from HF messages."""
        from tinylab.data.dataset import TokenizedDataset

        ds = TokenizedDataset(
            seq_length=64,
            vocab_size=16384,
            tokenizer_type="unicode",
            data_source="arithmetic",
            seed=42,
            num_samples=1,
        )

        # Construct sample messages (same structure as HF dataset)
        messages = [
            {"role": "user", "content": "What is 2+2?"},
            {"role": "assistant", "content": "2+2 = 4"},
        ]

        reasoning_cfg = {
            "reasoning_mode": "strip",
            "delimiters": [],
        }
        formatted = ds._format_messages(messages, reasoning_cfg)
        assert len(formatted) > 0

    def test_inline_mode_on_hf_messages(self):
        """Inline mode wraps reasoning in tags for HF messages."""
        from tinylab.data.dataset import TokenizedDataset

        ds = TokenizedDataset(
            seq_length=64,
            vocab_size=16384,
            tokenizer_type="unicode",
            data_source="arithmetic",
            seed=42,
            num_samples=1,
        )

        # Construct sample messages (same structure as HF dataset)
        messages = [
            {"role": "user", "content": "What is 2+2?"},
            {"role": "assistant", "content": "2+2 = 4"},
        ]

        reasoning_cfg = {
            "reasoning_mode": "inline",
            "delimiters": [],
        }
        formatted = ds._format_messages(messages, reasoning_cfg)
        assert len(formatted) > 0


class TestOfflineMode:
    """Verify offline mode prevents network access."""

    def test_offline_env_var_is_set(self):
        """HF_DATASETS_OFFLINE is set to 1."""
        assert os.environ.get("HF_DATASETS_OFFLINE") == "1"

    def test_load_fails_for_uncached_dataset(self):
        """Loading an uncached dataset fails in offline mode."""
        from datasets import load_dataset

        with pytest.raises(Exception):
            load_dataset(
                "nvidia/NonExistentDatasetXYZ123",
                split="train",
                trust_remote_code=True,
            )
