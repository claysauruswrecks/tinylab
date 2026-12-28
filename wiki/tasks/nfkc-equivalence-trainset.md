---
title: Trainset for NFKC Equivalence Training
created: 2026-10-01
type: task
tags: [data-engineering, tokenizer, nfc, nfkc, equivalence, training-data]
sources: [tinylab/data/tokenizer.py, concepts/v1-tokenizer-comparison.md]
state: TODO
updated: 2026-11-06
---

# Trainset for NFKC Equivalence Training

## Goal

Build a training dataset that teaches the model to treat NFKC-normalized forms as equivalent to their precomposed counterparts. This is needed because the tokenizer applies NFKC normalization before byte encoding, which can change the byte sequence (e.g., composed `é` → decomposed `e` + combining acute).

## Background

The `UnicodeTokenizer` in `tinylab/data/tokenizer.py` applies NFKC normalization before UTF-8 byte encoding. This means:

- Composed characters (e.g., U+00E9 `é`) may be decomposed (U+0065 `e` + U+0301 combining acute)
- Fullwidth Latin `Ａ` (U+FF21) becomes `A` (U+0041)
- Compatibility characters (e.g., ﬁ ligature U+FB01) become `fi` (U+0066 U+0069)

The model must learn that these different byte sequences represent the same character.

## Tasks

- [ ] **Identify NFKC-changing characters**: Find all Unicode codepoints where NFKC normalization changes the byte sequence (not just canonical decomposition, but compatibility decomposition).
- [ ] **Generate training pairs**: For each NFKC-changing character, create training examples where the composed form and decomposed form appear in the same context.
- [ ] **Build equivalence pairs dataset**: Create a dataset of (composed, decomposed) pairs with the same semantic meaning.
- [ ] **Add to training corpus**: Merge the equivalence pairs into the LittleCurriculum-Chat dataset.
- [ ] **Verify training convergence**: Check that the model learns to treat NFKC-normalized forms as equivalent (similar embeddings for composed vs decomposed).

## References

- [[unicode-encoding]] — Unicode normalization forms (NFC, NFD, NFKC, NFKD)
- [[v1-tokenizer-comparison]] — Unicode tokenizer with NFKC normalization
- [[bpe-adversarial-vulnerabilities]] — Why NFKC alone is insufficient (variation selectors survive)
- [[tokenizer-free-models]] — Byte-level encoding approach
