"""Regression test for loss mask bugs.

Verifies:
1. vocab_size > 256 triggers the PUA-based masking path (not <= 256).
2. The PUA last byte is 129 (0x81), not 1 (0x01).
"""

import torch

from tinylab.data.dataset import TokenizedDataset
from tinylab.data.special_tokens import SPECIAL_TOKEN_PUA


def test_pua_last_byte_is_129():
    """U+F0001 (turn:assistant) encodes to UTF-8 bytes ending in 129, not 1."""
    pua = SPECIAL_TOKEN_PUA["<|atom:tinylab:v0:turn:assistant:start|>"]
    assert pua == 0xF0001, f"Expected U+F0001, got U+{pua:05X}"
    utf8_bytes = chr(pua).encode("utf-8")
    assert list(utf8_bytes) == [243, 176, 128, 129], f"Expected [243, 176, 128, 129], got {list(utf8_bytes)}"


def test_loss_mask_unicode_tokenizer_masks_before_assistant():
    """Unicode tokenizer (vocab_size=16384) should mask tokens before turn:assistant PUA."""
    ds = TokenizedDataset(
        tokenizer_type="unicode",
        vocab_size=16384,
        seq_length=10,
        data_source="arithmetic",
        seed=42,
        num_samples=1,
        window=20,
    )
    # Inject PUA bytes directly: [0, 1, 243, 176, 128, 129, 130, 131, 132, 133]
    # Use PUA-safe bytes (128-142, 176, 243) after the marker so they are graded.
    seq = torch.tensor([0, 1, 243, 176, 128, 129, 130, 131, 132, 133], dtype=torch.long)
    batch = ds.create_training_batch(seq)
    mask = batch["loss_mask"][0].tolist()

    # Positions 0-5 (PUA marker bytes) should be masked
    assert mask[:6] == [0, 0, 0, 0, 0, 0], f"Expected first 6 tokens masked, got {mask[:6]}"
    # Positions 6-9 (after PUA) should be graded
    assert mask[6:] == [1, 1, 1, 1], f"Expected positions 6-9 graded, got {mask[6:]}"


def test_loss_mask_byte_tokenizer_stays_all_ones():
    """Byte-only tokenizer (vocab_size=256) should NOT apply PUA masking."""

    ds = TokenizedDataset(
        tokenizer_type="byte_only",
        vocab_size=256,
        seq_length=10,
        data_source="arithmetic",
        seed=42,
        num_samples=1,
        window=20,
    )
    seq = torch.tensor([0, 1, 2, 3, 4, 5, 6, 7, 8, 9], dtype=torch.long)
    batch = ds.create_training_batch(seq)
    mask = batch["loss_mask"][0].tolist()
    # Byte tokenizer should NOT enter the PUA masking branch
    assert mask == [1, 1, 1, 1, 1, 1, 1, 1, 1, 1], f"Expected all-ones mask for byte tokenizer, got {mask}"
