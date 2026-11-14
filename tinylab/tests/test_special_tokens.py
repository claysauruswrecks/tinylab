"""Tests for Phase 4b: special_tokens PUA token registry (tinylab.data.special_tokens).

Tests:
- SPECIAL_TOKEN_PUA mapping completeness
- PUA code points in SPUA-A range
- Reverse lookup (PUA_TO_NAME)
- pua_to_str, name_to_pua, name_to_str functions
- SPECIAL_TOKEN_NAMES consistency
"""

from __future__ import annotations


# ===================================================================
# Special token registry tests
# ===================================================================


class TestSpecialTokenRegistry:
    """Test SPECIAL_TOKEN_PUA, PUA_TO_NAME, SPECIAL_TOKEN_NAMES."""

    def test_pua_mapping_exists(self):
        """All expected special tokens have PUA mappings."""
        from tinylab.data.special_tokens import SPECIAL_TOKEN_PUA

        assert "<|atom:tinylab:v0:turn:user:start|>" in SPECIAL_TOKEN_PUA
        assert "<|atom:tinylab:v0:turn:assistant:start|>" in SPECIAL_TOKEN_PUA
        assert "<|atom:tinylab:v0:turn:assistant:reasoning:start|>" in SPECIAL_TOKEN_PUA
        assert "<|atom:tinylab:v0:turn:assistant:reasoning:end|>" in SPECIAL_TOKEN_PUA
        assert "<|atom:tinylab:v0:turn:assistant:answer:start|>" in SPECIAL_TOKEN_PUA
        assert "<|atom:tinylab:v0:turn:assistant:answer:end|>" in SPECIAL_TOKEN_PUA
        assert "<|atom:tinylab:v0:turn:user:reasoning:start|>" in SPECIAL_TOKEN_PUA
        assert "<|atom:tinylab:v0:turn:user:reasoning:end|>" in SPECIAL_TOKEN_PUA
        assert "<|atom:tinylab:v0:turn:user:tool_call:start|>" in SPECIAL_TOKEN_PUA
        assert "<|atom:tinylab:v0:turn:user:tool_call:end|>" in SPECIAL_TOKEN_PUA

    def test_pua_code_points_in_spua_range(self):
        """All PUA code points are in SPUA-A block (U+F0000+)."""
        from tinylab.data.special_tokens import SPECIAL_TOKEN_PUA

        for name, cp in SPECIAL_TOKEN_PUA.items():
            assert cp >= 0xF0000, f"{name} has code point {cp:#x} outside SPUA"

    def test_reverse_lookup(self):
        """PUA_TO_NAME correctly reverses SPECIAL_TOKEN_PUA."""
        from tinylab.data.special_tokens import PUA_TO_NAME, SPECIAL_TOKEN_PUA

        for name, cp in SPECIAL_TOKEN_PUA.items():
            assert PUA_TO_NAME[cp] == name


# ===================================================================
# PUA function tests
# ===================================================================


class TestPUAFunctions:
    """Test pua_to_str, name_to_pua, name_to_str."""

    def test_pua_to_str(self):
        """pua_to_str converts code point to Unicode character."""
        from tinylab.data.special_tokens import pua_to_str

        ch = pua_to_str(0xF0000)
        assert ch == chr(0xF0000)

    def test_name_to_pua(self):
        """name_to_pua returns correct code point."""
        from tinylab.data.special_tokens import name_to_pua

        assert name_to_pua("<|atom:tinylab:v0:turn:user:start|>") == 0xF0000
        assert name_to_pua("<|atom:tinylab:v0:turn:assistant:reasoning:end|>") == 0xF0003

    def test_name_to_str(self):
        """name_to_str converts name to Unicode character."""
        from tinylab.data.special_tokens import name_to_str

        ch = name_to_str("<|atom:tinylab:v0:turn:user:start|>")
        assert ch == chr(0xF0000)

    def test_all_names_have_str(self):
        """All named tokens can be converted to string."""
        from tinylab.data.special_tokens import SPECIAL_TOKEN_NAMES, name_to_str

        for name in SPECIAL_TOKEN_NAMES:
            ch = name_to_str(name)
            assert isinstance(ch, str)
            assert len(ch) == 1


# ===================================================================
# Token names tests
# ===================================================================


class TestTokenNames:
    """Test SPECIAL_TOKEN_NAMES consistency."""

    def test_names_list_complete(self):
        """SPECIAL_TOKEN_NAMES has same count as SPECIAL_TOKEN_PUA."""
        from tinylab.data.special_tokens import SPECIAL_TOKEN_NAMES, SPECIAL_TOKEN_PUA

        assert len(SPECIAL_TOKEN_NAMES) == len(SPECIAL_TOKEN_PUA)

    def test_names_match_keys(self):
        """SPECIAL_TOKEN_NAMES matches dict keys."""
        from tinylab.data.special_tokens import SPECIAL_TOKEN_NAMES, SPECIAL_TOKEN_PUA

        assert set(SPECIAL_TOKEN_NAMES) == set(SPECIAL_TOKEN_PUA.keys())

    def test_names_ordered(self):
        """SPECIAL_TOKEN_NAMES preserves insertion order."""
        from tinylab.data.special_tokens import SPECIAL_TOKEN_NAMES, SPECIAL_TOKEN_PUA

        assert SPECIAL_TOKEN_NAMES == list(SPECIAL_TOKEN_PUA.keys())
