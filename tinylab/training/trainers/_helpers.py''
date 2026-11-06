"""Shared helper functions for trainer modules.

Extracted from tinylab.data.reasoning as part of the training module refactor.
"""

from __future__ import annotations

from typing import Any, Union

import torch


def _tokenize_to_tensor(
    tokenizer: Any,
    texts_or_text: Union[str, list[str]],
    device: str,
    max_len: int = 2048,
) -> torch.Tensor:
    """Tokenize text using UnicodeTokenizer and convert to tensor.

    UnicodeTokenizer returns dict[str, list[list[int]]], not tensors.
    RLTModel requires sequence lengths to be multiples of window (256).
    This helper handles conversion and window alignment padding.
    """
    if isinstance(texts_or_text, str):
        texts_or_text = [texts_or_text]
    raw = tokenizer(texts_or_text, truncation=True)
    input_ids_raw = raw["input_ids"]
    max_seq_len = max(len(seq) for seq in input_ids_raw) if input_ids_raw else 1
    max_seq_len = min(max_seq_len, max_len)
    # Pad to multiple of 256 (RLTModel window size)
    max_seq_len = ((max_seq_len + 255) // 256) * 256
    ids_list = []
    for seq in input_ids_raw:
        seq = seq[:max_seq_len]
        # Pad with pad token (0) if needed
        if len(seq) < max_seq_len:
            seq = seq + [0] * (max_seq_len - len(seq))
        ids_list.append(seq)
    return torch.tensor(ids_list, dtype=torch.long, device=device)
