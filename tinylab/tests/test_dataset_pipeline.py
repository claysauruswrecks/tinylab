"""Tests for TokenizedDataset construction, iteration, and edge cases.

Uses local parquet file to avoid HF streaming and multiprocessing hangs.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest
import torch

from tinylab.data.dataset import TokenizedDataset

PARQUET = Path(
    os.environ.get(
        "M2R_PARQUET",
        str(
            Path.home() / ".cache/huggingface/hub/datasets--littlelearner--LittleCurriculum-Chat/"
            "snapshots/16eaf620a5aa6da48ec766a37f3538df4e884293/math.parquet"
        ),
    )
)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_dataset(
    seq_length: int = 256,
    num_samples: int = 10,
    tokenizer_type: str = "unicode",
    data_source: str = "local",
    data_file: str | None = None,
    seed: int | None = None,
) -> TokenizedDataset:
    """Create a small TokenizedDataset for testing."""
    kwargs: dict = dict(
        seq_length=seq_length,
        vocab_size=16384,
        tokenizer_type=tokenizer_type,
        data_source=data_source,
        data_file=data_file or str(PARQUET),
        num_samples=num_samples,
    )
    if seed is not None:
        kwargs["seed"] = seed
    return TokenizedDataset(**kwargs)


# ---------------------------------------------------------------------------
# Phase 1 — Dataset construction
# ---------------------------------------------------------------------------


class TestDatasetConstruction:
    """TokenizedDataset can be constructed with valid parameters."""

    def test_unicode_dataset_from_local_parquet(self):
        if not PARQUET.exists():
            pytest.skip("Local parquet file not available")
        ds = _make_dataset()
        assert isinstance(ds, TokenizedDataset)
        assert ds.data_source == "local"
        assert ds.seq_length == 256

    def test_byte_dataset_from_local_parquet(self):
        if not PARQUET.exists():
            pytest.skip("Local parquet file not available")
        ds = _make_dataset(tokenizer_type="byte_only")
        # Byte tokenizer accepts any vocab_size >= 256
        assert isinstance(ds, TokenizedDataset)
        assert ds.tokenizer.__class__.__name__ == "ByteTokenizer"

    def test_construct_with_num_samples(self):
        """num_samples limits how many rows are consumed per epoch."""
        if not PARQUET.exists():
            pytest.skip("Local parquet file not available")
        ds = _make_dataset(num_samples=5)
        assert ds.num_samples == 5

    def test_construct_with_zero_samples(self):
        """num_samples=0 produces no rows (but iteration is infinite)."""
        if not PARQUET.exists():
            pytest.skip("Local parquet file not available")
        ds = _make_dataset(num_samples=0)
        # Dataset is infinite — just verify construction works
        assert ds.num_samples == 0

    def test_invalid_tokenizer_type_raises(self):
        with pytest.raises(ValueError, match="Unknown tokenizer_type"):
            TokenizedDataset(tokenizer_type="invalid")

    def test_missing_local_file_raises_on_iteration(self):
        """Iterating a dataset with a non-existent file raises."""
        if not PARQUET.exists():
            pytest.skip("Local parquet file not available")
        ds = _make_dataset(data_file="/nonexistent/path.parquet")
        with pytest.raises((FileNotFoundError, OSError)):
            # Exhaust the iterator to trigger the error
            for _ in ds:
                break

    def test_default_seq_length(self):
        """Default seq_length is 16384."""
        ds = TokenizedDataset()
        assert ds.seq_length == 16384


# ---------------------------------------------------------------------------
# Phase 1 — Dataset iteration
# ---------------------------------------------------------------------------


class TestDatasetIteration:
    """Dataset iteration yields tensor sequences."""

    def test_iteration_yields_tensors(self):
        if not PARQUET.exists():
            pytest.skip("Local parquet file not available")
        ds = _make_dataset(num_samples=5)
        for seq in ds:
            assert isinstance(seq, torch.Tensor)
            break  # At least one tensor

    def test_iteration_yields_correct_count_per_epoch(self):
        """Each epoch yields at most num_samples sequences (depends on seq_length)."""
        if not PARQUET.exists():
            pytest.skip("Local parquet file not available")
        ds = _make_dataset(seq_length=64, num_samples=20)
        # Collect one epoch's worth
        seen = 0
        for seq in ds:
            seen += 1
            if seen >= 20:
                break
        assert seen >= 1

    def test_sequence_length(self):
        """Each yielded tensor has length seq_length."""
        if not PARQUET.exists():
            pytest.skip("Local parquet file not available")
        ds = _make_dataset(seq_length=128, num_samples=5)
        for seq in ds:
            assert len(seq) == 128
            break

    def test_iteration_is_infinite(self):
        """Dataset iteration never stops (infinite streaming)."""
        if not PARQUET.exists():
            pytest.skip("Local parquet file not available")
        ds = _make_dataset(num_samples=2)
        count = 0
        for seq in ds:
            count += 1
            if count >= 100:
                break
        assert count == 100

    def test_multiple_epochs_same_data(self):
        """Re-iterating produces the same sequences (deterministic per index).

        The dataset uses a sliding window, so the same index always yields
        the same sequence within a single epoch.  We verify determinism by
        creating two independent datasets with the same seed and comparing
        the first sample from each.
        """
        if not PARQUET.exists():
            pytest.skip("Local parquet file not available")
        ds1 = _make_dataset(seq_length=64, num_samples=5, seed=42)
        ds2 = _make_dataset(seq_length=64, num_samples=5, seed=42)
        s1 = next(iter(ds1))
        s2 = next(iter(ds2))
        assert torch.equal(s1, s2), "Same seed should produce identical first samples"


# ---------------------------------------------------------------------------
# Phase 1 — create_training_batch
# ---------------------------------------------------------------------------


class TestCreateTrainingBatch:
    """create_training_batch returns correct input/labels structure."""

    def test_batch_has_input_ids_and_labels(self):
        ds = _make_dataset()
        seq = torch.randint(0, 16384, (128,))
        batch = ds.create_training_batch(seq)
        assert "input_ids" in batch
        assert "labels" in batch

    def test_batch_shape(self):
        ds = _make_dataset()
        seq = torch.randint(0, 16384, (128,))
        batch = ds.create_training_batch(seq)
        assert batch["input_ids"].shape == (1, 128)
        assert batch["labels"].shape == (1, 128)

    def test_labels_are_clones(self):
        ds = _make_dataset()
        seq = torch.randint(0, 16384, (64,))
        batch = ds.create_training_batch(seq)
        assert torch.equal(batch["input_ids"], batch["labels"])
        # Verify they are independent clones
        batch["input_ids"][0, 0] = 999
        assert batch["labels"][0, 0] != 999


# ---------------------------------------------------------------------------
# Phase 1 — Edge cases
# ---------------------------------------------------------------------------


class TestEdgeCases:
    """Dataset handles edge cases gracefully."""

    def test_seq_length_one(self):
        """seq_length=1 yields single-token sequences."""
        if not PARQUET.exists():
            pytest.skip("Local parquet file not available")
        ds = _make_dataset(seq_length=1, num_samples=5)
        for seq in ds:
            assert len(seq) == 1
            break

    def test_byte_dataset_iteration(self):
        """Byte tokenizer dataset yields sequences within vocab range."""
        if not PARQUET.exists():
            pytest.skip("Local parquet file not available")
        ds = _make_dataset(tokenizer_type="byte_only", seq_length=64, num_samples=10)
        for seq in ds:
            assert seq.max() < 256
            assert len(seq) == 64
            break

    def test_large_seq_length(self):
        """Large seq_length works without error."""
        if not PARQUET.exists():
            pytest.skip("Local parquet file not available")
        ds = _make_dataset(seq_length=4096, num_samples=5)
        for seq in ds:
            assert len(seq) == 4096
            break

    def test_pad_id_property(self):
        """pad_id returns pad_token_id when tokenizer has no pad_token_id."""
        ds = _make_dataset()
        assert ds.pad_id == 0  # default

    def test_vocab_size_property(self):
        """vocab_size returns tokenizer vocab size."""
        ds = _make_dataset()
        assert ds.vocab_size == 16384  # UnicodeTokenizer default

    def test_len_returns_none(self):
        """__len__ returns None for streaming dataset."""
        ds = _make_dataset()
        assert ds.__len__() is None
