---
title: UTF-8
created: 2026-09-30
updated: 2026-09-30
type: concept
tags: [unicode, encoding, utf-8, ascii-compatible, self-synchronizing]
sources: [raw/articles/unicode-encoding-private-use-areas.md]
confidence: high
state: current
---
---

# UTF-8

UTF-8 (Unicode Transformation Format — 8-bit) is the dominant character encoding for electronic communication. As of 2026, 99.1% of websites use UTF-8.

## Encoding Scheme

UTF-8 encodes code points in 1 to 4 bytes using a variable-width prefix scheme:

| Code point | Byte 1 | Byte 2 | Byte 3 | Byte 4 |
|---|---|---|---|---|
| U+0000–U+007F | 0_yyyzzzz | | | |
| U+0080–U+07FF | 110_xxxyy | 10_yyzzzz | | |
| U+0800–U+FFFF | 1110_wwww | 10_xxxxyy | 10_yyzzzz | |
| U+10000–U+10FFFF | 11110_uvv | 10_vvwwww | 10_xxxxyy | 10_yyzzzz |

Each continuation byte starts with `10`. Lead bytes mark the start and length of the sequence.

## Key Properties

- **ASCII-compatible:** ASCII bytes (0x00–0x7F) are identical in UTF-8. An ASCII-only file is valid UTF-8.
- **Self-synchronizing:** A decoder can find character boundaries from any position by backing up at most 3 bytes.
- **No byte-order issues:** Unlike UTF-16/32, no BOM needed (though one may appear from conversion).
- **Sort-preserving:** Sorting UTF-8 byte-strings gives the same order as sorting code points.
- **Error-detectable:** Only a small fraction of byte strings are valid UTF-8. Random bytes are almost always invalid.

## Byte Map

| Range | Meaning |
|---|---|
| 0x00–0x7F | ASCII (single-byte characters) |
| 0x80–0xBF | Continuation byte (10xxxxxx) |
| 0xC0–0xDF | 2-byte sequence start |
| 0xE0–0xEF | 3-byte sequence start |
| 0xF0–0xF4 | 4-byte sequence start |
| 0xF5–0xFF | Invalid (no 5/6-byte UTF-8) |

## Error Handling

Invalid UTF-8 sequences include:
- Continuation byte (0x80–0xBF) at start of character
- Non-continuation byte before end of multi-byte sequence
- Overlong encoding (e.g., U+003F encoded as 2 bytes)
- Sequences decoding to > U+10FFFF
- Surrogate halves (U+D800–U+DFFF encoded in UTF-8: 0xED 0xA0–0xFF ...)

Best practice (since Unicode 6): replace errors with U+FFFD (replacement character) and continue decoding. Never throw exceptions on invalid UTF-8 — this enables denial-of-service via malformed input.

## Overlong Encoding Attacks

Using a longer prefix than needed to encode a small code point (e.g., encoding 0x2F as 0xC0 0xAF instead of 0x2F) bypasses security filters that scan for ASCII characters. Historical vulnerabilities in IIS and Tomcat exploited this.

**Rule:** always reject overlong encodings as errors.

## Byte-Order Mark

U+FEFF encoded in UTF-8 is the three-byte sequence 0xEF 0xBB 0xBF. The Unicode Standard neither requires nor recommends the BOM for UTF-8. However, it may appear when files are trans-coded from other encodings.

## Adoption

- 99.1% of websites (2026)
- Required by JSON (RFC 8259), WHATWG HTML/DOM, XML
- Default for macOS, most Linux distributions, Windows Notepad (since Windows 7)
- MySQL uses `utf8mb4` (4-byte UTF-8) for full Unicode support

## Related

- [[unicode-encoding|Unicode Encoding]] — broader Unicode concepts
- [[private-use-areas|Private Use Areas]] — unassigned code points for custom use
- [[v1-tokenizer-comparison|V1 Tokenizer Comparison]] — UTF-8 byte encoding in M2R v1 tokenizer
- [[bpe-adversarial-vulnerabilities|BPE Adversarial Vulnerabilities]] — encoding-level attack surface
