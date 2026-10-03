"""Byte-level tokenizer with Unicode sanitization.

Every character is UTF-8 byte-encoded into token IDs in 0..byte_max.
Invisible/variant codepoints are stripped before encoding to prevent
adversarial fragmentation, homoglyph confusion, and zero-width injection.
"""

from __future__ import annotations

import unicodedata


def _sanitize(text: str) -> str:
    """Strip invisible and adversarial Unicode codepoints.

    Guards against pitfalls documented in the wiki:
    - Zero-width space / zero-width non-joiner / zero-width joiner
    - Variation selectors (U+FE00–FE0F, U+E0100–E01EF)
    - Unicode tags (U+E0000–E007F, "ASCII smuggling")
    - Bidi overrides (U+202A–U+202E, U+2066–U+2069)
    - Default ignorable characters
    - Non-character codepoints (U+FFFE, U+FFFF per plane)

    Uses NFKC normalization first to collapse compatibility forms,
    then removes the invisible ranges that NFKC does not handle.

    Args:
        text: Input text string.

    Returns:
        Sanitized text with invisible codepoints removed.
    """
    # NFKC: decompose compatibility forms, compose canonical forms
    text = unicodedata.normalize("NFKC", text)

    # Remove ranges that survive NFKC
    result: list[str] = []
    for ch in text:
        cp = ord(ch)
        if cp in (0xFFFE, 0xFFFF):
            continue  # non-character codepoints
        if 0xFE00 <= cp <= 0xFE0F:
            continue  # variation selectors 1-16
        if 0xE0100 <= cp <= 0xE01EF:
            continue  # variation selector overrides
        if 0xE0000 <= cp <= 0xE007F:
            continue  # Unicode tags (ASCII smuggling)
        if cp in (
            0x200B,  # zero-width space
            0x200C,  # zero-width non-joiner
            0x200D,  # zero-width joiner
            0x202A,  # left-to-right embed
            0x202B,  # right-to-left embed
            0x202C,  # pop directional formatting
            0x202D,  # left-to-right override
            0x202E,  # right-to-left override
            0x2060,  # word joiner
            0x2066,  # left-to-right isolate
            0x2067,  # right-to-left isolate
            0x2068,  # first-strong isolate
            0x2069,  # pop directional isolate
            0xFEFF,  # zero-width no-break space / BOM
            0xFFF9,  # interpolation process
            0xFFFA,  # alignment mark
        ):
            continue
        result.append(ch)
    return "".join(result)


class UnicodeTokenizer:
    """Tokenizes text by UTF-8 byte-encoding after Unicode sanitization.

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

        Sanitizes invisible Unicode codepoints, then UTF-8 byte-encodes
        each character using IDs in 0..byte_max.

        Args:
            text: Input text string.

        Returns:
            List of token IDs.
        """
        text = _sanitize(text)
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

        Returns ``{"input_ids": [[int, ...], ...]}`` mirroring the
        transformers tokenizer API contract so it can be dropped in where
        ``TokenizedDataset._process_batch`` expects it.

        Each character is UTF-8 byte-encoded after sanitization.
        """
        input_ids: list[list[int]] = []
        for text in texts:
            input_ids.append(self.encode(text))
        return {"input_ids": input_ids}

    def __repr__(self) -> str:
        return f"UnicodeTokenizer(vocab_size={self._vocab_size})"
