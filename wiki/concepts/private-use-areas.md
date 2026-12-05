---
title: Private Use Areas
created: 2026-09-30
updated: 2026-09-30
type: concept
tags: [unicode, encoding, private-use, pua, surrogate]
sources: [raw/articles/unicode-encoding-private-use-areas.md]
confidence: high
state: current
---
---

# Private Use Areas

The Unicode Private Use Areas (PUA) are three blocks of code points intentionally left unassigned by the Unicode Standard. They are permanently reserved for private agreement among cooperating users — no code point in these ranges will ever be assigned a standardized character.

## The Three PUA Blocks

| Range | Count | Plane | UTF-8 bytes |
|---|---|---|---|
| U+E000–U+F8FF | 6,400 | BMP (Plane 0) | 3 |
| U+F0000–U+FFFFD | 65,534 | Plane 15 (SPUA-A) | 4 |
| U+100000–U+10FFFD | 65,534 | Plane 16 (SPUA-B) | 4 |

**Total: 137,468 private-use code points.**

PUA code points are classified as `Co` (Other, Private Use). No character names, representative glyphs, or semantics are specified. Multiple private parties may assign different meanings to the same code point — whichever font or renderer is active determines what gets displayed.

## "Unclaimed" Is Not Globally Knowable

There is no authority that allocates PUA code points. A code point can be unassigned in your system while already carrying an incompatible meaning in another font, operating system, file format, or vendor product. The BMP PUA is particularly collision-prone.

**Key fact:** every PUA code point remains formally available, but no PUA code point can be guaranteed globally unused.

## Known PUA Assignments

| Scheme / Organization | Domain | PUA Range Used |
|---|---|---|
| CSUR | Constructed, historical, ancient scripts | BMP PUA + Plane 15 |
| MUFI | Medieval Latin scribal symbols | BMP PUA |
| SIL Corporate | Minority languages, phonetics | BMP PUA |
| TITUS | Ancient and medieval scripts | BMP PUA |
| SMuFL | Extended music notation | PUA |
| Apple | NeXT/macOS AppKit legacy | Mostly U+F700–U+F8FF (311 used) |
| IBM | Corporate code-page mappings | U+F83D–U+F8FF + Plane 15 |
| Powerline | Terminal separator glyphs | U+E0A0–U+E0A2, U+E0B0–U+E0B3 |
| Font Awesome | Icon font | PUA |

### Known BMP Ranges to Avoid

| Range | Known Use |
|---|---|
| U+E000 | Linux Libertine Tux glyph |
| U+E003 | Mozilla glyph (Fira Sans) |
| U+E0A0–U+E0A2 | Powerline terminal glyphs |
| U+E0B0–U+E0B3 | Powerline terminal glyphs |
| U+E0FF | Ubuntu "Circle of Friends" glyph |
| U+F000 | Windows logo (some fonts) |
| U+F001–U+F002 | Microsoft WGL4 ligature duplicates |
| U+F001–U+F029 | Microsoft Services for Macintosh |
| U+F020–U+F0FF | Legacy RichEdit symbol fonts |
| U+F200 | Ubuntu font glyph |
| U+F400–U+F8FF | Apple reserved range |
| U+F700–U+F8FF | Apple/NeXT AppKit (311 used) |
| U+F83D–U+F8FF | IBM default PUA |
| U+F8FF | Apple logo |

## Recommendations for New Systems

1. **Avoid the BMP PUA** unless you need broad compatibility with older UTF-16/UI/font tooling
2. **Allocate from SPUA-A** (U+F0000–U+FFFFD) for a private protocol namespace
3. **Treat PUA values as internal binary/API namespace**, not portable text
4. **Publish a machine-readable registry** in your repository (code point, symbolic name, version, rendering behavior)
5. **Specify a fallback serialization** (e.g., `:sc-token-001:`) since PUA glyphs may display as tofu
6. **For semantic concepts**, consider explicit textual escape or CBOR/MessagePack integer fields instead of PUA — safer for logs, search, copy/paste, JSON round-tripping, and cross-platform clients

### Suggested Allocation Pattern

| Subrange | Role |
|---|---|
| U+F0000–U+F000F | Reserved: tinylab protocol special tokens (15 PUA chars) |
| U+F0010–U+F00FF | Control/sentinel tokens |
| U+F0100–U+F0FFF | Model, tool, or agent markers |
| U+F1000–U+F7FFF | Private glyphs, diagrams, UI symbols |
| U+F8000–U+FFFFD | Future allocation / experimental |

### Workable Allocation Process

1. Check CSUR allocation tables for exact code-point assignments
2. Check MUFI if symbols are textual/historical/typographic
3. Check SMuFL if symbols are musical
4. Search the proposed range with `site:github.com` and major font repositories
5. Publish your own stable mapping table, font, license, and versioned registry
6. Provide ASCII/standard-Unicode serialization alongside PUA (e.g., `[[SC:agent.invoke.v1]]`)
7. If interoperability is required, pursue a formal Unicode proposal

## UTF-8 Byte Ranges for PUA

For byte-level filtering or lexer design:

- **BMP PUA** U+E000–U+F8FF: `EE 80 80` through `EF A3 BF`
- **SPUA-A** U+F0000–U+FFFFD: `F3 B0 80 80` through `F3 BF BF BD`
- **SPUA-B** U+100000–U+10FFFD: `F4 80 80 80` through `F4 8F BF BD`

Do not use U+10FFFE or U+10FFFF — those are noncharacters, not private-use code points.

## Related

- [[unicode-encoding|Unicode Encoding]] — codespace, encodings, combining marks
- [[utf-8|UTF-8]] — the dominant text encoding
- [[v1-tokenizer-comparison|V1 Tokenizer Comparison]] — Unicode tokenizer implementation
- [[special-token-design|Special Token Design]] — collision-resistant token naming for agent protocols
