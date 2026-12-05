---
title: Unicode Encoding
created: 2026-09-30
updated: 2026-09-30
type: concept
tags: [unicode, encoding, utf-8, utf-16, utf-32, combining-marks, normalization, grapheme-cluster, surrogate]
sources: [raw/articles/unicode-encoding-private-use-areas.md]
confidence: high
state: current
---
---

# Unicode Encoding

Unicode is a character set and encoding standard that represents all written languages in computing. This page covers the core concepts: codespace, encodings (UTF-8, UTF-16), combining marks, and normalization.

## The Unicode Codespace

The Unicode codespace consists of 1,114,112 code points (U+0000 to U+10FFFF). Only about 12% (128,237) are assigned as of Unicode 15. An additional 137,468 code points are reserved as Private Use Areas.

The codespace is arranged in 17 planes (each 65,536 code points):

- **Plane 0 (BMP — Basic Multilingual Plane):** 65,536 code points. Contains essentially all characters needed for modern text in any script: Latin, Cyrillic, Greek, Han, Japanese, Korean, Arabic, Hebrew, Devanagari, etc.
- **Plane 1 (SMP — Supplementary Multilingual Plane):** Historical scripts (Sumerian cuneiform, Egyptian hieroglyphs), emoji, various symbols.
- **Plane 2 (SIP — Supplementary Ideographic Plane):** Less-common and historical Han characters.
- **Planes 3–13:** Empty.
- **Plane 14:** Rare formatting characters.
- **Planes 15–16:** Reserved entirely for Private Use Areas.

Unicode supports 135 different scripts covering 1,100+ languages. Han and Korean occupy most of the BMP range. European, Middle Eastern, and South Asian scripts fit in the first row of the BMP.

## Encodings

Code points are abstract identifiers. Encodings define how they map to bytes.

### UTF-8

UTF-8 is a variable-length encoding using 1 to 4 bytes per code point:

| Code point range | UTF-8 first byte | Bytes |
|---|---|---|
| U+0000–U+007F | 0xxxxxxx | 1 |
| U+0080–U+07FF | 110xxxxx 10yyyyyy | 2 |
| U+0800–U+FFFF | 1110xxxx 10yyyyyy 10zzzzzz | 3 |
| U+10000–U+10FFFF | 11110xxx 10yyyyyy 10zzzzzz 10wwwwww | 4 |

Key properties:
- **ASCII-compatible:** first 128 code points encode as single bytes identical to ASCII
- **Self-synchronizing:** can find character boundaries from any position by backing up at most 3 bytes
- **No byte-order issues**
- **Sorting:** sorting UTF-8 strings produces the same order as sorting UTF-32 strings
- **Adoption:** 99.1% of websites use UTF-8 as of 2026
- **Overlong encodings** are a security vulnerability — decoders must reject them as errors

### UTF-16

UTF-16 uses 16-bit words:
- **U+0000–U+FFFF:** single 16-bit word
- **U+10000–U+10FFFF:** surrogate pair (two 16-bit words)

**Surrogate range U+D800–U+DFFF** is reserved for UTF-16 encoding only. These do not represent valid characters and are illegal in UTF-8 or UTF-32.

UTF-16 words can be stored in either little-endian or big-endian order. Unicode recommends placing U+FEFF (zero width no-break space) at the start of a file as a byte-order mark.

### UTF-32

Fixed 4 bytes per code point. Rarely used for storage (too much memory). Sometimes used as an internal representation for examining code points.

## Combining Marks

Unicode supports dynamic character composition via combining marks — diacritics, vowel points, jamo that stack on base characters.

Examples:
- "Á" = U+0041 (A) + U+0301 (combining acute accent)
- Hebrew niqqud: vowel diacritics expressed as combining marks
- Devanagari: certain vowels expressed as combining marks attached to consonants
- Korean jamo: syllables composed from individual jamo letters

Multiple diacritics can stack on a single base character. The ordering matters when diacritics apply to the same side of the character.

## Canonical Equivalence

Multiple code point sequences can produce the same rendered character. These are **canonically equivalent** and should be treated as identical for searching, sorting, rendering, and text selection.

Example — Vietnamese "ệ" has 5 canonically equivalent representations:
1. Fully precomposed: U+1EC7
2. Partially precomposed: U+1EB9 + U+0302
3. Partially precomposed: U+00EA + U+0323
4. Fully decomposed: U+0065 + U+0323 + U+0302
5. Fully decomposed: U+0065 + U+0302 + U+0323

## Normalization Forms

Unicode defines normalization forms to convert canonically equivalent strings into a canonical byte-representation:

- **NFD** (Normalization Form Canonical Decomposition): fully decomposes every character to base + combining marks
- **NFC** (Normalization Form Canonical Composition): recomposes into precomposed code points where possible
- **NFKD** (Compatibility Decomposition): like NFD but also decomposes compatibility characters
- **NFKC** (Compatibility Composition): like NFC but also decomposes compatibility characters first

## Grapheme Clusters

A grapheme cluster is one or more code points that constitute a single user-perceived character. Defined by UAX #29.

Used for:
- Text editing (cursor placement, selection boundaries)
- String length limits (database fields)
- Ensuring you don't chop off diacritics on copy/paste

Example: "👨‍👩‍👧‍👦" (family emoji) is a single grapheme cluster made of multiple code points joined by ZWJ (Zero Width Joiner) characters.

## Surrogates

UTF-16 surrogate pairs use the range U+D800–U+DFFF (2,048 code points) to encode code points above U+FFFF. These are not valid Unicode characters on their own.

Since RFC 3629 (2003), surrogates are not legal Unicode values. Their UTF-8 encodings must be treated as invalid byte sequences. Variants that encode surrogates in UTF-8 include:
- **WTF-8:** UTF-8 that allows surrogate halves (used in Windows filenames)
- **CESU-8:** encodes all non-BMP characters as surrogate pairs (6 bytes instead of 4)

## Related

- [[utf-8|UTF-8]] — the dominant text encoding
- [[private-use-areas|Private Use Areas]] — unassigned code point ranges for custom use
- [[v1-tokenizer-comparison|V1 Tokenizer Comparison]] — Unicode tokenizer in M2R v1
- [[bpe-adversarial-vulnerabilities|BPE Adversarial Vulnerabilities]] — BPE tokenization security issues
- [[tokenizer-free-models|Tokenizer-Free Models]] — byte-level models without BPE
