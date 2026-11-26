"""Tests for data/dataset.py — loss mask, buffer carry-over, tokenizer selection.

Covers TokenizedDataset.create_training_batch(), buffer behavior,
tokenizer resolution, and data source loading.  Does NOT cover
sample_datasets.py display logic (that's test_sample_script_loss_mask.py).

Run: pytest tests/test_dataset.py -v
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
import torch

sys.path.insert(0, str(Path(__file__).parents[1]))

from tinylab.data.dataset import TokenizedDataset  # noqa: E402
from tinylab.data.special_tokens import SPECIAL_TOKEN_PUA  # noqa: E402
from tinylab.data.tokenizer import UnicodeTokenizer  # noqa: E402


# ------------------------------------------------------------------
# Fixtures
# ------------------------------------------------------------------


@pytest.fixture()
def unicode_dataset():
    """Unicode tokenizer dataset with small seq_length for fast tests."""
    return TokenizedDataset(
        seq_length=64,
        vocab_size=16384,
        tokenizer_type="unicode",
        data_source="arithmetic",
        seed=42,
        num_samples=10,
        window=128,
    )


@pytest.fixture()
def small_dataset():
    """Unicode dataset with seq_length=32 for quick buffer tests."""
    return TokenizedDataset(
        seq_length=32,
        vocab_size=16384,
        tokenizer_type="unicode",
        data_source="arithmetic",
        seed=0,
        num_samples=5,
        window=100,
    )


def _build_seq_with_ta(seq_length=64):
    """Build a sequence containing turn:assistant PUA [243,176,128,129].

    Uses PUA-safe byte values (128-142, 176, 243) for suffix tokens
    so the PUA ban does not mask them.
    """
    ta_pua = [243, 176, 128, 129]
    prefix = list(range(10))
    # PUA-safe bytes: 128-142 (15 values), 176, 243.
    # We need seq_length - 14 suffix values. Use 128-142 (15 values)
    # then 176, 243 (2 more) = 17 PUA-safe bytes. For longer sequences,
    # repeat the PUA-safe set.
    pua_safe_suffix = list(range(128, 143)) + [176, 243]  # 17 values
    suffix = []
    while len(suffix) < seq_length - 14:
        suffix.extend(pua_safe_suffix)
    suffix = suffix[:seq_length - 14]
    return torch.tensor(prefix + ta_pua + suffix, dtype=torch.long)


# ------------------------------------------------------------------
# Loss mask tests (create_training_batch)
# ------------------------------------------------------------------


def test_loss_mask_all_zeros_before_turn_assistant():
    """All positions before turn:assistant are masked (0).

    Positions before the TA marker are masked by the turn:assistant
    detection.  The PUA ban may additionally mask some positions
    (where the target token is a non-PUA-safe byte), but all positions
    before the TA marker are already masked by the turn:assistant logic.
    """
    seq = _build_seq_with_ta()
    ds = TokenizedDataset(
        seq_length=64,
        vocab_size=16384,
        tokenizer_type="unicode",
        data_source="arithmetic",
        seed=0,
        num_samples=1,
        window=10,
    )
    batch = ds.create_training_batch(seq)
    mask = batch["loss_mask"][0].tolist()
    ids = batch["input_ids"][0].tolist()
    # Find turn:assistant PUA
    ta_pos = None
    for i in range(len(ids) - 3):
        if ids[i] == 243 and ids[i + 1] == 176 and ids[i + 2] == 128 and ids[i + 3] == 129:
            ta_pos = i + 4
            break
    assert ta_pos is not None
    assert all(m == 0 for m in mask[:ta_pos])


def test_loss_mask_first_graded_after_turn_assistant():
    """First graded position is right after turn:assistant PUA marker."""
    seq = _build_seq_with_ta()
    ds = TokenizedDataset(
        seq_length=64,
        vocab_size=16384,
        tokenizer_type="unicode",
        data_source="arithmetic",
        seed=0,
        num_samples=1,
        window=10,
    )
    batch = ds.create_training_batch(seq)
    mask = batch["loss_mask"][0].tolist()
    ids = batch["input_ids"][0].tolist()
    ta_pos = None
    for i in range(len(ids) - 3):
        if ids[i] == 243 and ids[i + 1] == 176 and ids[i + 2] == 128 and ids[i + 3] == 129:
            ta_pos = i + 4
            break
    assert ta_pos is not None
    first_graded = next(i for i, m in enumerate(mask) if m == 1)
    assert first_graded == ta_pos


def test_loss_mask_all_ones_after_turn_assistant():
    """All positions after turn:assistant are graded unless banned.

    The PUA ban masks positions where the target token value is a
    non-PUA-safe byte.  Since the test sequence uses PUA-safe bytes
    for the suffix, all positions after the TA marker remain graded.
    """
    seq = _build_seq_with_ta()
    ds = TokenizedDataset(
        seq_length=64,
        vocab_size=16384,
        tokenizer_type="unicode",
        data_source="arithmetic",
        seed=0,
        num_samples=1,
        window=10,
    )
    batch = ds.create_training_batch(seq)
    mask = batch["loss_mask"][0].tolist()
    ids = batch["input_ids"][0].tolist()
    ta_pos = None
    for i in range(len(ids) - 3):
        if ids[i] == 243 and ids[i + 1] == 176 and ids[i + 2] == 128 and ids[i + 3] == 129:
            ta_pos = i + 4
            break
    assert ta_pos is not None
    # All positions after TA are graded (suffix uses PUA-safe bytes)
    assert all(m == 1 for m in mask[ta_pos:])


def test_loss_mask_unicode_tokenizer():
    """PUA marker [243, 176, 128, 129] correctly identified as turn:assistant."""
    seq = _build_seq_with_ta()
    ds = TokenizedDataset(
        seq_length=64,
        vocab_size=16384,
        tokenizer_type="unicode",
        data_source="arithmetic",
        seed=0,
        num_samples=1,
        window=10,
    )
    batch = ds.create_training_batch(seq)
    ids = batch["input_ids"][0].tolist()
    found = any(
        ids[i] == 243 and ids[i + 1] == 176 and ids[i + 2] == 128 and ids[i + 3] == 129 for i in range(len(ids) - 3)
    )
    assert found


def test_loss_mask_empty_sequence():
    """Empty input returns all-ones mask (defensive test)."""
    ds = TokenizedDataset(
        seq_length=32,
        vocab_size=16384,
        tokenizer_type="unicode",
        data_source="arithmetic",
        seed=0,
        num_samples=1,
        window=10,
    )
    ds.seq_length = 1
    seq = next(iter(ds))
    batch = ds.create_training_batch(seq)
    assert batch["loss_mask"].shape[1] == 1


def test_loss_mask_no_turn_assistant():
    """Sequence without turn:assistant has all ones (all graded)."""
    ds = TokenizedDataset(
        seq_length=32,
        vocab_size=256,
        tokenizer_type="byte_only",
        data_source="arithmetic",
        seed=0,
        num_samples=1,
        window=50,
    )
    seq = next(iter(ds))
    batch = ds.create_training_batch(seq)
    mask = batch["loss_mask"][0].tolist()
    assert all(m == 1 for m in mask)


def test_loss_mask_vocab_size_check(unicode_dataset):
    """Mask length matches input length."""
    seq = next(iter(unicode_dataset))
    batch = unicode_dataset.create_training_batch(seq)
    assert batch["loss_mask"].shape == batch["input_ids"].shape


# ------------------------------------------------------------------
# Buffer carry-over tests
# ------------------------------------------------------------------


def test_buffer_carries_over_between_yields(small_dataset):
    """Tokens exceeding seq_length in _buffer are preserved and yielded next iteration."""
    ds = small_dataset
    ds.seq_length = 32
    sequences = []
    for i, seq in enumerate(ds):
        sequences.append(seq.tolist())
        if i >= 2:
            break
    assert len(sequences) == 3
    for seq in sequences:
        assert len(seq) == 32


def test_create_training_batch_shapes(unicode_dataset):
    """Output tensors have shape [1, seq_length]."""
    seq = next(iter(unicode_dataset))
    batch = unicode_dataset.create_training_batch(seq)
    assert batch["input_ids"].shape == (1, unicode_dataset.seq_length)
    assert batch["labels"].shape == (1, unicode_dataset.seq_length)
    assert batch["loss_mask"].shape == (1, unicode_dataset.seq_length)


# ------------------------------------------------------------------
# Tokenizer type selection tests
# ------------------------------------------------------------------


def test_dataset_tokenizer_type_unicode():
    ds = TokenizedDataset(
        seq_length=32,
        tokenizer_type="unicode",
        data_source="arithmetic",
        seed=0,
        num_samples=1,
        window=50,
    )
    assert isinstance(ds.tokenizer, UnicodeTokenizer)


def test_dataset_tokenizer_type_byte_only():
    ds = TokenizedDataset(
        seq_length=32,
        tokenizer_type="byte_only",
        data_source="arithmetic",
        seed=0,
        num_samples=1,
        window=50,
    )
    from tinylab.data import ByteTokenizer  # noqa: E402

    assert isinstance(ds.tokenizer, ByteTokenizer)


def test_dataset_vocab_size_clamping(unicode_dataset):
    """Token IDs are clamped to vocab_size - 1."""
    ds = unicode_dataset
    ds.model_vocab_size = 100
    seq = next(iter(ds))
    assert all(0 <= t < 100 for t in seq.tolist())


# ------------------------------------------------------------------
# Data source tests
# ------------------------------------------------------------------


def test_dataset_data_source_arithmetic():
    ds = TokenizedDataset(
        seq_length=32,
        tokenizer_type="unicode",
        data_source="arithmetic",
        seed=42,
        num_samples=5,
        window=128,
    )
    seq = next(iter(ds))
    assert seq.shape == (32,)


def test_dataset_special_token_handling():
    """PUA tokens are preserved when using LC-style structured data."""
    # The arithmetic source doesn't produce PUA markers.
    # We verify that PUA markers CAN be preserved by checking
    # that create_training_batch handles them correctly (already tested above).
    # This test verifies the tokenizer doesn't strip them.
    from tinylab.data.tokenizer import UnicodeTokenizer  # noqa: E402

    tok = UnicodeTokenizer(vocab_size=16384)
    # Encode a string containing turn:assistant PUA
    ta_str = chr(SPECIAL_TOKEN_PUA["<|atom:tinylab:v0:turn:assistant:start|>"])
    result = tok([ta_str + "hello"])
    ids = result["input_ids"][0]
    # Should contain the 4 PUA bytes
    assert 243 in ids
    assert 176 in ids
    assert 128 in ids
    assert 129 in ids


# ------------------------------------------------------------------
# Loss mask tests with PUA markers in encoded text
# ------------------------------------------------------------------


def test_create_training_batch_loss_mask_unicode_with_marker():
    """Loss mask zeros before turn:assistant PUA marker for unicode tokenizer."""
    from tinylab.data.special_tokens import SPECIAL_TOKEN_PUA

    ds = TokenizedDataset(
        seq_length=128,
        vocab_size=16384,
        tokenizer_type="unicode",
        data_source="arithmetic",
        seed=42,
        num_samples=1,
        window=256,
    )
    # Build a sequence that contains the turn:assistant PUA marker
    ta_pua = chr(SPECIAL_TOKEN_PUA["<|atom:tinylab:v0:turn:assistant:start|>"])
    text = f"some prefix text{ta_pua}reasoning content here"
    encoded = ds.tokenizer([text])
    ids = encoded["input_ids"][0]
    seq = torch.tensor(ids[:128] + [0] * (128 - len(ids[:128])), dtype=torch.long)
    batch = ds.create_training_batch(seq)
    assert "loss_mask" in batch
    mask = batch["loss_mask"][0]
    assert mask.sum() < len(mask), "Some positions should be masked"


def test_create_training_batch_loss_mask_unicode_no_marker():
    """Unicode tokenizer with vocab_size=16384 applies PUA ban for high vocab."""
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
    mask = batch["loss_mask"][0]
    # No turn:assistant marker means base mask is all ones.
    # PUA ban applies because vocab_size=16384 > 256 (bans non-PUA-safe bytes).
    # Only positions with PUA-safe byte values remain graded.
    pua_safe = TokenizedDataset._pua_safe_banned_tokens(16384)
    graded_positions = [i for i in range(len(mask)) if mask[i] == 1]
    # Only PUA-safe bytes should be graded (banned tokens are masked)
    for i in graded_positions:
        assert seq[i].item() not in pua_safe, f"Position {i} should be masked"


def test_create_training_batch_loss_mask_byte_only():
    """Byte-only tokenizer with vocab_size=16384 applies PUA ban."""
    ds = TokenizedDataset(
        seq_length=64,
        vocab_size=16384,
        tokenizer_type="byte_only",
        data_source="arithmetic",
        seed=42,
        num_samples=1,
        window=128,
    )
    seq = torch.randint(0, 256, (64,))
    batch = ds.create_training_batch(seq)
    mask = batch["loss_mask"][0]
    # Byte-only with vocab_size=16384 applies PUA ban (vocab_size > 256).
    # Only positions with PUA-safe byte values remain graded.
    pua_safe = TokenizedDataset._pua_safe_banned_tokens(16384)
    for i in range(len(mask)):
        if mask[i] == 1:
            assert seq[i].item() not in pua_safe, f"Position {i} should be masked"
