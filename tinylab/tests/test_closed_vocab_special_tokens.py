"""Tests for ClosedVocabTokenizer special token handling.

Covers special token reservation, __call__ lookup, byte fallback,
and build_closed_vocab with/without special tokens.
"""

from __future__ import annotations

import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).parents[1]))

import pytest

from tinylab.data.closed_vocab import ClosedVocabTokenizer, build_closed_vocab


class TestClosedVocabSpecialTokens:
    """Verify closed vocab tokenizer special token handling."""

    def test_special_tokens_reserved_first(self):
        """Special token IDs start at 0 and are contiguous."""
        special = ["<s>", "</s>", "<unk>"]
        tok = ClosedVocabTokenizer(
            vocab={s: i for i, s in enumerate(special)},
            special_tokens=special,
            byte_start=8192 - 256,
        )
        assert tok.special_tokens == special
        for i, s in enumerate(special):
            assert tok._special_map[s] == i

    def test_call_uses_special_map(self):
        """__call__ uses _special_map for exact special token match."""
        special = ["<s>", "</s>"]
        vocab = {s: i for i, s in enumerate(special)}
        vocab["hello"] = 2
        tok = ClosedVocabTokenizer(
            vocab=vocab,
            special_tokens=special,
            byte_start=8192 - 256,
        )
        result = tok(["<s>", "hello", "</s>"])
        # __call__ returns nested lists: [[id1], [id2], [id3]]
        ids_list = result["input_ids"]
        assert ids_list[0] == [0]  # <s> -> ID 0
        # "hello" is 5 chars, each encodes as its own byte (ASCII < 128)
        # so "hello" -> [ord('h'), ord('e'), ord('l'), ord('l'), ord('o')]
        # = [104, 101, 108, 108, 111]
        assert len(ids_list[1]) == 5  # "hello" has 5 characters
        assert ids_list[2] == [1]  # </s> -> ID 1

    def test_encode_byte_fallback(self):
        """Characters not in vocab fall back to byte encoding."""
        special = []
        vocab = {"h": 0, "e": 1, "l": 2, "o": 3}
        byte_start = 256
        tok = ClosedVocabTokenizer(
            vocab=vocab,
            special_tokens=special,
            byte_start=byte_start,
        )
        ids = tok.encode("!")
        assert ids == [byte_start + 33]  # ord("!") = 33

    def test_build_closed_vocab_with_special_tokens(self):
        """build_closed_vocab accepts special_tokens list."""
        special = ["<s>", "</s>"]
        texts = ["hello world", "hello there"]
        tok = build_closed_vocab(texts, vocab_size=256, special_tokens=special, min_freq=1)
        assert tok.special_tokens == special
        for s in special:
            assert s in tok._special_map

    def test_build_closed_vocab_empty_texts(self):
        """build_closed_vocab with empty texts still works."""
        tok = build_closed_vocab([], vocab_size=256, special_tokens=["<s>"], min_freq=1)
        assert tok.special_tokens == ["<s>"]
        ids = tok.encode("test")
        assert all(isinstance(i, int) for i in ids)
