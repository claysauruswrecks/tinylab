---
title: V1 Tokenizer — Unicode vs BPE
created: 2026-09-23
updated: 2026-09-24
type: concept
tags: [tokenizer, bpe, unicode, v1, character-level, embedding]
sources: [m2r/m2r/data/tokenizer.py, m2r/m2r/data/special_tokens.py, m2r/m2r/model/v1/config.py]
state: [CURRENT]
---

# V1 Tokenizer — Unicode vs BPE

M2R v1 uses a character-level Unicode tokenizer instead of BPE. This document compares the two approaches.

## Current V1 Tokenizer

V1 uses `UnicodeTokenizer` with 16,384 vocab size and 11 special tokens:

```python
# m2r/data/special_tokens.py
SPECIAL_TOKEN_PUA: dict[str, int] = {
    "turn:user": 0xF0000,
    "turn:assistant": 0xF0001,
    "reasoning:start": 0xF0002,
    "reasoning:end": 0xF0003,
    "tool_call:start": 0xF0004,
    "tool_call:end": 0xF0005,
    "tool_result:start": 0xF0006,
    "tool_result:end": 0xF0007,
    "final:start": 0xF0008,
    "final:end": 0xF0009,
    "eot": 0xF000A,
    "think": 0xF000B,
    "/think": 0xF000C,
    "answer": 0xF000D,
    "/answer": 0xF000E,
}
```

Each PUA code point encodes as 4 UTF-8 bytes (`F3 B0 80 XX`), which the UnicodeTokenizer byte-encodes naturally as 4 token IDs. No fixed-ID reservation needed — everything flows through the normal byte encoder.

Tokens 0-10 are reserved for special tokens. UTF-8 byte encoding starts at ID 11 (reserved_offset = 11).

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
    # Each character encoded as its UTF-8 bytes
    # Special tokens get fixed IDs 0..N-1
    # Regular text: byte-by-byte encoding from reserved_offset
    
    def __call__(self, texts):
        for text in texts:
            if text in special_tokens:
                ids = [fixed_id]  # Special token → single ID
            else:
                ids = [reserved_offset + b for b in text.encode("utf-8")]
```

## Properties

- **No merge tables:** simpler pipeline, no vocabulary-clipping artifacts
- **Full byte coverage:** all 256 byte values mapped to IDs 11-266
- **Clamped vocab:** IDs capped at `vocab_size - 1` for bytes outside range
- **Special tokens:** registered separately with fixed IDs
- **Transformers-compatible:** returns `{"input_ids": [[int, ...], ...]}` dict

## When to use

- V1 models: Unicode tokenizer is the default (`vocab_size: 16384`)
- Training where vocabulary size matters more than token semantics
- Any model where you want simpler tokenizer pipeline

## Related

- [[tokenizer-free-models|Tokenizer-Free Models]] — byte-level models without any tokenizer
- [[bpe-adversarial-vulnerabilities|BPE Adversarial Vulnerabilities]] — BPE exploitation vectors
- [[vocab-surgery|Vocabulary Surgery]] — vocabulary optimization strategies
- [[token-primitives|Token Primitives]] — special token definitions
