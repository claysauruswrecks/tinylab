---
---
title: BPE Adversarial Vulnerabilities
created: 2026-09-23
updated: 2026-09-23
type: concept
tags: [tokenizer, tokenization, adversarial, safety]
sources: [raw/articles/bpe-tokenizer-adversarial-vulnerabilities-2026.md]
confidence: high
state: draft
---

# BPE Adversarial Vulnerabilities

BPE tokenization creates systematic mismatches between what a human sees, what a guardrail tokenizes, and what the model actually embeds. These mismatches are exploitable through character-level perturbations.

## Exploitation Techniques

| Trick | What it does to BPE | Why it works |
|---|---|---|
| Homoglyphs (Cyrillic `а` for Latin `a`) | Different UTF-8 bytes → different token IDs | Filters match token sequences, not glyphs. Substitutions change ~70% of tokens after swapping only 10% of characters. |
| Spaces / punctuation / prefix letters | Forces a pre-token split or greedy merge change | TokenBreak: BPE/WordPiece guardrails miss `instruction` with a prefix character |
| Zero-width, bidi overrides, combining marks | Fragments words without changing the visible string | Preprocessing often misses some ranges |
| Variation selectors (U+FE00–FE0F) | Invisible suffix that tokenizes into extra byte tokens | Looks identical on screen; used as optimized adversarial suffix |
| Unicode Tags (U+E0000–E007F) | Invisible payload still "read" as ASCII | Classic Riley Goodside / Copilot-style hidden text |
| Special-token strings (`<|im_end|>`, etc.) | Tokenizer treats literal as control token | Role-flip / chat-template injection |
| Rare / never-trained vocab items | "Glitch tokens" with garbage embeddings | Model never saw them during training |
| Incomplete UTF-8 pieces | Stray-byte tokens form unseen bigrams | Can induce hallucinations on open models |

## Alignment Holes

The *Breaking Safety at the Token Boundary* paper (2026) makes the alignment point explicit: public refusal datasets contain almost no fragmented safety words, so character-level perturbation that splits those words flips first-token refusal on 80–100% of refused HarmBench prompts across several 4–8B families. About half of those flips then produce actually harmful completions.

## Mitigation Strategies

### 1. Preprocess Unicode, Keep BPE (Production Standard 2025–2026)

- NFKC / NFKC_Casefold for compatibility forms and confusables
- Strip default-ignorables: ZWSP/ZWNJ/ZWJ, VS1–16, VS17–256, Tag block U+E0000–E007F, bidi overrides
- Confusable folding (Unicode UTS #39 skeletons) so Cyrillic/Greek lookalikes collapse to Latin
- **Characters-per-token (CPT) detection**: ciphered/VS-padded text tokenizes into many short tokens — cheap guardrail
- Train/evaluate safety on fragmented spellings, not just clean words
- Use the **same tokenizer family** for guard model and target model

NFKC alone is insufficient — variation selectors have no compatibility decomposition and survive `unicodedata.normalize('NFKC', …)`.

### 2. Keep a Tokenizer, Change the Algorithm

- Unigram vs BPE/WordPiece for classifiers (TokenBreak)
- BPE's *bottom-up merge procedure* matters more than its compression objective (Yavuz, Meister, Pimentel, Sep 2026)
- Bigger multilingual vocabs (o200k, Llama-3 128k) reduce fertility gaps
- Modular/language-specific subtokenizers so one giant vocab doesn't smash different language merges

### 3. Delete the Tokenizer (Tokenizer-Free Models)

See [[tokenizer-free-models]] for details on CANINE, ByT5, T-FREE, and Byte Latent Transformer.

M2R v1 uses a byte-level Unicode tokenizer with sanitization (`UnicodeTokenizer` in `tinylab/data/tokenizer.py`). It strips invisible codepoints (variation selectors, zero-width chars, bidi overrides, Unicode tags) and applies NFKC normalization before UTF-8 byte encoding. This eliminates **incomplete UTF-8 token artifacts**, **variation-selector suffixes**, and **Unicode tag smuggling** while keeping the simplicity of byte-level encoding.

## References

- *Breaking Safety at the Token Boundary* (2026) — BPE fragmentation as an alignment hole
- *TokenBreak* (HiddenLayer, 2025) — classifier/target tokenizer divergence
- *Special-Character Adversarial Attacks* (2025) — systematic Unicode/encoding/homoglyph measurement
- *Broken-Token / CPT-Filtering* — detect obfuscation from tokenizer fertility

## See Also

- [[v1-tokenizer-comparison|V1 Tokenizer Comparison — BPE vs Unicode]] — parameter budget, convergence, and throughput trade-offs for M2R v1 retraining
- [[special-token-design|Special Token Design]] — collision-resistant naming, atomic vs. string tokens
-  — CANINE, ByT5, Byte Latent Transformer
- [[vocab-surgery|Vocab Surgery]] — 16,384 BPE vocabulary
