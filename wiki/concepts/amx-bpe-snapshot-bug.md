---
title: AMX BPE Snapshot Decoding Bug
created: 2026-10-05
updated: 2026-10-05
type: concept
tags: [training, debugging, bpe, snapshot, tokenizer]
confidence: high
state: current
sources: []
---
---

# AMX BPE Snapshot Decoding Bug

## Summary

The `full_io_snapshot()` function in `tinylab/train.py` had three bugs specific to the AMX BPE tokenizer path that caused run logs to show unreadable output: raw token IDs instead of decoded text, wrong EOT boundary detection, and a corrupted PUA replacement map.

## Bugs Fixed (commit 0a42567)

### 1. Corrupted PUA replacement map (line 983)

The hardcoded dict had `'\U000f0005': 'Learner',` instead of `'<|tool_call:end|>'`. Fixed by replacing the entire hardcoded dict with a direct import from `SPECIAL_TOKEN_PUA` and iterating over it, so the mapping stays in sync with `tinylab/data/special_tokens.py`.

### 2. Wrong EOT search pattern (lines 962-964)

The code searched for `[184, 117, 231, 241]` but the actual UTF-8 encoding of all PUA characters (U+F0000+) is `[243, 176, 128, X]` where X is the lower nibble of the code point. For EOT (U+F000A), X=138 (0x8A).

This caused `first_eot_idx` to always be `None`, so the amx_bpe path always fell through to `raw_ids[:2048]` with no proper record boundary detection.

### 3. Prediction showed raw token IDs (lines 1054-1062)

The prediction rendering code used `" ".join(f"[{tid}]" for tid in gen_ids[:50])` instead of decoding via `ids_to_text_amx()`. This meant the prediction section showed `[12345] [0] [0] ...` instead of actual BPE-decoded text. Fixed to use `ids_to_text_amx()` with a `[ID]` fallback for tokens that decode to empty strings.

## Why Tests Didn't Catch It

The existing tests (`test_snapshot_decoding.py`) only checked structural requirements:
- Has `[INPUT]`, `[TARGET]`, `[PREDICTION]` sections
- Printable ratio > 30%

Raw token IDs like `[12345] [0] [0]` are 100% printable ASCII, so they passed the printable ratio check. The tests did not validate that the content was actual decoded text.

Added `test_amx_prediction_is_decoded_text()` which checks that the prediction section is not primarily a list of bracketed token IDs.

## Why sample_datasets Didn't Show It

The `sample_datasets.py` script only uses the Unicode tokenizer (`UnicodeTokenizer`), never the AMX BPE tokenizer. It does not call `full_io_snapshot()` at all. The AMX BPE pipeline test was added to the script as a companion section.

## Related Concepts

- See [[m2r-tokenizer-system|M2R Tokenizer System]] for the full tokenizer architecture.
- See [[training-inference-mismatch|Training-Inference Mismatch]] for how trainer/sampler differences cause drift.
- See [[m2r-evaluation-methodology|M2R Evaluation Methodology]] for the evaluation pipeline.
