"""Tests for ByteTokenizer class."""

import pytest

from tinylab.data.byte_tokenizer import ByteTokenizer


class TestByteTokenizer:
    """Tests for ByteTokenizer."""

    def test_vocab_size(self):
        """ByteTokenizer default vocab size is 256."""
        tk = ByteTokenizer()
        assert tk.vocab_size == 256

    def test_vocab_size_custom(self):
        """ByteTokenizer accepts custom vocab size >= 256."""
        tk = ByteTokenizer(vocab_size=512)
        assert tk.vocab_size == 512

    def test_vocab_size_too_small(self):
        """ByteTokenizer rejects vocab_size < 256."""
        with pytest.raises(ValueError, match=">= 256"):
            ByteTokenizer(vocab_size=128)

    def test_encode_simple(self):
        """ByteTokenizer encodes ASCII string to correct byte IDs."""
        tk = ByteTokenizer()
        # 'A' has byte value 65
        result = tk.encode("A")
        assert result == [65]

    def test_encode_batch(self):
        """ByteTokenizer batch call returns input_ids dict."""
        tk = ByteTokenizer()
        result = tk(["A", "B"])
        assert "input_ids" in result
        assert len(result["input_ids"]) == 2
        # 'A'=65, 'B'=66
        assert result["input_ids"][0] == [65]
        assert result["input_ids"][1] == [66]

    def test_unicode_multi_byte(self):
        """ByteTokenizer encodes multi-byte Unicode characters."""
        tk = ByteTokenizer()
        # 'é' is U+00E9, encoded in UTF-8 as bytes C3 A9 (195, 169)
        result = tk.encode("é")
        assert result == [195, 169]

    def test_empty_string(self):
        """ByteTokenizer encodes empty string to empty list."""
        tk = ByteTokenizer()
        result = tk.encode("")
        assert result == []

    def test_deterministic(self):
        """ByteTokenizer produces same output for same input."""
        tk = ByteTokenizer()
        text = "hello world"
        result1 = tk.encode(text)
        result2 = tk.encode(text)
        assert result1 == result2

    def test_special_tokens_ignored(self):
        """ByteTokenizer ignores special_tokens argument."""
        tk = ByteTokenizer(vocab_size=512, special_tokens=["<s>"])
        assert tk.special_tokens == []
        assert tk.reserved_offset == 0
