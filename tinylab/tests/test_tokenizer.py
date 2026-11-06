"""Tests for UnicodeTokenizer and ByteTokenizer.

Verifies encode, __call__, NFKC sanitization, vocabulary boundaries.
The tokenizer byte-encodes text after sanitization — no special token
handling lives in the tokenizer (dataset pipeline adds PUA markers).
"""

from __future__ import annotations

import pytest

from tinylab.data.tokenizer import UnicodeTokenizer, _sanitize


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _unicode_tokenizer():
    return UnicodeTokenizer(vocab_size=512)


# ---------------------------------------------------------------------------
# Phase 2 — UnicodeTokenizer construction
# ---------------------------------------------------------------------------


class TestUnicodeTokenizerConstruction:
    """Tokenizer constructs with valid vocab sizes."""

    def test_default_vocab_size(self):
        tok = _unicode_tokenizer()
        assert tok.vocab_size == 512

    def test_custom_vocab_size(self):
        tok = UnicodeTokenizer(vocab_size=1024)
        assert tok.vocab_size == 1024

    def test_vocab_size_minimum(self):
        tok = UnicodeTokenizer(vocab_size=1)
        assert tok.vocab_size == 1

    def test_vocab_size_zero_raises(self):
        with pytest.raises(ValueError):
            UnicodeTokenizer(vocab_size=0)

    def test_byte_max_property(self):
        tok = UnicodeTokenizer(vocab_size=256)
        assert tok.byte_max == 255

    def test_byte_max_matches_vocab(self):
        tok = UnicodeTokenizer(vocab_size=16384)
        assert tok.byte_max == 16383


# ---------------------------------------------------------------------------
# Phase 2 — Encode
# ---------------------------------------------------------------------------


class TestEncode:
    """encode produces token IDs within vocab range."""

    def test_encode_ascii(self):
        tok = _unicode_tokenizer()
        ids = tok.encode("hello")
        assert ids == [104, 101, 108, 108, 111]

    def test_encode_empty_string(self):
        tok = _unicode_tokenizer()
        ids = tok.encode("")
        assert ids == []

    def test_encode_returns_ints_in_range(self):
        tok = _unicode_tokenizer()
        ids = tok.encode("Hello, World! 123")
        assert all(isinstance(i, int) for i in ids)
        assert all(0 <= i < tok.vocab_size for i in ids)

    def test_encode_utf8_multibyte(self):
        """Multi-byte UTF-8 chars split into multiple token IDs."""
        tok = UnicodeTokenizer(vocab_size=256)
        ids = tok.encode("é")
        assert len(ids) == 2
        assert all(0 <= i < 256 for i in ids)

    def test_encode_unicode_characters(self):
        """Unicode chars produce valid token IDs."""
        tok = UnicodeTokenizer(vocab_size=256)
        ids = tok.encode("こんにちは")
        assert len(ids) > 0
        assert all(0 <= i < 256 for i in ids)

    def test_encode_large_vocab(self):
        """Tokenizer with large vocab handles encode."""
        tok = UnicodeTokenizer(vocab_size=16384)
        ids = tok.encode("test input")
        assert all(0 <= i < 16384 for i in ids)

    def test_very_long_text(self):
        tok = _unicode_tokenizer()
        encoded = tok.encode("hello world " * 1000)
        assert len(encoded) > 1000


# ---------------------------------------------------------------------------
# Phase 2 — __call__
# ---------------------------------------------------------------------------


class TestCall:
    """__call__ returns batch encoding dict."""

    def test_call_returns_input_ids(self):
        tok = _unicode_tokenizer()
        result = tok(["hello", "world"])
        assert "input_ids" in result
        assert len(result["input_ids"]) == 2

    def test_call_batch_sizes(self):
        tok = _unicode_tokenizer()
        result = tok(["a", "bb", "ccc"])
        assert result["input_ids"][0] == [97]
        assert result["input_ids"][1] == [98, 98]
        assert result["input_ids"][2] == [99, 99, 99]

    def test_call_with_params(self):
        tok = _unicode_tokenizer()
        result = tok(["hello"], truncation=True, padding=True, return_tensors=None)
        assert len(result["input_ids"]) == 1

    def test_call_all_empty(self):
        tok = _unicode_tokenizer()
        result = tok(["", "", ""])
        assert all(len(ids) == 0 for ids in result["input_ids"])


# ---------------------------------------------------------------------------
# Phase 2 — NFKC sanitization
# ---------------------------------------------------------------------------


class TestSanitization:
    """_sanitize removes invisible Unicode codepoints."""

    def test_sanitize_strips_zero_width_space(self):
        result = _sanitize("a\u200bb")
        assert result == "ab"

    def test_sanitize_strips_variation_selectors(self):
        result = _sanitize("a\ufe00b")
        assert result == "ab"

    def test_sanitize_strips_bidi_overrides(self):
        result = _sanitize("\u202ehello\u202c")
        assert result == "hello"

    def test_sanitize_strips_non_characters(self):
        result = _sanitize("a\ufffeb\uffffc")
        assert result == "abc"

    def test_sanitize_preserves_ascii(self):
        result = _sanitize("hello world 123")
        assert result == "hello world 123"

    def test_sanitize_preserves_normal_unicode(self):
        result = _sanitize("こんにちは世界")
        assert result == "こんにちは世界"

    def test_sanitize_strips_feff(self):
        result = _sanitize("\ufeffhello")
        assert result == "hello"

    def test_sanitize_strips_zero_width_joiner(self):
        result = _sanitize("a\u200d b")
        assert result == "a b"


# ---------------------------------------------------------------------------
# Phase 2 — Vocabulary boundaries
# ---------------------------------------------------------------------------


class TestVocabularyBoundaries:
    """Token IDs stay within vocabulary limits."""

    def test_all_byte_values_valid(self):
        """All ASCII bytes 0-127 produce correct single IDs."""
        tok = UnicodeTokenizer(vocab_size=256)
        for i in range(128):
            ids = tok.encode(chr(i))
            assert ids == [i], f"Failed for byte {i}"

    def test_clamp_to_vocab(self):
        """Token IDs are clamped to vocab_size - 1."""
        tok = UnicodeTokenizer(vocab_size=100)
        ids = tok.encode("hello world")
        assert all(i < 100 for i in ids)


# ---------------------------------------------------------------------------
# Phase 2 — Unknown token handling
# ---------------------------------------------------------------------------


class TestUnknownTokenHandling:
    """Tokenizer handles unusual inputs gracefully."""

    def test_null_byte(self):
        tok = UnicodeTokenizer(vocab_size=256)
        ids = tok.encode("\x00")
        assert ids == [0]

    def test_control_characters(self):
        tok = _unicode_tokenizer()
        ids = tok.encode("\x00\x01\x02\x1f")
        assert len(ids) > 0

    def test_emoji(self):
        tok = _unicode_tokenizer()
        ids = tok.encode("😀🎉🚀")
        assert len(ids) > 0
        assert all(0 <= i < tok.vocab_size for i in ids)

    def test_emoji_utf8_bytes(self):
        """Encode handles UTF-8 correctly (emoji, accented chars) with byte-level assertions."""
        tok = UnicodeTokenizer()
        result = tok(["café", "😀", "日本語"])
        # café → bytes 99, 97, 102, 195, 169
        assert result["input_ids"][0] == [99, 97, 102, 195, 169]
        # 😀 → bytes 240, 159, 152, 128
        assert result["input_ids"][1] == [240, 159, 152, 128]
        # 日 → bytes 230, 151, 165
        assert result["input_ids"][2][0:3] == [230, 151, 165]

    def test_repr(self):
        tok = UnicodeTokenizer(vocab_size=512)
        assert "UnicodeTokenizer" in repr(tok)
        assert "512" in repr(tok)
