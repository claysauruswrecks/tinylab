"""Character-level Unicode tokenizer with byte-level encoding.

Every character is encoded as its UTF-8 bytes, each mapped to a token
ID in 0..byte_max.  No special-token list — any character (including
PUA code points) flows through the normal byte encoder.
"""

from __future__ import annotations


class UnicodeTokenizer:
    """Tokenizes text by encoding each character as UTF-8 bytes.

    Parameters:
        vocab_size: Size of the tokenizer vocabulary.
    """

    def __init__(self, vocab_size: int = 512) -> None:
        if vocab_size < 1:
            raise ValueError("vocab_size must be >= 1")
        self._vocab_size: int = vocab_size
        self._byte_max: int = vocab_size - 1

    @property
    def vocab_size(self) -> int:
        return self._vocab_size

    @property
    def byte_max(self) -> int:
        """Maximum byte-encoding ID (inclusive)."""
        return self._byte_max

    def encode(self, text: str) -> list[int]:
        """Encode a single text string to token IDs.

        Every character is UTF-8 byte-encoded using IDs in 0..byte_max.

        Args:
            text: Input text string.

        Returns:
            List of token IDs.
        """
        ids: list[int] = []
        for ch in text:
            try:
                for b in ch.encode("utf-8"):
                    ids.append(min(b, self._byte_max))
            except (UnicodeEncodeError, UnicodeDecodeError):
                pass
        return ids

    def __call__(
        self,
        texts: list[str],
        truncation: bool = False,
        padding: bool = False,
        return_tensors: str | None = None,
    ) -> dict[str, list[list[int]]]:
        """Tokenize a batch of strings.

        Returns {"input_ids": [[int, ...], ...]} mirroring the transformers
        tokenizer API contract so it can be dropped in where
        ``TokenizedDataset._process_batch`` expects it.

        Each character is UTF-8 byte-encoded using IDs in 0..byte_max.
        """
        input_ids: list[list[int]] = []
        for text in texts:
            input_ids.append(self.encode(text))
        return {"input_ids": input_ids}

    def __repr__(self) -> str:
        return f"UnicodeTokenizer(vocab_size={self._vocab_size})"
