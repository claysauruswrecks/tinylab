"""Character-level Unicode tokenizer with byte-level encoding."""

from __future__ import annotations


class UnicodeTokenizer:
    """Tokenizes text by encoding each character as UTF-8 bytes.

    Optional *special_tokens* reserve the first N IDs (0..N-1) for
    protocol-level markers.  Byte encoding starts at ID N (the
    ``reserved_offset``) so that byte 0 maps to *offset*, not 0.

    Parameters:
        vocab_size: Size of the tokenizer vocabulary.
        special_tokens: List of special-token strings whose IDs (0..N-1)
            are reserved.  Defaults to an empty list for backward
            compatibility.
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
        self._reserved_offset: int = len(self._special_tokens)

    @property
    def vocab_size(self) -> int:
        return self._vocab_size

    @property
    def special_tokens(self) -> list[str]:
        """The list of reserved special-token strings."""
        return self._special_tokens

    @property
    def reserved_offset(self) -> int:
        """Byte-encoding starts at this ID (equal to len(special_tokens))."""
        return self._reserved_offset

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

        Each special token is mapped to its fixed ID (0..N-1).
        All other text is UTF-8 byte-encoded starting at ID ``reserved_offset``.
        """
        # Build lookup: special_token_string -> fixed ID (0..N-1)
        special_map: dict[str, int] = {}
        for i, tok in enumerate(self._special_tokens):
            special_map[tok] = i

        input_ids: list[list[int]] = []
        clamped = self._vocab_size - 1
        offset = self._reserved_offset

        for text in texts:
            ids: list[int] = []
            # Check if the entire text is a known special token
            if text in special_map:
                ids = [special_map[text]]
            else:
                # Otherwise byte-encode each character's UTF-8 bytes
                try:
                    encoded = text.encode("utf-8")
                except (UnicodeEncodeError, UnicodeDecodeError):
                    ids = [0]
                else:
                    for b in encoded:
                        token_id = min(offset + b, clamped)
                        ids.append(token_id)
            input_ids.append(ids)

        return {"input_ids": input_ids}

    def __repr__(self) -> str:
        return f"UnicodeTokenizer(vocab_size={self._vocab_size})"
