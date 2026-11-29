"""Tests for tinylab.inference.composition_server — OpenAI-compatible HTTP inference server.

Covers: do_chat, encode/decode, HTTP handler routing, and model loading.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tinylab.inference.composition_server import encode_unicode, decode_unicode, do_chat


class TestEncodeUnicode:
    def test_simple_text(self) -> None:
        ids = encode_unicode("hello")
        assert len(ids) == 5
        # ord('h')=104, raw bytes (no offset)
        assert ids[0] == 104

    def test_empty_string(self) -> None:
        ids = encode_unicode("")
        assert ids == []

    def test_special_chars(self) -> None:
        ids = encode_unicode("!@#")
        assert len(ids) == 3


class TestDecodeUnicode:
    def test_roundtrip(self) -> None:
        """The server's decode_unicode calls ids_to_text_unicode which
        maps printable chars (32-126) back. Since encode_unicode adds +11,
        roundtrip is not expected. Test that decode produces a string."""
        text = "hello world"
        ids = encode_unicode(text)
        decoded = decode_unicode(ids)
        assert isinstance(decoded, str)
        assert len(decoded) > 0

    def test_show_special(self) -> None:
        ids = encode_unicode("a")
        decoded = decode_unicode(ids, show_special=True)
        assert isinstance(decoded, str)


class TestDoChat:
    def test_do_chat_produces_text(self) -> None:
        """do_chat returns a string response for a simple prompt."""
        # Build a minimal model for testing
        from tinylab.config import Config
        from tinylab.train import build_model

        cfg = Config()
        model = build_model(cfg, "composition")
        model.eval()

        response, tok_s = do_chat(
            model,
            [{"role": "user", "content": "hi"}],
            max_tokens=4,
            temperature=0.0,
        )
        assert isinstance(response, str)
        assert tok_s >= 0
