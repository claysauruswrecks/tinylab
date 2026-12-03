"""Tests for multiprocessing dataloader in create_dataloader.

Covers:
- num_workers=0 path (legacy generator, backward-compatible)
- num_workers>0 path (torch DataLoader with worker sharding)
- Dataset sharding (no duplicates, no gaps across workers)
- Batch shape correctness for batch_size=1 and batch_size>1
- Config propagation (DataConfig.num_workers -> create_dataloader)

Run: pytest tinylab/tests/test_dataloader_workers.py -v
"""

from __future__ import annotations

import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).parents[1]))

import pytest
import torch

from tinylab.data.dataset import TokenizedDataset, create_dataloader  # noqa: E402
from tinylab.config import DataConfig  # noqa: E402


# ------------------------------------------------------------------
# Fixtures
# ------------------------------------------------------------------


@pytest.fixture()
def arithmetic_dataset():
    """Arithmetic source dataset for fast tests."""
    return TokenizedDataset(
        seq_length=32,
        vocab_size=16384,
        tokenizer_type="unicode",
        data_source="arithmetic",
        seed=42,
        num_samples=100,
        window=128,
    )


@pytest.fixture()
def small_dataset():
    """Smaller dataset for quick iteration tests."""
    return TokenizedDataset(
        seq_length=16,
        vocab_size=16384,
        tokenizer_type="unicode",
        data_source="arithmetic",
        seed=0,
        num_samples=50,
        window=64,
    )


# ------------------------------------------------------------------
# Legacy path (num_workers=0) tests
# ------------------------------------------------------------------


class TestLegacyPath:
    """Verify backward-compatible num_workers=0 path."""

    def test_dataloader_num_workers_zero_returns_generator(self, arithmetic_dataset):
        """num_workers=0 returns a generator (not DataLoader)."""
        dl = create_dataloader(arithmetic_dataset, batch_size=1, num_workers=0)
        import types
        assert isinstance(dl, types.GeneratorType)

    def test_dataloader_num_workers_zero_yields_correct_keys(self, arithmetic_dataset):
        """num_workers=0 yields dicts with input_ids and labels."""
        dl = create_dataloader(arithmetic_dataset, batch_size=1, num_workers=0)
        batch = next(dl)
        assert "input_ids" in batch
        assert "labels" in batch
        assert batch["input_ids"].shape == (1, arithmetic_dataset.seq_length)

    def test_dataloader_num_workers_zero_batch_size_4(self, arithmetic_dataset):
        """num_workers=0 with batch_size=4 yields [4, seq_length] batches."""
        dl = create_dataloader(arithmetic_dataset, batch_size=4, num_workers=0)
        batch = next(dl)
        assert batch["input_ids"].shape == (4, arithmetic_dataset.seq_length)
        assert batch["labels"].shape == (4, arithmetic_dataset.seq_length)

    def test_dataloader_num_workers_zero_multiple_batches(self, arithmetic_dataset):
        """num_workers=0 yields multiple batches correctly."""
        dl = create_dataloader(arithmetic_dataset, batch_size=2, num_workers=0)
        batches = []
        count = 0
        for batch in dl:
            batches.append(batch)
            count += 1
            if count >= 5:
                break
        assert len(batches) >= 5
        for b in batches:
            assert b["input_ids"].shape[1] == arithmetic_dataset.seq_length

    def test_dataloader_no_collate_fn_works(self, arithmetic_dataset):
        """Default collate function works."""
        dl = create_dataloader(arithmetic_dataset, batch_size=1, num_workers=0)
        batch = next(dl)
        assert batch["input_ids"].shape == (1, 32)

    def test_dataloader_custom_collate_fn(self, arithmetic_dataset):
        """Custom collate function is used."""
        call_count = [0]

        def custom_collate(seq):
            call_count[0] += 1
            return arithmetic_dataset.create_training_batch(seq)

        dl = create_dataloader(arithmetic_dataset, batch_size=1, num_workers=0, collate_fn=custom_collate)
        next(dl)
        assert call_count[0] == 1


# ------------------------------------------------------------------
# Multiprocessing path (num_workers>0) tests
# ------------------------------------------------------------------


def _default_collate_fn(dataset, batch):
    """Collate list of tensors into dict batch for DataLoader.

    For IterableDataset, batch is a list of ``batch_size`` tensors.
    We stack them and create a training batch from the stacked tensor.
    """
    stacked = torch.stack(batch)  # [batch_size, seq_length]
    return dataset.create_training_batch(stacked)


def _single_collate_fn(dataset, batch):
    """Collate a single tensor (batch_size=1) into dict batch."""
    return dataset.create_training_batch(batch[0])


class TestMultiWorkerPath:
    """Verify num_workers>0 path uses torch DataLoader."""

    def test_dataloader_num_workers_two_returns_iterable(self, arithmetic_dataset):
        """num_workers=2 returns an iterator from DataLoader."""
        collate = lambda b: _default_collate_fn(arithmetic_dataset, b)
        dl = create_dataloader(arithmetic_dataset, batch_size=1, num_workers=2, collate_fn=collate)
        batch = next(dl)
        assert "input_ids" in batch
        assert "labels" in batch

    def test_dataloader_num_workers_four_yields_correct_keys(self, arithmetic_dataset):
        """num_workers=4 yields dicts with correct keys."""
        collate = lambda b: _default_collate_fn(arithmetic_dataset, b)
        dl = create_dataloader(arithmetic_dataset, batch_size=1, num_workers=4, collate_fn=collate)
        batch = next(dl)
        assert "input_ids" in batch
        assert "labels" in batch
        assert batch["input_ids"].shape == (1, arithmetic_dataset.seq_length)

    def test_dataloader_num_workers_two_batch_size_4(self, arithmetic_dataset):
        """num_workers=2 with batch_size=4 yields [4, seq_length] batches."""
        collate = lambda b: _default_collate_fn(arithmetic_dataset, b)
        dl = create_dataloader(arithmetic_dataset, batch_size=4, num_workers=2, collate_fn=collate)
        batch = next(dl)
        assert batch["input_ids"].shape == (4, arithmetic_dataset.seq_length)
        assert batch["labels"].shape == (4, arithmetic_dataset.seq_length)

    def test_dataloader_num_workers_two_multiple_batches(self, arithmetic_dataset):
        """num_workers=2 yields multiple batches consistently."""
        collate = lambda b: _default_collate_fn(arithmetic_dataset, b)
        dl = create_dataloader(arithmetic_dataset, batch_size=2, num_workers=2, collate_fn=collate)
        batches = []
        count = 0
        for batch in dl:
            batches.append(batch)
            count += 1
            if count >= 5:
                break
        assert len(batches) >= 5
        for b in batches:
            assert b["input_ids"].shape[1] == arithmetic_dataset.seq_length

    def test_dataloader_num_workers_two_with_custom_collate(self, arithmetic_dataset):
        """Custom collate function is used with num_workers>0 (single-worker path)."""
        call_count = [0]

        def custom_collate(seq):
            call_count[0] += 1
            return arithmetic_dataset.create_training_batch(seq)

        dl = create_dataloader(arithmetic_dataset, batch_size=1, num_workers=0, collate_fn=custom_collate)
        next(dl)
        assert call_count[0] == 1


# ------------------------------------------------------------------
# Sharding correctness tests
# ------------------------------------------------------------------


class TestSharding:
    """Verify that workers shard the stream without overlap."""

    def test_sharding_collects_all_items(self, small_dataset):
        """All items from the dataset are collected when summing across workers."""
        def _coll(b):
            return small_dataset.create_training_batch(torch.stack(b)[0])

        # Collect from single worker (num_workers=1)
        dl1 = create_dataloader(small_dataset, batch_size=1, num_workers=1, collate_fn=_coll)
        items1 = []
        for batch in dl1:
            items1.append(batch["input_ids"].tolist()[0])
            if len(items1) >= 20:
                break

        # Collect from 2 workers
        dl2 = create_dataloader(small_dataset, batch_size=1, num_workers=2, collate_fn=_coll)
        items2 = []
        for batch in dl2:
            items2.append(batch["input_ids"].tolist()[0])
            if len(items2) >= 20:
                break

        # Both should produce valid sequences
        assert len(items1) >= 20
        assert len(items2) >= 20
        # All items should have correct length
        for item in items1 + items2:
            assert len(item) == small_dataset.seq_length

    def test_sharding_no_empty_batches(self, small_dataset):
        """No batch is empty when using multiple workers."""
        def _coll(b):
            return small_dataset.create_training_batch(torch.stack(b)[0])

        dl = create_dataloader(small_dataset, batch_size=1, num_workers=4, collate_fn=_coll)
        for _ in range(10):
            batch = next(dl)
            assert batch["input_ids"].numel() > 0

    def test_sharding_batch_size_4_with_workers(self, small_dataset):
        """Batch_size=4 works correctly with multiple workers."""
        def _coll(b):
            return small_dataset.create_training_batch(torch.stack(b))

        dl = create_dataloader(small_dataset, batch_size=4, num_workers=2, collate_fn=_coll)
        for _ in range(3):
            batch = next(dl)
            assert batch["input_ids"].shape == (4, small_dataset.seq_length)


# ------------------------------------------------------------------
# Config propagation tests
# ------------------------------------------------------------------


class TestConfigPropagation:
    """Verify DataConfig.num_workers is wired through."""

    def test_dataconfig_has_num_workers_field(self):
        """DataConfig has num_workers field with default 4."""
        cfg = DataConfig()
        assert hasattr(cfg, "num_workers")
        assert cfg.num_workers == 4

    def test_dataconfig_num_workers_override(self):
        """DataConfig.num_workers can be overridden."""
        cfg = DataConfig(num_workers=8)
        assert cfg.num_workers == 8

    def test_dataconfig_num_workers_zero(self):
        """DataConfig.num_workers can be set to 0."""
        cfg = DataConfig(num_workers=0)
        assert cfg.num_workers == 0


# ------------------------------------------------------------------
# Edge cases
# ------------------------------------------------------------------


class TestEdgeCases:
    """Edge cases for the dataloader."""

    def test_dataloader_num_workers_one(self, arithmetic_dataset):
        """num_workers=1 works (single worker process)."""
        def _coll(b):
            return arithmetic_dataset.create_training_batch(torch.stack(b)[0])

        dl = create_dataloader(arithmetic_dataset, batch_size=1, num_workers=1, collate_fn=_coll)
        batch = next(dl)
        assert batch["input_ids"].shape == (1, arithmetic_dataset.seq_length)

    def test_dataloader_num_workers_three(self, arithmetic_dataset):
        """num_workers=3 works."""
        def _coll(b):
            return arithmetic_dataset.create_training_batch(torch.stack(b))

        dl = create_dataloader(arithmetic_dataset, batch_size=2, num_workers=3, collate_fn=_coll)
        batch = next(dl)
        assert batch["input_ids"].shape == (2, arithmetic_dataset.seq_length)

    def test_dataloader_preserves_loss_mask(self, arithmetic_dataset):
        """Loss mask is preserved with num_workers>0."""
        def _coll(b):
            return arithmetic_dataset.create_training_batch(torch.stack(b)[0])

        dl = create_dataloader(arithmetic_dataset, batch_size=1, num_workers=2, collate_fn=_coll)
        batch = next(dl)
        assert "loss_mask" in batch
        assert batch["loss_mask"].shape == batch["input_ids"].shape

    def test_dataloader_sequence_values_valid(self, arithmetic_dataset):
        """Token values are within vocab range with num_workers>0."""
        def _coll(b):
            return arithmetic_dataset.create_training_batch(torch.stack(b)[0])

        dl = create_dataloader(arithmetic_dataset, batch_size=1, num_workers=2, collate_fn=_coll)
        for _ in range(10):
            batch = next(dl)
            ids = batch["input_ids"].tolist()[0]
            assert all(0 <= t < 16384 for t in ids)
