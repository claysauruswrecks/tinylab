"""Character-level Unicode tokenizer with byte-level encoding."""

from __future__ import annotations


class UnicodeTokenizer:
    """Tokenizes text by encoding each character as UTF-8 bytes.

    Optional *special_tokens* are assigned the highest IDs
    (*vocab_size* - N .. *vocab_size* - 1) so that byte encoding
    always occupies 0 .. *vocab_size* - N - 1.  This keeps special
    token IDs stable even when the vocabulary grows.

    Parameters:
        vocab_size: Size of the tokenizer vocabulary.
        special_tokens: List of special-token strings whose IDs
            (vocab_size - N .. vocab_size - 1) are reserved.
            Defaults to an empty list for backward compatibility.
    """

    def __init__(
        self,
        vocab_size: int = 512,
        special_tokens: list[str] | None = None,
    ) -> None:
        if vocab_size < 1:
            raise ValueError("vocab_size must be >= 1")
        self._vocab_size: int = vocab_size
        self._special_tokens: list[str] = special_tokens or []
        self._num_special: int = len(self._special_tokens)
        # Byte encoding occupies 0 .. (vocab_size - num_special - 1)
        self._byte_max: int = vocab_size - self._num_special - 1

    @property
    def vocab_size(self) -> int:
        return self._vocab_size

    @property
    def special_tokens(self) -> list[str]:
        """The list of reserved special-token strings."""
        return self._special_tokens

    @property
    def byte_max(self) -> int:
        """Maximum byte-encoding ID (inclusive).  Special tokens are above this."""
        return self._byte_max

    def _build_special_map(self) -> dict[str, int]:
        """Return {special_token_string: assigned_id}."""
        n = self._num_special
        return {tok: self._vocab_size - n + i for i, tok in enumerate(self._special_tokens)}

    def encode(self, text: str) -> list[int]:
        """Encode a single text string to token IDs.

        Scans the text for known special-token substrings and emits their
        fixed IDs (vocab_size - N .. vocab_size - 1).  All other characters
        are UTF-8 byte-encoded using IDs in 0 .. byte_max.

        Args:
            text: Input text string.

        Returns:
            List of token IDs.
        """
        ids: list[int] = []
        special_map = self._build_special_map()

        i = 0
        while i < len(text):
            # Check if any special token matches at position i
            matched = False
            for tok, tok_id in special_map.items():
                if text[i:i + len(tok)] == tok:
                    ids.append(tok_id)
                    i += len(tok)
                    matched = True
                    break
            if not matched:
                # Byte-encode this character
                try:
                    for b in text[i].encode("utf-8"):
                        ids.append(min(b, self._byte_max))
                except (UnicodeEncodeError, UnicodeDecodeError):
                    pass
                i += 1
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

        Each special token is mapped to its fixed ID (vocab_size - N .. vocab_size - 1).
        All other text is UTF-8 byte-encoded using IDs in 0 .. byte_max.
        """
        special_map = self._build_special_map()

        input_ids: list[list[int]] = []

        for text in texts:
            ids: list[int] = []
            if text in special_map:
                ids = [special_map[text]]
            else:
                ids = self.encode(text)
            input_ids.append(ids)

        return {"input_ids": input_ids}

    def __repr__(self) -> str:
        return f"UnicodeTokenizer(vocab_size={self._vocab_size}, special_tokens={len(self._special_tokens)})"
