"""Tests for ClosedVocabTokenizer exported from tinylab.data."""

import json
import tempfile
from pathlib import Path


from tinylab.data import ClosedVocabTokenizer


class TestClosedVocabExport:
    """Tests that ClosedVocabTokenizer is importable from tinylab.data."""

    def test_import(self):
        """ClosedVocabTokenizer, Builder, Config, and build_closed_vocab are importable from tinylab.data."""
        from tinylab.data import (
            ClosedVocabBuilder,
            ClosedVocabConfig,
            ClosedVocabTokenizer,
            build_closed_vocab,
        )

        assert ClosedVocabTokenizer is not None
        assert ClosedVocabBuilder is not None
        assert ClosedVocabConfig is not None
        assert callable(build_closed_vocab)

    def test_build_and_encode(self):
        """build_closed_vocab produces a tokenizer that encodes text."""
        from tinylab.data import build_closed_vocab

        texts = [
            "the quick brown fox jumps over the lazy dog",
            "hello world",
        ]
        tokenizer = build_closed_vocab(texts, vocab_size=1024, min_freq=1)
        result = tokenizer.encode("hello")
        assert isinstance(result, list)
        assert all(isinstance(x, int) for x in result)

    def test_vocab_size_property(self):
        """ClosedVocabTokenizer has a vocab_size property that is a positive int."""
        from tinylab.data import build_closed_vocab

        texts = [
            "the quick brown fox jumps over the lazy dog",
            "hello world this is a test of the closed vocabulary",
            "machine learning and natural language processing",
        ]
        tokenizer = build_closed_vocab(texts, vocab_size=512, min_freq=1)
        assert isinstance(tokenizer.vocab_size, int)
        assert tokenizer.vocab_size > 0

    def test_batch_call_interface(self):
        """ClosedVocabTokenizer.__call__ returns dict with input_ids."""
        from tinylab.data import build_closed_vocab

        tokenizer = build_closed_vocab(["test"], vocab_size=512, min_freq=1)
        result = tokenizer(["hello", "world"])
        assert "input_ids" in result
        assert len(result["input_ids"]) == 2

    def test_save_load(self):
        """ClosedVocabTokenizer.save() and load() round-trip correctly."""
        from tinylab.data import build_closed_vocab

        tokenizer = build_closed_vocab(["test sentence"], vocab_size=512, min_freq=1)

        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "vocab.json"
            tokenizer.save(path)

            # Verify JSON is valid
            data = json.loads(path.read_text())
            assert "vocab" in data
            assert "special_tokens" in data
            assert "byte_start" in data

            loaded = ClosedVocabTokenizer.load(path)
            assert loaded.vocab_size == tokenizer.vocab_size

            # Same encode result
            orig = tokenizer.encode("test")
            load_result = loaded.encode("test")
            assert orig == load_result
