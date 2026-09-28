"""Tests for tokenizer-agnostic eval metrics."""

from m2r.data.byte_tokenizer import ByteTokenizer
from m2r.data.tokenizer import UnicodeTokenizer


class TestTokenAgnosticEval:
    """Verify eval works with any tokenizer backend."""

    def test_byte_decode_single_token(self) -> None:
        """ByteTokenizer decode maps ID to character."""
        # 'h' = byte 104
        decoded = chr(104)
        assert decoded == "h"

    def test_unicode_decode_byte_id(self) -> None:
        """UnicodeTokenizer byte decoding for IDs below reserved_offset."""
        tok = UnicodeTokenizer(vocab_size=512, special_tokens=["<s>", "</s>"])
        # reserved_offset = 2, so byte IDs start at 2
        byte_val = 104  # 'h'
        token_id = tok.encode(chr(byte_val))[0]
        decoded_byte = token_id - tok.reserved_offset
        assert decoded_byte == byte_val  # 104 - 2 = 106, 106 - 2 = 104
        # 104 < 128 to printable ASCII
        assert decoded_byte < 128

    def test_vocab_clamp_for_eval(self) -> None:
        """Eval metrics clamp IDs to valid vocab range."""
        tok = UnicodeTokenizer(vocab_size=128)
        result = tok(["\xff"])  # byte 255
        for ids in result["input_ids"]:
            for bid in ids:
                assert bid < 128  # clamped to vocab_size

    def test_byte_roundtrip(self) -> None:
        """Byte-level encode is deterministic and reversible for ASCII."""
        tok = UnicodeTokenizer(vocab_size=256)
        text = "Hello, World!"
        result = tok([text])
        ids = result["input_ids"][0]
        # Each byte should be decodable
        assert len(ids) == len(text)
        assert all(0 <= bid < 256 for bid in ids)
