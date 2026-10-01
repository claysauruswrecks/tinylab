---
source_url: https://en.wikipedia.org/wiki/Private_Use_Areas
ingested: 2026-09-30
sha256: 758af30ffb474310f5012239c7e731c92d65746fd24f9c5bef06f434b639e689
---

# Unicode Encoding and Private Use Areas

UTF‑8 itself does not have "claimable" regions—it is an encoding for Unicode code points. The Unicode **Private Use Areas (PUAs)** are permanently reserved for private assignments, so none of their code points will later be assigned official Unicode characters. In that sense, the entire PUA space is available to you—but there is no central registry that can tell you whether a particular value has been "claimed" by some other private vendor or font.[^1_1]

## The three private-use ranges

| Unicode range | Decimal count | UTF‑8 byte length | Practical notes |
| :-- | --: | --: | :-- |
| `U+E000–U+F8FF` | 6,400 | 3 bytes | BMP PUA; widely used by icon fonts, OS vendors, legacy fonts, and app-specific glyphs |
| `U+F0000–U+FFFFD` | 65,534 | 4 bytes | Supplementary Private Use Area-A; much less likely to collide with normal text or icon-font conventions |
| `U+100000–U+10FFFD` | 65,534 | 4 bytes | Supplementary Private Use Area-B; similarly suitable for large private namespaces |

That is **137,468 private-use code points** total.

Unicode intentionally gives these code points no standardized character names or semantics, classifying them as `Co` (“Other, Private Use”). They are not merely unassigned future space: Unicode’s stability policy keeps them private-use permanently.[^1_1]

## “Unclaimed” is not globally knowable

There is no authority that allocates PUA code points. Therefore:

- A code point can be unassigned **in your system** while already carrying an incompatible meaning in another font, operating system, file format, or vendor product.
- A Unicode database will show every PUA value as private-use; it cannot report whether Adobe, Apple, a font vendor, a game, or a company has privately used it.
- The BMP PUA is particularly collision-prone. A well-known example is Apple’s private Apple-logo character at `U+F8FF`; icon fonts also commonly map symbols into `U+E000–U+F8FF`.[^1_2][^1_1]

So the best answer is: **every PUA code point remains formally available, but no PUA code point can be guaranteed globally unused.**

## What I’d use for a new system

For a private protocol, agent-runtime markers, embedded metadata tokens, or custom rendering pipeline:

1. **Avoid the BMP PUA** unless you need broad compatibility with older UTF‑16/UI/font tooling.
2. Allocate from a supplementary block, preferably a stable contiguous range in **SPUA-A**:
    - Example project namespace: `U+F1000–U+F1FFF` (4,096 symbols).
    - This is 4-byte UTF‑8, which is generally fine for modern Linux, macOS, databases, JSON, and UTF‑8 tooling.
3. Treat PUA values as an internal binary/API namespace, not as portable text.
4. Publish a small machine-readable registry in your repository—code point, symbolic name, version introduced, and intended rendering/semantic behavior.
5. Specify a fallback serialization for interchange, e.g. `:sc-token-001:` or `[[^1_001]]`, since PUA glyphs may display as tofu, disappear, be normalized poorly by tooling, or be remapped by a font.
6. If these symbols represent semantic concepts rather than display glyphs, consider using an explicit textual escape or CBOR/MessagePack integer field instead of PUA. This is substantially safer for logs, search, copy/paste, JSON round-tripping, and cross-platform clients.

## UTF‑8 bytes for the ranges

For byte-level filtering or a lexer:

- BMP PUA `U+E000–U+F8FF` encodes as UTF‑8 beginning with:
    - `EE 80 80` for `U+E000`
    - through `EF A3 BF` for `U+F8FF`
- SPUA-A `U+F0000–U+FFFFD`:
    - `F3 B0 80 80` through `F3 BF BF BD`
- SPUA-B `U+100000–U+10FFFD`:
    - `F4 80 80 80` through `F4 8F BF BD`

Do not use `U+10FFFE` or `U+10FFFF`: those are noncharacters, not private-use code points. The supplementary PUA ranges intentionally stop at `...FFFD`.[^1_1]

## Suggested allocation pattern

For a startup-owned namespace, I would reserve something like:


| Subrange | Suggested role |
| :-- | :-- |
| `U+F0000–U+F00FF` | Control/sentinel tokens |
| `U+F0100–U+F0FFF` | Model, tool, or agent markers |
| `U+F1000–U+F7FFF` | Private glyphs, diagrams, UI symbols |
| `U+F8000–U+FFFFD` | Future allocation / experimental branches |

This does not make the assignments globally exclusive. It does, however, keep them coherent, minimizes collision risk with the very heavily reused BMP PUA, and gives you ample headroom for versioning and subsystem ownership.

<span style="display:none">[^1_10][^1_3][^1_4][^1_5][^1_6][^1_7][^1_8][^1_9]</span>

<div align="center">⁂</div>

[^1_1]: https://en.wikipedia.org/wiki/Private_Use_Areas

[^1_2]: https://tonsky.me/blog/unicode/

[^1_3]: https://www.joelonsoftware.com/2003/10/08/the-absolute-minimum-every-software-developer-absolutely-positively-must-know-about-unicode-and-character-sets-no-excuses/

[^1_4]: https://cs.stackexchange.com/questions/127182/is-utf-8-the-final-character-encoding-for-all-future-time

[^1_5]: https://www.reddit.com/r/programming/comments/1zknw3/the_utf8_everywhere_manifesto/

[^1_6]: https://scripts.sil.org/cms/scripts/page.php%3Fid=vendoruseofpua\&site_id=nrsi.html

[^1_7]: https://www.webmasterworld.com/forum21/11759.htm

[^1_8]: https://stackoverflow.com/questions/62661373/how-to-find-private-char-utf8-in-a-text

[^1_9]: https://news.ycombinator.com/item?id=30262745

[^1_10]: https://github.com/renovatebot/renovate/discussions/41381


---

# this says some places have announced claim [https://en.wikipedia.org/wiki/Private_Use_Areas](https://en.wikipedia.org/wiki/Private_Use_Areas)

Yes—that’s the important distinction. Organizations can **publish a claimed convention** for parts of the Unicode Private Use Areas, even though Unicode itself will never assign or enforce those meanings.

So your original question is answerable as: *which PUA code points are not claimed by known published allocation schemes?* But the result is necessarily “not claimed in the registries you choose to honor,” rather than globally unclaimed. The Wikipedia article calls these **private-use agreements** and specifically notes that they can overlap.[^2_1]

## What “claimed” means here

A published claim normally consists of some combination of:

- a code-point-to-glyph/meaning table;
- a supporting font;
- software that relies on the mapping;
- a registry or technical specification.

It is **not** a Unicode allocation, trademark grant, exclusive reservation, or collision-proof global namespace. Two groups may validly give different meanings to the same PUA code point; whichever font or renderer is active determines what gets displayed.[^2_1]

The page identifies the two largest broadly relevant published allocation schemes:


| Scheme / organization | Primary domain | Area used |
| :-- | :-- | :-- |
| ConScript Unicode Registry (CSUR) | Constructed, historical, and ancient scripts | BMP PUA and Plane 15 |
| Medieval Unicode Font Initiative (MUFI) | Medieval Latin scribal symbols, ligatures, abbreviations, alternate forms | BMP PUA |
| SIL Corporate PUA | Minority-language and phonetic characters not yet encoded in Unicode | BMP PUA |
| TITUS | Ancient and medieval-script characters | BMP PUA |
| SMuFL | Extended music-notation symbols | PUA |
| Apple | NeXT/macOS AppKit legacy symbols | Mostly `U+F700–U+F8FF` |
| IBM | Certain corporate/code-page mappings | Portions of `U+F83D–U+F8FF` and Plane 15 |
| Powerline / patched terminal fonts | Terminal separator glyphs | Examples include `U+E0A0–U+E0A2`, `U+E0B0–U+E0B3` |

The listed ranges can overlap; that is an expected property of PUA use rather than an error.[^2_1]

## Known BMP ranges to avoid

If your goal is “least likely to collide with common published or deployed conventions,” I would treat the BMP PUA (`U+E000–U+F8FF`) as fragmented and avoid at least these regions:


| Range | Known published / common use |
| :-- | :-- |
| `U+E000` | Linux Libertine Tux glyph in at least that font |
| `U+E003` | Mozilla glyph in Fira Sans / Firefox OS context |
| `U+E0A0–U+E0A2` | Powerline terminal glyphs |
| `U+E0B0–U+E0B3` | Powerline terminal glyphs |
| `U+E0FF` | Ubuntu “Circle of Friends” glyph in Ubuntu Font |
| `U+F000` | Used by various fonts/software conventions; also reported as a Windows-logo location in some fonts |
| `U+F001–U+F002` | Microsoft WGL4 duplicate ligature mappings |
| `U+F001–U+F029`, `U+F02A` | Microsoft Services for Macintosh filename mapping / Apple logo |
| `U+F020–U+F0FF` | Legacy RichEdit symbol-font behavior |
| `U+F200` | Ubuntu font-specific glyph |
| `U+F400–U+F8FF` | Apple’s documented reserved range |
| `U+F601–U+F6FF` | LMBCS internal null-avoidance substitution range |
| `U+F700–U+F8FF` | Apple/NeXT AppKit mappings; 311 reported used |
| `U+F83D–U+F8FF` | IBM default-PUA allocations |
| `U+F862–U+F89F` | Lotus/IBM LMBCS symbols |
| `U+F8FB–U+F8FE` | Lotus/IBM mappings; AutoCAD is also reported using `U+F8FC–U+F8FE` |
| `U+F8FF` | Apple logo |

Several entries in the source’s vendor-use list are explicitly flagged as needing citations or clarification, so I would not treat every row as equally authoritative. But the broad engineering conclusion remains strong: **do not assume a BMP PUA point is operationally vacant merely because Unicode labels it “private use.”**[^2_1]

## What is plausibly least claimed

For a new system, the best practical candidate is usually a bespoke subrange in one of the supplementary planes:

- **SPUA-A:** `U+F0000–U+FFFFD`
- **SPUA-B:** `U+100000–U+10FFFD`

They are not intrinsically safer—any organization can use them—but they are far less entangled with legacy desktop fonts, AppKit, symbol-font behavior, terminal icon schemes, and historical BMP hacks. The page specifically says CSUR uses both the BMP PUA and Plane 15, and historic Google/Japanese-carrier emoji work used parts of SPUA-A, so “supplementary” is not equivalent to unclaimed.[^2_1]

A relatively low-collision starting point for a new private registry would be an arbitrary, documented slice such as:

```text
U+101000–U+101FFF     4,096 code points in SPUA-B
```

This is not a registered allocation. It is a recommendation to use a high supplementary private-use range that avoids the named Plane-15 claims on the page, legacy BMP conventions, and the historically significant early ranges people are more likely to choose.

## A workable allocation process

If you want a defensible “unclaimed” allocation for a public tool, font, or interchange format:

1. Check the current CSUR allocation tables—not only its existence, but its exact code-point assignments.
2. Check MUFI if the glyph set has textual, historical, typographic, or scholarly use.
3. Check SMuFL if your symbols are musical.
4. Search the exact proposed range and each proposed code point with `site:github.com`, major font repositories, and your target ecosystem’s source tree.
5. Publish your own stable mapping table, font, license, and a versioned registry.
6. Provide ASCII/standard-Unicode serialization alongside it—for example, encode an internal marker as `[[SC:agent.invoke.v1]]` when a PUA glyph cannot be carried safely.
7. If interoperability is a requirement, pursue a formal Unicode proposal rather than establishing a PUA dependency.

The registry is what makes a PUA mapping usable among cooperating implementations. It never makes the range exclusive. Unicode defines the PUA semantics only by “private agreement,” with no official character names or code charts for the individual points.[^2_1]

<div align="center">⁂</div>

[^2_1]: https://en.wikipedia.org/wiki/Private_Use_Areas

