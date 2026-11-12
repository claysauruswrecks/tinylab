---
title: M2R Special Token System
created: 2026-09-30
updated: 2026-09-30
type: concept
tags: [tokenizer, special-tokens, scx-v1, quiet-star-lite, unicode, amx-bpe, reasoning-tokens]
sources: [tinylab/data/special_tokens.py, tinylab/data/tokenizer.py, tinylab/data/dataset.py, tinylab/train.py]
confidence: high
state: current
---

# M2R Special Token System

## Overview

M2R reserves 15 special tokens (IDs 0–14) in the vocabulary for reasoning, dialogue, and control purposes. All 15 tokens use the `scx:v1` namespace for consistency.

## Token Inventory

| ID | Token | Purpose |
|----|-------|---------|
| 0 | `<|scx:v1:turn:user|>` | User turn delimiter |
| 1 | `<|scx:v1:turn:assistant|>` | Assistant turn delimiter |
| 2 | `<|scx:v1:reasoning:start|>` | Start of reasoning chain |
| 3 | `<|scx:v1:reasoning:end|>` | End of reasoning chain |
| 4 | `<|scx:v1:tool_call:start|>` | Start of tool call |
| 5 | `<|scx:v1:tool_call:end|>` | End of tool call |
| 6 | `<|scx:v1:tool_result:start|>` | Start of tool result |
| 7 | `<|scx:v1:tool_result:end|>` | End of tool result |
| 8 | `<|scx:v1:final:start|>` | Start of final answer |
| 9 | `<|scx:v1:final:end|>` | End of final answer |
| 10 | `<|scx:v1:eot|>` | End of turn |
| 11 | `<|atom:tinylab:v0:think|>` | Quiet-STaR-Lite think token |
| 12 | `<|atom:tinylab:v0:eot|>` | Quiet-STaR-Lite end-think (reuses EOT) |
| 13 | `<|atom:tinylab:v0:answer|>` | Quiet-STaR-Lite answer token |
| 14 | `<|atom:tinylab:v0:eot|>` | Quiet-STaR-Lite end-answer (reuses EOT) |

## History

- **2026-09-30**: Namespaced Quiet-STaR-Lite tokens from generic `<|think|>` / `<|scx:v1:think|>` to `<|scx:v1:think|>` for consistency. Updated all references in `train.py` and `special_tokens.py`. Committed as `58d9ace`.
- **2026-09-30**: Fixed AMX tokenizer missing `token_to_id` method in `_AmxBpeWrapper` (`dataset.py`). Added `convert_token_to_id` alias. Committed as `7dfd846`.
- **2026-09-30**: Fixed Unicode tokenizer special token highlighting in `top_k_samples` — populated `special_id_candidates` dict with IDs 0–14 mapped to their token strings.

## Tokenizer Integration

Both AMX BPE and Unicode tokenizers register these 15 tokens via `register_special_tokens()`:

- **AMX BPE** (`amx_bpe`): Vendor 16k ByteLevel BPE. Uses `_AmxBpeWrapper` which now exposes `token_to_id()` and `convert_token_to_id()`.
- **Unicode** (`unicode`): Character-level tokenizer. Maps each special token string directly to its ID via `special_id_candidates` dict.

## Reasoning Mode Fallback

When reasoning tokens are not found in the tokenizer vocabulary, `train.py` falls back to IDs 11–14 (the Quiet-STaR-Lite tokens). Previously fell back to 16384–16387 which exceeded vocab_size=16384.

## See Also

- [[token-primitives|Token Primitives]] — BPE, Unicode, and tokenization fundamentals
- [[vocab-surgery|Vocab Surgery]] — Special token insertion strategies
- [[bpe-adversarial-vulnerabilities|BPE Adversarial Vulnerabilities]] — BPE exploitation vectors
- [[eliciting-invented-reasoning-traces|Eliciting Invented Reasoning Traces]] — STaR, TPT, Quiet-STaR-Lite methods
