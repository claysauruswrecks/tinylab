"""Tests for TokenizedDataset tokenizer_type integration."""

import pytest

from m2r.data import TokenizedDataset, UnicodeTokenizer, create_dataset
from m2r.data.dataset import ensure_tokenizer


class TestDatasetTokenizerTypes:
    """Integration tests for the dual-tokenizer feature in TokenizedDataset."""

    def test_bpe_imports(self) -> None:
        """m2r.data.TokenizedDataset imports without errors."""
        # Import already succeeded above (module-level); assert it's a real class.
        assert TokenizedDataset is not None

    def test_unicode_imports(self) -> None:
        """from m2r.data import UnicodeTokenizer works."""
        assert UnicodeTokenizer is not None

    def test_dataset_unicode_instantiate(self) -> None:
        """TokenizedDataset(tokenizer_type='unicode', vocab_size=256) creates tokenizer with correct vocab_size."""
        ds = TokenizedDataset(tokenizer_type="unicode", vocab_size=256)
        assert isinstance(ds.tokenizer, UnicodeTokenizer)
        assert ds.tokenizer.vocab_size == 256

    def test_dataset_unicode_vocab_property(self) -> None:
        """dataset.vocab_size returns the UnicodeTokenizer's vocab_size."""
        ds = TokenizedDataset(tokenizer_type="unicode", vocab_size=1024)
        assert ds.vocab_size == 1024

    def test_create_dataset_unicode(self) -> None:
        """create_dataset(tokenizer_type='unicode', vocab_size=512) works."""
        ds = create_dataset(tokenizer_type="unicode", vocab_size=512)
        assert isinstance(ds.tokenizer, UnicodeTokenizer)
        assert ds.tokenizer.vocab_size == 512

    def test_invalid_tokenizer_type(self) -> None:
        """TokenizedDataset(tokenizer_type='invalid') raises ValueError."""
        with pytest.raises(ValueError, match="Unknown tokenizer_type"):
            TokenizedDataset(tokenizer_type="invalid")
