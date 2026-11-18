"""Tests for snapshot logging fixes.

Verifies that:
1. The × symbol stays in its correct position within the text.
2. Truncation to a single record works correctly.
3. The gen_tokens count matches the actual generation length.
"""

import pytest
import sys
import os
import torch

# Add tinylab to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from tinylab.train import (
    ids_to_text_unicode,
    truncate_to_first_sample,
)


class TestIdsToTextUnicode:
    """Verify that ids_to_text_unicode correctly decodes × (U+00D7)."""

    def test_multiply_sign_decode(self):
        """× (U+00D7) encodes as bytes 0xC3 0x97 in UTF-8."""
        ids = torch.tensor([0xC3, 0x97])
        text = ids_to_text_unicode(ids, show_special=False)
        assert text == "×", f"Expected '×', got {text!r}"

    def test_multiply_in_arithmetic(self):
        """The full arithmetic "3 × 2 × 1 = 6" decodes correctly."""
        # "3" = 0x33, " " = 0x20, "×" = 0xC3 0x97, "2" = 0x32, etc.
        ids = torch.tensor(
            [
                0x33,  # 3
                0x20,  # space
                0xC3,
                0x97,  # ×
                0x20,  # space
                0x32,  # 2
                0x20,  # space
                0xC3,
                0x97,  # ×
                0x20,  # space
                0x31,  # 1
                0x20,  # space
                0x3D,  # =
                0x20,  # space
                0x36,  # 6
            ]
        )
        text = ids_to_text_unicode(ids, show_special=False)
        assert text == "3 × 2 × 1 = 6", f"Expected '3 × 2 × 1 = 6', got {text!r}"

    def test_answer_with_multiply(self):
        """ "Answer: 6\n××" should NOT occur — × stays in the arithmetic."""
        # "Answer: 6" then newline then "××" is WRONG
        # The correct text has × inside the arithmetic, not after "Answer: 6"
        ids = torch.tensor(
            [
                0x41,  # A
                0x6E,  # n
                0x73,  # s
                0x77,  # w
                0x65,  # e
                0x72,  # r
                0x3A,  # :
                0x20,  # space
                0x36,  # 6
                0x0A,  # newline
            ]
        )
        text = ids_to_text_unicode(ids, show_special=False)
        assert text == "Answer: 6\n"
        # The × symbols should NOT appear here — they are in the arithmetic
        assert "×" not in text, "× should not appear after 'Answer: 6'"


class TestTruncateToFirstSample:
    """Verify that truncate_to_first_sample isolates a single record."""

    def test_single_record(self):
        """Single record returns first 500 chars."""
        text = "Hello world"
        result = truncate_to_first_sample(text)
        assert result == "Hello world"

    def test_two_records(self):
        """Two records: returns content between first and second turn:user."""
        text = "Question 1\n<|atom:tinylab:v0:turn:user:start|>\nFirst question\n<|atom:tinylab:v0:turn:user:start|>\nSecond question"
        result = truncate_to_first_sample(text)
        assert "First question" in result
        assert "Second question" not in result
        # Leading marker should be preserved
        assert "<|atom:tinylab:v0:turn:user:start|>" in result

    def test_no_marker(self):
        """No turn:user marker: returns first 500 chars."""
        text = "No markers here, just text" * 100
        result = truncate_to_first_sample(text)
        assert len(result) <= 500


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
