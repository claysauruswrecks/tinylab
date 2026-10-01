"""Byte-level tokenizer for M2R training.

Simple tokeniser that maps each byte (0..255) to a fixed token ID.
This provides a fallback encoding that works on any byte sequence
without requiring vocabulary training.

Usage:
    tokenizer = ByteTokenizer(vocab_size=512)
    ids = tokenizer.encode("hello")  # [int, ...]
"""

from __future__ import annotations

from m2r.data.tokenizer import UnicodeTokenizer


class ByteTokenizer(UnicodeTokenizer):
    """UTF-8 byte-level tokenizer with reserved_offset=0.

    Every byte value (0..255) maps directly to a token ID starting
    at 0.  This is useful as a fallback for any input the training
    vocabulary cannot represent.

    Args:
        vocab_size: Total vocabulary size.  Must be >= 256 so that
            all 256 byte values get a unique ID.
        special_tokens: Ignored; always set to an empty list internally.
    """

    def __init__(self, vocab_size: int = 256, special_tokens=None) -> None:
        if vocab_size < 256:
            raise ValueError(
                "ByteTokenizer requires vocab_size >= 256, got " + str(vocab_size)
            )
        # Always use empty special_tokens so reserved_offset is 0
        super().__init__(vocab_size=vocab_size)
        self.special_tokens: list[str] = []
        self.reserved_offset: int = 0

    def __repr__(self) -> str:
        return "ByteTokenizer()"
