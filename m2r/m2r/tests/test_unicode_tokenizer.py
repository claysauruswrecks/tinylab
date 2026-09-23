"""Tests for m2r.data.tokenizer.UnicodeTokenizer."""

from m2r.data.tokenizer import UnicodeTokenizer


class TestUnicodeTokenizer:
    """Unit tests for the character-level Unicode tokenizer."""

    def test_vocab_size(self) -> None:
        """Default vocab_size is 512."""
        tok = UnicodeTokenizer()
        assert tok.vocab_size == 512

    def test_encode_simple(self) -> None:
        """Encode 'hello' returns deterministic byte values."""
        tok = UnicodeTokenizer()
        result = tok(["hello"])
        # 'h'=104, 'e'=101, 'l'=108, 'l'=108, 'o'=111
        assert result["input_ids"] == [[104, 101, 108, 108, 111]]

    def test_encode_batch(self) -> None:
        """Encode multiple strings — returns list of lists."""
        tok = UnicodeTokenizer()
        result = tok(["hello", "world"])
        assert isinstance(result["input_ids"], list)
        assert len(result["input_ids"]) == 2
        assert result["input_ids"][0] == [104, 101, 108, 108, 111]
        assert result["input_ids"][1] == [119, 111, 114, 108, 100]

    def test_vocab_clamp(self) -> None:
        """If vocab_size=128, all IDs must be < 128."""
        tok = UnicodeTokenizer(vocab_size=128)
        # Use characters whose UTF-8 bytes span the full 0-255 range.
        result = tok(["\x00\xff\x80\x01"])
        for ids in result["input_ids"]:
            for bid in ids:
                assert bid < 128

    def test_special_chars(self) -> None:
        """Encode handles UTF-8 correctly (emoji, accented chars)."""
        tok = UnicodeTokenizer()
        result = tok(["café", "😀", "日本語"])
        # café → bytes 99, 97, 102, 195, 169
        assert result["input_ids"][0] == [99, 97, 102, 195, 169]
        # 😀 → bytes 240, 159, 152, 128
        assert result["input_ids"][1] == [240, 159, 152, 128]
        # 日 → bytes 230, 151, 165
        assert result["input_ids"][2][0:3] == [230, 151, 165]

    def test_deterministic(self) -> None:
        """Same input always produces same output."""
        tok = UnicodeTokenizer()
        text = "Deterministic test!"
        result1 = tok([text])
        result2 = tok([text])
        assert result1["input_ids"] == result2["input_ids"]

    def test_empty_string(self) -> None:
        """Empty string returns {'input_ids': [[]]}."""
        tok = UnicodeTokenizer()
        result = tok([""])
        assert result["input_ids"] == [[]]
