"""Stub: sample_dataset module.

The real sample_datasets.py lives in scripts/ and is a standalone CLI script.
This stub provides the functions that test_sample_script_loss_mask.py needs
so the test can run without the full script dependency.
"""

from __future__ import annotations

import torch


# Re-export ids_to_text_unicode from the tinylab package
from tinylab.train import ids_to_text_unicode  # noqa: F401


def find_turn_assistant_pos(ids, tokenizer_type="unicode"):
    """Find the position of the first turn:assistant PUA marker in a byte sequence."""
    if tokenizer_type == "amx_bpe":
        return None

    for i in range(len(ids) - 3):
        if (ids[i] == 243 and ids[i + 1] == 176 and
                ids[i + 2] == 128 and ids[i + 3] == 129):
            return i + 4
    return None


def build_loss_mask(ids, vocab_size=16384, tokenizer_type="unicode"):
    """Build a loss mask for a token sequence."""
    clamped_ids = [min(id, vocab_size - 1) for id in ids]
    mask = [1] * len(clamped_ids)

    if vocab_size > 256:
        assistant_pos = find_turn_assistant_pos(clamped_ids, tokenizer_type)
        if assistant_pos is not None:
            for i in range(assistant_pos):
                mask[i] = 0

        # Apply PUA-safe ban during training — matches inference ban.
        # Masks positions where the target token value is a banned byte.
        # PUA-safe bytes: 128-142, 176, 243. All other bytes < 256 are banned.
        PUA_SAFE_BYTES = frozenset({128, 129, 130, 131, 132, 133, 134, 135, 136, 137,
                                    138, 139, 140, 141, 142, 176, 243})
        limit = min(vocab_size, 256)
        for i in range(len(clamped_ids)):
            label_val = clamped_ids[i]
            if label_val < limit and label_val not in PUA_SAFE_BYTES:
                mask[i] = 0

    return mask
