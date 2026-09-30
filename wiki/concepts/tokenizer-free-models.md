---
title: Tokenizer-Free Models
created: 2026-09-24
updated: 2026-09-24
type: concept
tags: [tokenizer, tokenization, character-level, bpe, embedding]
sources: [raw/articles/bpe-tokenizer-adversarial-vulnerabilities-2026.md]
confidence: high
state: draft
---

# Tokenizer-Free Models

Models that operate directly on raw characters or bytes, eliminating the BPE tokenizer entirely. This avoids all tokenization mismatches, vocabulary-clipping artifacts, and adversarial vulnerability surfaces at the token boundary.

## Why Tokenizer-Free

BPE tokenization creates systematic problems:

- **Alignment holes**: guardrail tokenizers produce different token sequences than the target model on the same text (see [[bpe-adversarial-vulnerabilities]])
- **Vocabulary clipping**: 131k BPE vocab clipped to 16k loses rare but meaningful subwords
- **Adversarial surface**: character-level perturbations fragment BPE tokens, bypassing safety filters
- **Embedding bloat**: 16k × 256 = 4.2M params just for the embedding layer

Tokenizer-free models sidestep all of these.

## Key Architectures

### CANINE (Srinivas et al.)

Character-level neural language model that operates directly on UTF-8 byte sequences. No vocabulary, no token IDs — just embeddings over raw bytes followed by standard transformer blocks.

### ByT5 (Xue et al.)

Seq2seq model that treats input as a sequence of characters instead of tokens. Encoder processes the full character sequence; decoder produces token-level output. Effective when paired with character-level training data.

### T-FREE

Byte-level model using byte-pair embeddings with a 256-character vocabulary. Demonstrates that near-parity with BPE models is possible at much smaller vocab sizes.

### Byte Latent Transformer (BLT)

Multi-scale architecture that operates at byte, subword, and word levels simultaneously. Each scale has its own set of transformer layers with a routing mechanism. Achieves better efficiency than pure BPE by keeping the smallest scale (bytes) always active.

## Trade-offs

| Aspect | Tokenizer-Free | BPE |
|---|---|---|
| Vocab size | ~256 (bytes) | 16k–128k |
| Sequence length | Much longer (1 char = 1 token) | Shorter (semantic tokens) |
| Embedding params | ~64K (256×256) | ~4M (16k×256) |
| Pre-training compatibility | Must retrain from scratch | Can reuse pre-trained weights |
| Inference throughput | Lower (more tokens to process) | Higher (fewer tokens) |
| Adversarial surface | Minimal (no token boundary) | Significant (token fragmentation) |

## Recommendation for Tiny Models

For models under 10M parameters, tokenizer-free is the simplest path:

1. Drop the tokenizer entirely — operate on raw bytes (0–255)
2. 256-entry embedding table = 64K params at d_model=256
3. Accept longer sequences — the parameter budget freed from embeddings pays for extra depth
4. Special tokens still needed for reasoning control, but only 5–10 entries in 256-vocab

See [[v1-tokenizer-comparison]] for a head-to-head BPE vs Unicode comparison on M2R.

## See Also

- [[vocab-surgery]] — BPE vocabulary optimization strategies
- [[token-primitives]] — String delimiter vs. atomic tokenizer token
- [[special-token-design]] — Collision-resistant special token naming
- [[bpe-adversarial-vulnerabilities]] — BPE-specific attack surface
