---
---
title: V1 Tokenizer — Unicode vs BPE
created: 2026-09-23
updated: 2026-09-24
type: concept
tags: [tokenizer, bpe, unicode, v1, character-level, embedding]
sources: [tinylab/data/tokenizer.py, tinylab/data/special_tokens.py, tinylab/model/v1/config.py]
state: [CURRENT]
---

# V1 Tokenizer — Unicode vs BPE

M2R v1 uses a character-level Unicode tokenizer instead of BPE. This document compares the two approaches.

## Current V1 Tokenizer

V1 uses `UnicodeTokenizer` with 16,384 vocab size:

```python
# tinylab/data/tokenizer.py
class UnicodeTokenizer:
    def encode(self, text: str) -> list[int]:
        text = _sanitize(text)  # strip invisible Unicode
        ids = []
        for ch in text:
            for b in ch.encode("utf-8"):
                ids.append(min(b, byte_max))
        return ids
```

Each character is UTF-8 byte-encoded after sanitization. PUA special tokens encode as 4 bytes each (`F3 B0 80 XX`), flowing through the normal byte encoder.

### Unicode sanitization

`_sanitize()` strips invisible and adversarial codepoints before encoding:

| Range | Description | Wiki Pitfall |
|---|---|---|
| U+FE00–FE0F | Variation selectors 1–16 | Invisible suffix → extra byte tokens |
| U+E0100–E01EF | Variation selector overrides | Invisible suffix → extra byte tokens |
| U+E0000–E007F | Unicode tags (ASCII smuggling) | Hidden payload still tokenized |
| U+200B | Zero-width space | Fragments words |
| U+200C | Zero-width non-joiner | Fragments words |
| U+200D | Zero-width joiner | Fragments words |
| U+202A–U+202E | Bidi overrides | Invisible reordering |
| U+2066–U+2069 | Bidi isolates | Invisible reordering |
| U+FEFF | Zero-width no-break space / BOM | Invisible padding |
| U+FFFE, U+FFFF | Non-character codepoints | Glitch tokens |

NFKC normalization is applied first to collapse compatibility forms. This prevents **incomplete UTF-8 token artifacts**, **variation-selector suffixes**, and **Unicode tag smuggling** documented in [[bpe-adversarial-vulnerabilities]].

## BPE vs Unicode Comparison

| Aspect | BPE (Nemotron 16k) | Unicode (V1 default) |
|---|---|---|
| Vocabulary | 16,384 entries (clipped from 131,072) | 16,384 (11 special + 16,373 byte slots) |
| Embedding table | 16,384 × 256 = 4.2M params | 16,384 × 256 = 4.2M params (same config) |
| Sequence length | 1,024 tokens (~4-8K chars) | 8,192 chars (~8K tokens) |
| Encoding | Subword merges from corpus | UTF-8 byte-by-byte (no merge tables) |
| Vocabulary quality | Clips rare bytes, merges common patterns | Covers full byte range (0-255) |

## Unicode Tokenizer Properties

```python
class UnicodeTokenizer:
    # NFKC normalize + strip invisible codepoints
    # UTF-8 byte-by-byte encoding into 0..byte_max
    # PUA special tokens flow through the same byte encoder
    
    def encode(self, text: str) -> list[int]:
        text = _sanitize(text)
        ids = []
        for ch in text:
            for b in ch.encode("utf-8"):
                ids.append(min(b, byte_max))
        return ids
```

## Properties

- **No merge tables:** simpler pipeline, no vocabulary-clipping artifacts
- **Full byte coverage:** all 256 byte values mapped to IDs 0-255 (clamped to vocab_size-1)
- **Unicode sanitization:** NFKC normalization + invisible codepoint stripping before encoding
- **PUA special tokens:** encoded as 4-byte UTF-8 sequences, flowing through the byte encoder
- **Homoglyph-resistant:** NFKC normalization collapses compatibility forms; Cyrillic/Greek lookalikes remain distinct (model must learn equivalence through training)
- **Adversarial-resistant:** variation selectors, zero-width chars, bidi overrides, and Unicode tags are stripped before encoding
- **Clamped vocab:** IDs capped at `vocab_size - 1` for bytes outside range
- **Transformers-compatible:** returns ``{"input_ids": [[int, ...], ...]}`` dict

## When to use

- V1 models: Unicode tokenizer is the default (`vocab_size: 16384`)
- Training where vocabulary size matters more than token semantics
- Any model where you want simpler tokenizer pipeline

## Related

- [[tokenizer-free-models|Tokenizer-Free Models]] — byte-level models without any tokenizer
- [[bpe-adversarial-vulnerabilities|BPE Adversarial Vulnerabilities]] — BPE exploitation vectors
- [[vocab-surgery|Vocabulary Surgery]] — vocabulary optimization strategies
- [[token-primitives|Token Primitives]] — special token definitions
