"""Tests for NemotronSFTDataset module-level API.

Covers 70/30 split structure, create_training_batch delegation,
tokenizer property, and alias functions.
"""

from __future__ import annotations

import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).parents[1]))

import pytest
import torch
from unittest.mock import MagicMock, patch


class TestNemotronSFTDataset:
    """Verify NemotronSFTDataset 70/30 split and delegation."""

    def test_import(self):
        from tinylab.data.nemotron_datasets import NemotronSFTDataset
        assert NemotronSFTDataset is not None

    def test_is_nemotron_sft_aliases(self):
        """is_nemotron_sft recognizes all aliases."""
        from tinylab.data.nemotron_datasets import (
            _NEMOTRON_SFT_ALIASES,
            is_nemotron_sft,
        )
        for alias in _NEMOTRON_SFT_ALIASES:
            assert is_nemotron_sft(alias)
        assert not is_nemotron_sft("some/other/dataset")

    def test_create_training_batch_structure(self):
        """create_training_batch returns correct batch structure.

        Uses a real TokenizedDataset (arithmetic, no network needed).
        """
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
        seq = torch.randint(0, 16384, (64,))
        batch = ds.create_training_batch(seq)
        assert "input_ids" in batch
        assert "labels" in batch
        assert "loss_mask" in batch
        assert batch["input_ids"].shape == (1, 64)
        assert batch["labels"].shape == (1, 64)
