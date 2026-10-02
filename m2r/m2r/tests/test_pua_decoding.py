"""Tests for PUA decoding and snapshot truncation logic.

These tests extract the core functions from train.py and test them
in isolation, so they can run without loading the full training loop.

Covers:
- ids_to_text_unicode correctly decodes PUA 4-byte sequences
- truncate_to_first_sample captures content between turn markers
- Snapshot output shows readable markers, not raw PUA characters
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

import pytest
from m2r.data.special_tokens import SPECIAL_TOKEN_PUA


# ── Extract the exact logic from train.py for testing ──────────────────

def _ids_to_text_unicode(ids, show_special=True):
    """Exact copy of ids_to_text_unicode from train.py (lines 654-747)."""
    # Build pua_to_name mapping
    pua_to_name = {}
    for name, cp in SPECIAL_TOKEN_PUA.items():
        offset = cp - 0xF0000
        pua_to_name[offset] = f"<|atom:m2rlab:v0:{name}|>"

    if isinstance(ids, list):
        tid_list = ids
    else:
        tid_list = [int(x) for x in ids]

    parts = []
    i = 0
    n = len(tid_list)
    while i < n:
        # Check for PUA 4-byte sequence BEFORE skipping pad tokens
        if (i + 3 < n and
            tid_list[i] == 0xF3 and tid_list[i+1] == 0xB0 and
            tid_list[i+2] == 0x80):
            fourth_byte_val = tid_list[i+3] & 0x0F
            if fourth_byte_val in pua_to_name:
                marker = pua_to_name[fourth_byte_val]
                if show_special:
                    parts.append(marker)
                i += 4
                continue
            else:
                # Unknown PUA offset — emit as raw bytes
                for j in range(4):
                    parts.append(chr(tid_list[i+j]))
                i += 4
                continue

        # Skip pad tokens
        if tid_list[i] == 0:
            i += 1
            continue

        # Regular byte token
        parts.append(chr(tid_list[i]))
        i += 1

    return "".join(parts)


def _truncate_to_first_sample(text):
    """Exact copy of truncate_to_first_sample from train.py (lines 750-772)."""
    if "turn:user" not in text:
        return text[:500]

    # Find first and second turn:user markers
    first_pos = text.index("<|atom:m2rlab:v0:turn:user|>")
    after_first = text[first_pos + len("<|atom:m2rlab:v0:turn:user|>"):]
    second_pos = after_first.find("<|atom:m2rlab:v0:turn:user|>")
    if second_pos >= 0:
        truncated = after_first[:second_pos]
    else:
        truncated = after_first

    return truncated


# ── Test helpers ────────────────────────────────────────────────────────

def _build_pua_token_list():
    """Build a list of token IDs that represents a real training batch.
    
    Structure:
    - turn:user PUA marker (F3 B0 80 00)
    - Some regular byte tokens (the actual content)
    - turn:assistant PUA marker (F3 B0 80 01)
    - More regular byte tokens
    - reasoning:start PUA marker (F3 B0 80 02)
    - More regular byte tokens
    """
    tokens = []
    # turn:user marker
    tokens.extend([0xF3, 0xB0, 0x80, 0x00])
    # Some content bytes (simple ASCII: "hello world")
    for c in "hello world":
        tokens.append(ord(c))
    # turn:assistant marker
    tokens.extend([0xF3, 0xB0, 0x80, 0x01])
    # More content
    for c in "how are you?":
        tokens.append(ord(c))
    # reasoning:start marker
    tokens.extend([0xF3, 0xB0, 0x80, 0x02])
    # More content
    for c in "thinking...":
        tokens.append(ord(c))
    # pad tokens
    tokens.extend([0] * 10)
    return tokens


def _build_pua_with_double_turn_user():
    """Build tokens with two turn:user markers for truncate test.
    
    Structure:
    - turn:user marker (start of sample 1)
    - Content for sample 1
    - turn:user marker (start of sample 2)
    - Content for sample 2
    - turn:assistant marker
    - Content
    """
    tokens = []
    # First turn:user
    tokens.extend([0xF3, 0xB0, 0x80, 0x00])
    for c in "first sample content here":
        tokens.append(ord(c))
    # Second turn:user
    tokens.extend([0xF3, 0xB0, 0x80, 0x00])
    for c in "second sample content here":
        tokens.append(ord(c))
    # turn:assistant
    tokens.extend([0xF3, 0xB0, 0x80, 0x01])
    for c in "assistant response":
        tokens.append(ord(c))
    return tokens


# ── Tests ──────────────────────────────────────────────────────────────

class TestPUADecoding:
    """Test that ids_to_text_unicode correctly decodes PUA sequences."""
    
    def test_pua_turn_user_decoded(self):
        tokens = _build_pua_token_list()
        text = _ids_to_text_unicode(tokens, show_special=True)
        assert "<|atom:m2rlab:v0:turn:user|>" in text
        assert '\uf0000' not in text
        
    def test_pua_turn_assistant_decoded(self):
        tokens = _build_pua_token_list()
        text = _ids_to_text_unicode(tokens, show_special=True)
        assert "<|atom:m2rlab:v0:turn:assistant|>" in text
        assert '\uf0001' not in text
        
    def test_pua_reasoning_start_decoded(self):
        tokens = _build_pua_token_list()
        text = _ids_to_text_unicode(tokens, show_special=True)
        assert "<|atom:m2rlab:v0:reasoning:start|>" in text
        assert '\uf0002' not in text
        
    def test_content_preserved(self):
        tokens = _build_pua_token_list()
        text = _ids_to_text_unicode(tokens, show_special=True)
        assert "hello world" in text
        assert "how are you?" in text
        assert "thinking..." in text
        
    def test_no_raw_pua_chars(self):
        tokens = _build_pua_token_list()
        text = _ids_to_text_unicode(tokens, show_special=True)
        for ch in text:
            cp = ord(ch)
            assert not (0xF0000 <= cp <= 0xF000E), \
                f"Found raw PUA character U+{cp:04X} in decoded text"
                
    def test_pua_fourth_byte_masking(self):
        # Fourth byte = 0x80 (offset 0, turn:user)
        tokens_0 = [0xF3, 0xB0, 0x80, 0x80]
        text_0 = _ids_to_text_unicode(tokens_0, show_special=True)
        assert "<|atom:m2rlab:v0:turn:user|>" in text_0
        
        # Fourth byte = 0x81 (offset 1, turn:assistant)
        tokens_1 = [0xF3, 0xB0, 0x80, 0x81]
        text_1 = _ids_to_text_unicode(tokens_1, show_special=True)
        assert "<|atom:m2rlab:v0:turn:assistant|>" in text_1
        
    def test_pad_tokens_skipped(self):
        tokens = [0xF3, 0xB0, 0x80, 0x00, 0, 0, 0, 0, 0]
        text = _ids_to_text_unicode(tokens, show_special=True)
        assert "<|atom:m2rlab:v0:turn:user|>" in text
        assert '\x00' not in text


class TestTruncateToFirstSample:
    """Test truncate_to_first_sample captures content between turn markers."""
    
    def test_captures_content_between_turn_markers(self):
        tokens = _build_pua_with_double_turn_user()
        text = _ids_to_text_unicode(tokens, show_special=True)
        truncated = _truncate_to_first_sample(text)
        
        assert "first sample content here" in truncated
        assert "second sample content here" not in truncated
        
    def test_no_double_marker_returns_full(self):
        tokens = _build_pua_token_list()
        text = _ids_to_text_unicode(tokens, show_special=True)
        truncated = _truncate_to_first_sample(text)
        
        assert "hello world" in truncated
        assert "how are you?" in truncated
        assert "thinking..." in truncated


class TestSnapshotOutput:
    """Test that snapshot output is readable and correct."""
    
    def test_snapshot_no_null_bytes(self):
        tokens = _build_pua_token_list()
        text = _ids_to_text_unicode(tokens, show_special=True)
        assert '\x00' not in text
        
    def test_snapshot_no_raw_pua(self):
        tokens = _build_pua_token_list()
        text = _ids_to_text_unicode(tokens, show_special=True)
        pua_count = sum(1 for ch in text if 0xF0000 <= ord(ch) <= 0xF000E)
        assert pua_count == 0, f"Found {pua_count} raw PUA characters"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
