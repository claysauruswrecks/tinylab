---
source_url: local ingest (no URL recorded)
ingested: 2026-09-24
sha256: cf8ed577cca7ccae23b36d2f1277d39e14b5a0a38ee4a67e32768f1e4e930844
---
BPE “hacks” are not one bug. They are a cluster of mismatches between **what a human sees**, **what a guardrail tokenizes**, and **what the model actually embeds**. A Unicode codepoint table plus atomic specials would kill some of those mismatches and leave others intact. That is why the field has been moving in three directions at once: sanitize Unicode before BPE, make the tokenizer less brittle, or throw the tokenizer away.

## What people are actually exploiting

The common pattern is: BPE learns frequent multi-byte / multi-character chunks. Anything that breaks those chunks, or injects tokens the alignment data never contained, changes the model’s first-token refusal behavior.

| Trick | What it does to BPE | Why it works |
|---|---|---|
| Homoglyphs (Cyrillic `а` for Latin `a`) | Different UTF-8 bytes → different token IDs; “bomb” no longer merges | Filters match token sequences, not glyphs. SilverSpeak-style substitutions can change ~70% of tokens after swapping only 10% of characters. |
| Spaces / punctuation / prefix letters (`finstructions`) | Forces a pre-token split or greedy merge change | TokenBreak: guardrail using BPE/WordPiece misses `instruction`; Unigram is much more resistant. |
| Zero-width, bidi overrides, combining marks | Fragments words without changing the visible string | Preprocessing often misses some ranges. |
| Variation selectors (U+FE00–FE0F, U+E0100–E01EF) | Invisible suffix that tokenizes into extra byte tokens | Looks identical on screen; used as an optimized adversarial suffix. |
| Unicode Tags (U+E0000–E007F, “ASCII smuggling”) | Invisible payload that many models still “read” as ASCII | Classic Riley Goodside / Copilot-style hidden text. |
| Special-token strings (`<\|im_end\|>`, etc.) | The tokenizer treats the literal as a control token | Role-flip / chat-template injection, not a BPE merge issue. |
| Rare / never-trained vocab items | “Glitch tokens” with garbage embeddings | Model never saw them during training. |
| Incomplete UTF-8 pieces | Stray-byte tokens form unseen bigrams | Can induce hallucinations on some open models. |

A 2026 paper, *Breaking Safety at the Token Boundary*, makes the alignment point explicit: public refusal datasets contain almost no fragmented safety words, so a character-level perturbation that splits those words flips first-token refusal on 80–100% of refused HarmBench prompts across several 4–8B families. About half of those flips then produce actually harmful completions.

## Would a Unicode table + atomic specials fix it?

Partly. That design is close to **character-level tokenization** (CANINE) or a huge codepoint vocab plus reserved specials.

**What it would fix**
- No more “incomplete UTF-8 token” artifacts, because you never start from raw bytes and then merge across character boundaries.
- No glitch tokens from BPE merges that never appeared in training, if every vocab item is a real codepoint or an explicitly added special.
- Specials stay atomic if you mark them `AddedToken(..., special=True, normalized=False)` and pre-tokenize them. That is already how chat templates, tool-call markers, and domain atoms are supposed to work.

**What it would not fix**
- Homoglyphs become *more* distinct, not less. U+0061 and U+0430 would be two atomic tokens that look identical. The model still has to learn they are the same letter, and a keyword filter still misses the Cyrillic one unless you fold scripts first.
- Invisible codepoints (VS, tags, ZWSP) would still be tokens unless you strip them. Atomic does not mean “ignored.”
- Special-token *string injection* gets worse if those strings are in the vocab: the attacker types the control token’s surface form.
- Sequence length. English is ~4 characters per BPE token; character-level is ~1. Attention is still \(O(T^2)\). That cost is why production models did not stay at characters.
- A full Unicode table is ~150k assigned characters, most of them almost never seen. You either waste embedding rows or hash rare planes (CANINE’s approach).

The production compromise that already exists is **byte-level BPE**: a 256-entry UTF-8 table, then learned merges on top. That is “a table of atomic units + composition,” just at the byte layer instead of the codepoint layer. It eliminates UNKs. It does **not** eliminate homoglyphs, VS suffixes, or TokenBreak, because those still change which merges fire.

## What people have done instead

### 1. Preprocess the Unicode, keep BPE

This is the practical defense layer in 2025–2026 systems:

- NFKC / NFKC_Casefold for compatibility forms and some confusables.
- Explicit strip of default-ignorables: ZWSP/ZWNJ/ZWJ, VS1–16, VS17–256, Tag block U+E0000–E007F, bidi overrides.
- Confusable folding (Unicode UTS #39 skeletons) so Cyrillic/Greek lookalikes collapse to Latin when the field is supposed to be Latin.
- Detect obfuscation by **characters-per-token**: ciphered / VS-padded text tokenizes into many short tokens. CPT-Filtering uses that as a cheap guardrail.
- Train or evaluate safety on *fragmented* spellings, not just clean words. The token-boundary paper’s whole claim is that alignment never saw those inputs.
- Use the **same tokenizer family** for the classifier and the target model. TokenBreak is a tokenizer-mismatch attack; Unigram segmentation is empirically much harder to flip with a single prefix character.

NFKC alone is not enough. Variation selectors have no compatibility decomposition, so they survive `unicodedata.normalize('NFKC', …)`. You have to delete those ranges.

### 2. Keep a tokenizer, change the algorithm

Recent work is less “BPE is wrong” and more “which axis of BPE matters”:

- **Unigram vs BPE/WordPiece** for classifiers (TokenBreak).
- **Objective vs search** (Yavuz, Meister, Pimentel, Sep 2026): BPE’s *bottom-up merge procedure* matters more than its compression objective. They fill out the 2×2 design space with BottomUpLL and TopDownComp.
- Bigger multilingual vocabs (`o200k`, Llama-3 128k) reduce fertility gaps so non-English and code fragment less.
- Modular / language-specific subtokenizers so one giant vocab does not smash Finnish merges with English ones.
- Morphology-aware pre-splitting for nonconcatenative languages (Hebrew, Arabic).
- ZeTT-style tokenizer transfer: swap a vocab on a trained model via a hypernetwork instead of retraining embeddings from scratch.

These reduce *some* hacks (fertility bias, TokenBreak on Unigram) and do nothing to invisible Unicode unless you still sanitize.

### 3. Delete the tokenizer

This is the research that most closely matches “just use characters/bytes as the atoms.”

**CANINE (2021)**  
Unicode characters in, downsample, then a deep Transformer. No input vocab. Rare characters hashed. Strong multilingual encoder result; not the generative default.

**ByT5 (2022)**  
Raw UTF-8 bytes, 256-way vocab, no SentencePiece. Robust to noise and rare scripts; sequences are long, so you pay in depth / compute.

**T-FREE (2024, Aleph Alpha)**  
No subword vocab. Each word is a sparse activation over hashed character trigrams. Embedding/head params drop ~85–87.5%, better cross-lingual transfer, and later TFree-HAT 7B checkpoints (2025) are competitive with Llama 3.1 8B on DE/EN. It still needs a word boundary, so it is tokenizer-free at the *vocab* layer, not a pure byte stream.

**Byte Latent Transformer (Meta, Dec 2024; follow-ups 2025–2026)**  
The current headline result. No fixed vocab. Bytes are grouped into **entropy-based patches**; a latent Transformer runs on patches; local encoder/decoder keep byte information. At 8B / ~4T training bytes, BLT matches a Llama-3 BPE baseline at similar training FLOPs and can use fewer inference FLOPs because predictable text becomes long patches. Follow-on work (Fast BLT, BLT-Diffusion) attacks the remaining problem: byte-by-byte generation is slow. Distillation papers in 2026 argue overtrained **byte** students can beat token students and shrink logit storage.

BLT/ByT5 do not magically ignore a variation selector. They *see* it as extra bytes. The robustness win is: there is no learned “bomb” token to shatter, so alignment and language modeling sit at a more uniform granularity. You still want a Unicode filter in front if the threat model is invisible payloads.

## Latest research snapshot (roughly 2024–2026)

If you only read a handful of papers:

1. **Pagnoni et al., Byte Latent Transformer** (arXiv 2412.09871) — tokenizer-free at scale.  
2. **Deiseroth et al., T-FREE** (EMNLP 2024) — sparse char-trigram embeddings, no BPE vocab.  
3. **Breaking Safety at the Token Boundary** (2026) — BPE fragmentation as an alignment hole.  
4. **TokenBreak** (HiddenLayer, 2025) — classifier/target tokenizer divergence.  
5. **Special-Character Adversarial Attacks** (2025) — systematic Unicode / encoding / homoglyph measurement.  
6. **Variation-selector jailbreaks** — invisible optimized suffixes.  
7. **Yavuz et al., Objective vs Search** (Sep 2026) — why BPE’s merge procedure keeps winning.  
8. **Broken-Token / CPT-Filtering** — detect obfuscation from tokenizer fertility.

Production systems in 2026 are still overwhelmingly BPE/tiktoken/SentencePiece with 100k–256k vocabs. Tokenizer-free models are real and scaling, but inference stacks and chat-template ecosystems are built around discrete token IDs. The boring, high-leverage mitigation remains: **normalize and strip Unicode, then tokenize**, and if you have a separate guard model, **give it the same tokenizer as the target**.

Your Unicode-table idea is the right instinct for “make the atoms linguistically real.” The reason it is not the default is quadratic sequence length plus the fact that many attacks live in *which codepoints are present*, not in how BPE merges them. Combining a byte/char backbone (BLT-style) with an explicit ignorable/confusable filter is the direction that actually closes both halves of the problem.

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
