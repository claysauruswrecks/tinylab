"""Regression tests for sample_datasets.py and dataset.py loss mask behavior.

These tests verify that the sample script's loss mask logic matches
dataset.py.create_training_batch exactly, and that PUA markers are
correctly identified and masked.

Run: pytest tests/test_sample_script_loss_mask.py -v

NOTE: This test requires scripts/sample_datasets.py which is currently missing.
The test is skipped when the module cannot be imported.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
import torch

# Ensure tinylab is importable
sys.path.insert(0, str(Path(__file__).parents[1]))

from tinylab.data.dataset import TokenizedDataset, create_dataloader  # noqa: E402
from tinylab.data.special_tokens import (  # noqa: E402
    SPECIAL_TOKEN_PUA,
    SPECIAL_TOKEN_NAMES,
)
from tinylab.data.tokenizer import UnicodeTokenizer  # noqa: E402

# Import from sample script
try:
    sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
    from sample_dataset import (  # noqa: E402
        build_loss_mask,
        find_turn_assistant_pos,
        ids_to_text_unicode,
    )
    _HAS_SAMPLE_DATASET = True
except ImportError:
    _HAS_SAMPLE_DATASET = False

import pytest

if not _HAS_SAMPLE_DATASET:
    pytest.skip(
        "scripts/sample_datasets.py not found (symlink target missing)",
        allow_module_level=True,
    )


# ------------------------------------------------------------------
# Fixtures
# ------------------------------------------------------------------


@pytest.fixture(scope="module")
def tokenizer():
    """Unicode tokenizer with vocab_size=16384."""
    return UnicodeTokenizer(vocab_size=16384)


@pytest.fixture(scope="module")
def dataset(tokenizer):
    """Load the same dataset used by training."""
    return TokenizedDataset(
        seq_length=1024,
        vocab_size=16384,
        tokenizer_type="unicode",
        dataset_name="littlelearner/LittleCurriculum-Chat",
        dataset_config="",
        data_source="local",
        data_file=str(
            Path.home() / ".cache/huggingface/hub/datasets--littlelearner--LittleCurriculum-Chat"
            "/snapshots/16eaf620a5aa6da48ec766a37f3538df4e884293/math.parquet"
        ),
    )


@pytest.fixture(scope="module")
def batch(dataset):
    """Return one batch from the dataset."""
    dl = create_dataloader(dataset)
    return next(iter(dl))


# ------------------------------------------------------------------
# PUA token encoding tests
# ------------------------------------------------------------------


def test_pua_token_encoding():
    """PUA tokens encode as 4-byte UTF-8 sequences: F3 B0 80 (0x80+index)."""
    for name, pua_code in SPECIAL_TOKEN_PUA.items():
        index = pua_code - 0xF0000
        utf8_bytes = chr(pua_code).encode("utf-8")
        assert len(utf8_bytes) == 4, f"{name}: PUA should be 4 bytes"
        assert utf8_bytes[0] == 0xF3, f"{name}: first byte should be 0xF3"
        assert utf8_bytes[1] == 0xB0, f"{name}: second byte should be 0xB0"
        assert utf8_bytes[2] == 0x80, f"{name}: third byte should be 0x80"
        assert utf8_bytes[3] == 0x80 + index, f"{name}: fourth byte should be 0x{0x80 + index:02X}"


def test_pua_special_token_names():
    """All special tokens should be listed in SPECIAL_TOKEN_NAMES."""
    assert len(SPECIAL_TOKEN_NAMES) == len(SPECIAL_TOKEN_PUA)
    for name in SPECIAL_TOKEN_NAMES:
        assert name in SPECIAL_TOKEN_PUA, f"{name} not in SPECIAL_TOKEN_PUA"


# ------------------------------------------------------------------
# find_turn_assistant_pos tests
# ------------------------------------------------------------------


def test_find_turn_assistant_pos_basic():
    """find_turn_assistant_pos returns the index after the PUA marker."""
    # Build a simple sequence: [turn:user PUA(4 bytes), 'hello'(5 bytes), turn:assistant PUA(4 bytes)]
    turn_user_pua = chr(SPECIAL_TOKEN_PUA["<|atom:tinylab:v0:turn:user:start|>"]).encode("utf-8")
    turn_assistant_pua = chr(SPECIAL_TOKEN_PUA["<|atom:tinylab:v0:turn:assistant:start|>"]).encode("utf-8")

    ids = list(turn_user_pua) + [ord("h"), ord("e"), ord("l"), ord("l"), ord("o")]
    ids.extend(list(turn_assistant_pua))

    pos = find_turn_assistant_pos(ids)
    assert pos is not None, "Should find turn:assistant:start in the sequence"
    # turn:assistant:start PUA starts at index 9, so function returns 9+4=13
    assert pos == 13, f"Position should be 13 (after the turn:assistant:start PUA), got {pos}"


def test_find_turn_assistant_pos_none():
    """find_turn_assistant_pos returns None when no turn:assistant is present."""
    ids = [ord("h"), ord("e"), ord("l"), ord("l"), ord("o")]
    pos = find_turn_assistant_pos(ids)
    assert pos is None, "Should return None when turn:assistant is absent"


def test_find_turn_assistant_pos_at_start():
    """find_turn_assistant_pos handles turn:assistant at position 0."""
    turn_assistant_pua = chr(SPECIAL_TOKEN_PUA["<|atom:tinylab:v0:turn:assistant:start|>"]).encode("utf-8")
    ids = list(turn_assistant_pua) + [ord("a"), ord("n"), ord("s")]
    pos = find_turn_assistant_pos(ids)
    assert pos is not None
    assert pos == 4, "Position should be 4 (after the 4-byte PUA marker)"


# ------------------------------------------------------------------
# build_loss_mask tests
# ------------------------------------------------------------------


def test_build_loss_mask_basic():
    """build_loss_mask masks everything before turn:assistant (inclusive)."""
    turn_user_pua = chr(SPECIAL_TOKEN_PUA["<|atom:tinylab:v0:turn:user:start|>"]).encode("utf-8")
    turn_assistant_pua = chr(SPECIAL_TOKEN_PUA["<|atom:tinylab:v0:turn:assistant:start|>"]).encode("utf-8")

    ids = list(turn_user_pua) + [ord("h"), ord("e"), ord("l"), ord("l"), ord("o")]
    ids.extend(list(turn_assistant_pua))
    # Use PUA-safe bytes (128-142, 176, 243) for content after turn:assistant
    # so the PUA-safe ban does not mask them in the unit test.
    ids.extend([130, 131, 132, 133])

    mask = build_loss_mask(ids)
    assert len(mask) == len(ids), "Mask should have same length as input"

    # First 9 positions (turn:user PUA + 'hello') should be masked
    assert all(m == 0 for m in mask[:9]), "Positions before turn:assistant should be masked"
    # Positions 9-12 (turn:assistant PUA itself) should be masked
    assert all(m == 0 for m in mask[9:13]), "turn:assistant PUA marker should be masked"
    # Positions 13+ (after turn:assistant) should be graded
    assert all(m == 1 for m in mask[13:]), "Positions after turn:assistant should be graded"


def test_build_loss_mask_with_reasoning_start():
    """build_loss_mask masks only up to turn:assistant; reasoning delimiters are graded."""
    turn_user_pua = chr(SPECIAL_TOKEN_PUA["<|atom:tinylab:v0:turn:user:start|>"]).encode("utf-8")
    turn_assistant_pua = chr(SPECIAL_TOKEN_PUA["<|atom:tinylab:v0:turn:assistant:start|>"]).encode("utf-8")
    reasoning_start_pua = chr(SPECIAL_TOKEN_PUA["<|atom:tinylab:v0:turn:assistant:reasoning:start|>"]).encode("utf-8")

    ids = list(turn_user_pua) + [ord("h"), ord("e"), ord("l")]
    ids.extend(list(turn_assistant_pua))
    ids.append(10)  # newline (10 is not in PUA_SAFE, will be masked by ban)
    ids.extend(list(reasoning_start_pua))  # reasoning:start marker
    ids.append(10)  # newline after reasoning:start
    # Use PUA-safe bytes for content after turn:assistant
    ids.extend([130, 131, 132])  # 'We ' equivalent

    mask = build_loss_mask(ids)
    assert len(mask) == len(ids), "Mask should have same length as input"

    # turn:user PUA (0-3) + 'hel' (4-6) should be masked
    assert all(m == 0 for m in mask[:7]), "turn:user and content before turn:assistant should be masked"
    # turn:assistant PUA (7-10) should be masked
    assert all(m == 0 for m in mask[7:11]), "turn:assistant PUA should be masked"
    # newline (11) after turn:assistant — PUA-safe ban masks this (10 not in PUA_SAFE)
    # reasoning:start PUA (12-15) — these bytes are 243,176,128,129 which ARE PUA-safe, so graded
    assert all(m == 1 for m in mask[12:16]), "reasoning:start PUA should be graded"
    # newline (16) after reasoning:start — PUA-safe ban masks this (10 not in PUA_SAFE)
    # actual content (17-19) should be graded (PUA-safe bytes)
    assert all(m == 1 for m in mask[17:]), "Actual content should be graded"


def test_build_loss_mask_consistency_with_dataset(dataset):
    """build_loss_mask should match dataset.py.create_training_batch mask."""
    from tinylab.data.dataset import create_dataloader  # noqa: E402

    dl = create_dataloader(dataset)
    batch = next(iter(dl))  # Already a dict from dataset
    sample_ids = batch["input_ids"][0].tolist()

    script_mask = build_loss_mask(sample_ids)
    dataset_mask = batch["loss_mask"][0].tolist()

    assert script_mask == dataset_mask, (
        f"Sample script loss mask ({len(script_mask)} entries) does not match "
        f"dataset.py create_training_batch mask ({len(dataset_mask)} entries). "
        f"First difference at index: "
        f"{next((i for i, (a, b) in enumerate(zip(script_mask, dataset_mask)) if a != b), 'none')}"
    )


def test_build_loss_mask_no_turn_assistant():
    """When no turn:assistant is found, all positions are graded."""
    # Use PUA-safe bytes so the PUA-safe ban does not mask them.
    ids = [130, 131, 132, 133, 134]
    mask = build_loss_mask(ids)
    assert all(m == 1 for m in mask), "All positions should be graded when no turn:assistant"


def test_build_loss_mask_multiple_turn_assistant():
    """When multiple turn:assistant exist, only the first is used."""
    turn_assistant_pua = chr(SPECIAL_TOKEN_PUA["<|atom:tinylab:v0:turn:assistant:start|>"]).encode("utf-8")
    ids = list(turn_assistant_pua) + [130, 131, 132]  # PUA-safe bytes after first PUA
    ids.extend(list(turn_assistant_pua))  # second turn:assistant
    ids.extend([133, 134])  # PUA-safe bytes after second PUA

    mask = build_loss_mask(ids)
    # Only the first turn:assistant:start should affect masking
    assert mask[0] == 0  # first PUA marker masked
    assert mask[1] == 0  # first PUA marker masked
    assert mask[2] == 0  # first PUA marker masked
    assert mask[3] == 0  # first PUA marker masked
    # After first PUA: content is PUA-safe, so graded
    assert mask[4] == 1  # content after first PUA should be graded
    assert mask[5] == 1  # content should be graded
    assert mask[6] == 1  # content should be graded
    assert mask[7] == 1  # second PUA marker should be graded (not masked)
    assert mask[8] == 1  # second PUA marker should be graded
    assert mask[9] == 1  # second PUA marker should be graded
    assert mask[10] == 1  # second PUA marker should be graded
    assert mask[11] == 1  # 'w' should be graded
    assert mask[12] == 1  # 'o' should be graded


# ------------------------------------------------------------------
# ids_to_text_unicode tests
# ------------------------------------------------------------------


def test_ids_to_text_unicode_basic():
    """ids_to_text_unicode decodes ASCII tokens correctly."""
    ids = torch.tensor([ord("H"), ord("i"), ord(" ")])
    text = ids_to_text_unicode(ids)
    assert text == "Hi ", f"Expected 'Hi ', got '{text}'"


def test_ids_to_text_unicode_skip_pad():
    """ids_to_text_unicode skips pad token (ID 0)."""
    ids = torch.tensor([ord("A"), 0, ord("B")])
    text = ids_to_text_unicode(ids)
    assert text == "AB", f"Expected 'AB', got '{text}'"


def test_ids_to_text_unicode_special_tokens():
    """ids_to_text_unicode renders PUA tokens as markers."""
    turn_assistant_pua = chr(SPECIAL_TOKEN_PUA["<|atom:tinylab:v0:turn:assistant:start|>"]).encode("utf-8")
    ids = torch.tensor(list(turn_assistant_pua))
    text = ids_to_text_unicode(ids)
    assert "<|atom:tinylab:v0:turn:assistant:start|>" in text, f"Expected PUA marker in text, got: '{text}'"


def test_ids_to_text_unicode_multi_byte_utf8():
    """ids_to_text_unicode handles multi-byte UTF-8 sequences."""
    # 'ñ' is U+00F1, encoded as [0xC3, 0xB1]
    ids = torch.tensor([0xC3, 0xB1])
    text = ids_to_text_unicode(ids)
    assert text == "ñ", f"Expected 'ñ', got '{text}'"


def test_ids_to_text_unicode_non_printable():
    """ids_to_text_unicode represents non-printable bytes as [decimal]."""
    ids = torch.tensor([0xFF])
    text = ids_to_text_unicode(ids)
    assert "[255]" in text, f"Expected [255], got '{text}'"


# ------------------------------------------------------------------
# Loss mask alignment with training
# ------------------------------------------------------------------


def test_batch_mask_matches_labels(dataset):
    """Loss mask is applied to labels for loss computation."""
    dl = create_dataloader(dataset)
    batch = next(iter(dl))  # Already a dict from dataset
    input_ids = batch["input_ids"][0]
    labels = batch["labels"][0]
    loss_mask = batch["loss_mask"][0]

    # Labels should be a copy of input_ids (standard next-token prediction)
    assert torch.equal(input_ids, labels), "Labels should match input_ids"

    # Graded positions should have labels that will be compared against
    graded_labels = labels[loss_mask == 1]
    assert len(graded_labels) > 0, "Should have graded positions"


def test_dataset_mask_starts_after_turn_assistant(dataset):
    """The first graded position should be at or after turn:assistant PUA."""
    dl = create_dataloader(dataset)
    batch = next(iter(dl))  # Already a dict from dataset
    labels = batch["labels"][0].tolist()
    loss_mask = batch["loss_mask"][0].tolist()

    # Find first graded position
    first_graded = next(i for i, m in enumerate(loss_mask) if m == 1)

    # Find turn:assistant PUA position (returns index after the 4-byte marker)
    ta_pos = find_turn_assistant_pos(labels)
    assert ta_pos is not None, "Should find turn:assistant in dataset batch"

    # First graded position should be at or after turn:assistant PUA marker.
    # It may be later if the token at ta_pos is a banned byte (PUA-safe ban).
    assert first_graded >= ta_pos, (
        f"First graded position ({first_graded}) should be >= turn:assistant end position ({ta_pos})"
    )
