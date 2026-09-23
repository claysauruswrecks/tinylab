"""Character-level Unicode tokenizer with byte-level encoding."""

from __future__ import annotations


class UnicodeTokenizer:
    """Tokenizes text by encoding each character as UTF-8 bytes.

    Each byte value (0-255) maps to a deterministic token ID.
    Byte values >= vocab_size are clamped to vocab_size - 1.
    Unknown / invalid characters fall back to <unk> token (ID 0).
    """

    def __init__(self, vocab_size: int = 512) -> None:
        if vocab_size < 1:
            raise ValueError("vocab_size must be >= 1")
        self._vocab_size: int = vocab_size

    @property
    def vocab_size(self) -> int:
        return self._vocab_size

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
        """
        input_ids: list[list[int]] = []
        clamped = self._vocab_size - 1

        for text in texts:
            ids: list[int] = []
            try:
                encoded = text.encode("utf-8")
            except (UnicodeEncodeError, UnicodeDecodeError):
                # Unknown / unencodable text → <unk>
                ids = [0]
            else:
                for b in encoded:
                    if b == 0:
                        # NUL byte maps to <unk>
                        ids.append(0)
                    elif b <= clamped:
                        ids.append(b)
                    else:
                        # Clamp high byte values
                        ids.append(clamped)
            input_ids.append(ids)

        return {"input_ids": input_ids}

    def __repr__(self) -> str:
        return f"UnicodeTokenizer(vocab_size={self._vocab_size})"
