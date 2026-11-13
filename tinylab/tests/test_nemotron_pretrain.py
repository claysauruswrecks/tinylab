"""Tests for NemotronPretrainDataset module-level API.

Covers PRETRAIN_CONFIGS, aliases, and factory functions.
Dataset instantiation tests are skipped to avoid network calls.
"""

from __future__ import annotations

import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).parents[1]))

import pytest
import torch
from unittest.mock import patch, MagicMock


class TestNemotronPretrainModule:
    """Verify NemotronPretrainDataset module-level API."""

    def test_import(self):
        from tinylab.data.nemotron_datasets import NemotronPretrainDataset
        assert NemotronPretrainDataset is not None

    def test_pretrain_configs_count(self):
        """PRETRAIN_CONFIGS has 4 configs (Code-Concepts missing)."""
        from tinylab.data.nemotron_datasets import PRETRAIN_CONFIGS
        assert len(PRETRAIN_CONFIGS) == 4

    def test_pretrain_configs_values(self):
        """PRETRAIN_CONFIGS has the expected config names."""
        from tinylab.data.nemotron_datasets import PRETRAIN_CONFIGS
        expected = {
            "Nemotron-Pretraining-Formal-Logic",
            "Nemotron-Pretraining-Economics",
            "Nemotron-Pretraining-Multiple-Choice",
            "Nemotron-Pretraining-Unconditional-Algorithmic",
        }
        assert set(PRETRAIN_CONFIGS) == expected

    def test_code_concepts_missing_from_configs(self):
        """Code-Concepts exists in HF but is NOT in PRETRAIN_CONFIGS.

        Regression guard: HF has 5 configs but PRETRAIN_CONFIGS has 4.
        """
        from tinylab.data.nemotron_datasets import PRETRAIN_CONFIGS
        expected_configs = {
            "Nemotron-Pretraining-Formal-Logic",
            "Nemotron-Pretraining-Economics",
            "Nemotron-Pretraining-Multiple-Choice",
            "Nemotron-Pretraining-Unconditional-Algorithmic",
            "Nemotron-Pretraining-Code-Concepts",
        }
        actual = set(PRETRAIN_CONFIGS)
        missing = expected_configs - actual
        assert missing == {"Nemotron-Pretraining-Code-Concepts"}, (
            f"Expected Code-Concepts to be missing, found: {missing}"
        )

    def test_is_nemotron_pretrain_aliases(self):
        """is_nemotron_pretrain recognizes all aliases."""
        from tinylab.data.nemotron_datasets import (
            _NEMOTRON_PRETRAIN_ALIASES,
            is_nemotron_pretrain,
        )
        for alias in _NEMOTRON_PRETRAIN_ALIASES:
            assert is_nemotron_pretrain(alias)
        assert not is_nemotron_pretrain("some/other/dataset")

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
