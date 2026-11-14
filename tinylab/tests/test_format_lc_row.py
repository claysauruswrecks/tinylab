"""Tests for TokenizedDataset._format_lc_row output.

Covers PUA marker presence (8 used markers), order, content preservation,
newlines, and guards against accidental inclusion of unused markers.
"""

from __future__ import annotations

import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).parents[1]))

import pytest

from tinylab.data.special_tokens import SPECIAL_TOKEN_PUA, SPECIAL_TOKEN_NAMES


# Markers actually used by _format_lc_row (8 markers)
_FORMAT_LC_MARKERS = [
    "<|atom:tinylab:v0:turn:user:start|>",
    "<|atom:tinylab:v0:turn:user:end|>",
    "<|atom:tinylab:v0:turn:assistant:start|>",
    "<|atom:tinylab:v0:turn:assistant:reasoning:start|>",
    "<|atom:tinylab:v0:turn:assistant:reasoning:end|>",
    "<|atom:tinylab:v0:turn:assistant:answer:start|>",
    "<|atom:tinylab:v0:turn:assistant:answer:end|>",
    "<|atom:tinylab:v0:turn:assistant:end|>",
]

# Markers defined but NOT used by _format_lc_row
_UNUSED_MARKERS = [n for n in SPECIAL_TOKEN_NAMES if n not in _FORMAT_LC_MARKERS]


class TestFormatLCRow:
    """Verify _format_lc_row produces correct PUA marker sequence."""

    def _make_ds(self):
        from tinylab.data.dataset import TokenizedDataset
        return TokenizedDataset(
            seq_length=64,
            vocab_size=16384,
            tokenizer_type="unicode",
            data_source="arithmetic",
            seed=42,
            num_samples=1,
            window=128,
        )

    def test_format_lc_row_contains_all_used_markers(self):
        """All 7 PUA markers used in _format_lc_row appear in output."""
        ds = self._make_ds()
        result = ds._format_lc_row("What is 2+2?", "4", "2 plus 2 equals 4.")
        for name in _FORMAT_LC_MARKERS:
            pua_char = chr(SPECIAL_TOKEN_PUA[name])
            assert pua_char in result, f"Missing PUA marker for {name}"

    def test_format_lc_row_uses_only_7_markers(self):
        """_format_lc_row uses exactly 7 markers, not all 12 defined."""
        ds = self._make_ds()
        result = ds._format_lc_row("Q", "A", "S")
        for name in _UNUSED_MARKERS:
            pua_char = chr(SPECIAL_TOKEN_PUA[name])
            assert pua_char not in result, (
                f"Unused marker {name} should not appear in _format_lc_row"
            )

    def test_format_lc_row_marker_order(self):
        """Markers appear in the documented order."""
        ds = self._make_ds()
        result = ds._format_lc_row("Q", "A", "S")
        positions = []
        for name in _FORMAT_LC_MARKERS:
            pua_char = chr(SPECIAL_TOKEN_PUA[name])
            pos = result.index(pua_char)
            positions.append((name, pos))
        ordered = sorted(positions, key=lambda x: x[1])
        assert [name for name, _ in ordered] == _FORMAT_LC_MARKERS

    def test_format_lc_row_content_preserved(self):
        """Problem, answer, solution text appears in formatted output."""
        ds = self._make_ds()
        result = ds._format_lc_row("Multiply 3 by 7", "21", "3 times 7 is 21.")
        assert "Multiply 3 by 7" in result
        assert "21" in result
        assert "3 times 7 is 21" in result

    def test_format_lc_row_newlines_between_parts(self):
        """Newlines separate each section marker from its content."""
        ds = self._make_ds()
        result = ds._format_lc_row("Q", "A", "S")
        ta_pua = chr(SPECIAL_TOKEN_PUA["<|atom:tinylab:v0:turn:assistant:start|>"])
        reasoning_start_pua = chr(SPECIAL_TOKEN_PUA["<|atom:tinylab:v0:turn:assistant:reasoning:start|>"])
        ta_pos = result.index(ta_pua)
        rs_pos = result.index(reasoning_start_pua)
        between = result[ta_pos + 1 : rs_pos]
        assert "\n" in between

    def test_format_lc_row_unused_markers_not_present(self):
        """tool_call:start, tool_result:start, etc. are NOT in output."""
        ds = self._make_ds()
        result = ds._format_lc_row("Q", "A", "S")
        for name in _UNUSED_MARKERS:
            pua_char = chr(SPECIAL_TOKEN_PUA[name])
            assert pua_char not in result
