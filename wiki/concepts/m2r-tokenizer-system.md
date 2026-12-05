---
---
title: M2R Tokenizer System
created: 2026-09-30
updated: 2026-09-30
type: concept
tags: [tokenizer, amx-bpe, unicode, byte-level, bpe, vocab, special-tokens]
sources: [tinylab/data/tokenizer.py, tinylab/data/dataset.py, tinylab/data/special_tokens.py]
confidence: high
state: current
---

# M2R Tokenizer System

## Overview

M2R supports two tokenizer backends: AMX ByteLevel BPE (default, 16k vocab) and Unicode character-level tokenizer. Both integrate with the same 15-token special token system.

## Tokenizer Types

### AMX BPE (Default)
- **Type**: ByteLevel BPE (HuggingFace AutoTokenizer)
- **Vocab size**: 16,384
- **Source**: Vendor-provided AMX tokenizer
- **Wrapper**: `_AmxBpeWrapper` in `dataset.py`
- **Methods**: `encode()`, `decode()`, `token_to_id()`, `convert_token_to_id()`
- **Special token support**: Full — via `token_to_id()` method

### Unicode Tokenizer
- **Type**: Character-level (each byte is a token)
- **Vocab size**: 256 (extended to 16,384 with special tokens)
- **Source**: Custom implementation in `tokenizer.py`
- **Wrapper**: Direct character mapping
- **Special token support**: Via `special_id_candidates` dict — maps token strings to IDs 0–14

## Tokenizer Registration

Both tokenizers register special tokens via `register_special_tokens()`:
1. Load base tokenizer
2. Add 15 special tokens to vocabulary (IDs 0–14)
3. Update `special_id_candidates` dict for Unicode tokenizer
4. Verify `token_to_id()` works for AMX wrapper

## Known Issues Fixed (2026-09-30)

### AMX Tokenizer Missing Methods
- **Problem**: `_AmxBpeWrapper` did not expose `token_to_id()` or `convert_token_to_id()`
- **Impact**: Special token lookup failed for AMX tokenizer
- **Fix**: Added both methods to `_AmxBpeWrapper` class

### Unicode Tokenizer Highlighting
- **Problem**: `special_id_candidates` dict was empty in `top_k_samples()` for Unicode tokenizer
- **Impact**: Special tokens were not highlighted in training snapshots
- **Fix**: Populated `special_id_candidates` with IDs 0–14 mapped to their token strings

### Reasoning Token Fallback
- **Problem**: Fallback IDs 16384–16387 exceeded vocab_size=16384
- **Impact**: Out-of-range token IDs caused crashes
- **Fix**: Updated fallback to IDs 11–14 (Quiet-STaR-Lite tokens)

## See Also

- [[m2r-special-token-system|M2R Special Token System]] — 15 reserved tokens
- [[vocab-surgery|Vocab Surgery]] — special token insertion strategies
- [[bpe-adversarial-vulnerabilities|BPE Adversarial Vulnerabilities]] — BPE exploitation vectors
