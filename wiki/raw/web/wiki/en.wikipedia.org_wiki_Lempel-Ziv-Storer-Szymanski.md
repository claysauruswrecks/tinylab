---
source_url: http://en.wikipedia.org/wiki/Lempel-Ziv-Storer-Szymanski
ingested: 2026-12-28
kind: web-capture
title: "Lempel–Ziv–Storer–Szymanski"
sha256: 875d78c49f4a22cd0663beae61954471787227632546f0499f1c48c0a5b96de8
---
# Lempel–Ziv–Storer–Szymanski

[Lempel-Ziv-Storer-Szymanski](http://en.wikipedia.org/w/index.php?title=Lempel-Ziv-Storer-Szymanski&redirect=no))

**Lempel–Ziv–Storer–Szymanski** (**LZSS**) is a [lossless data compression](https://en.wikipedia.org/wiki/Lossless_data_compression) [algorithm](https://en.wikipedia.org/wiki/Algorithm), a derivative of [LZ77](https://en.wikipedia.org/wiki/LZ77), that was created in 1982 by [James A. Storer](https://en.wikipedia.org/wiki/James_A._Storer?action=edit&redlink=1) and [Thomas Szymanski](https://en.wikipedia.org/wiki/Thomas_Szymanski?action=edit&redlink=1). LZSS was described in article "Data compression via textual substitution" published in *Journal of the ACM* (1982, pp. 928–951).[\[1\]](http://en.wikipedia.org/wiki/Lempel-Ziv-Storer-Szymanski#cite_note-1)

LZSS is a [dictionary coding](https://en.wikipedia.org/wiki/Dictionary_coding) technique. It attempts to replace a string of symbols with a reference to a dictionary location of the same string.

The main difference between LZ77 and LZSS is that in LZ77 the dictionary reference could actually be longer than the string it was replacing. In LZSS, such references are omitted if the length is less than the "break even" point. Furthermore, LZSS uses one-bit flags to indicate whether the next chunk of data is a literal (byte) or a reference to an offset/length pair.

## Example

\[
[edit](http://en.wikipedia.org/w/index.php?title=Lempel%E2%80%93Ziv%E2%80%93Storer%E2%80%93Szymanski&action=edit&section=1)\]

Here is the beginning of Dr. Seuss's *[Green Eggs and Ham](https://en.wikipedia.org/wiki/Green_Eggs_and_Ham)*, with character numbers at the beginning of lines for convenience. Green Eggs and Ham is a good example to illustrate LZSS compression because the book itself only contains 50 unique words, despite having a word count of 170.<sup>[\[2\]](http://en.wikipedia.org/wiki/Lempel-Ziv-Storer-Szymanski#cite_note-floss-2)</sup> Thus, words are repeated, however not in succession.

0: I am Sam
  9:
 10: Sam I am
 19:
 20: That Sam-I-am!
 35: That Sam-I-am!
 50: I do not like
 64: that Sam-I-am!
 79: 
 80: Do you like green eggs and ham?
112:
113: I do not like them, Sam-I-am.
143: I do not like green eggs and ham.

This text takes 177 bytes in uncompressed form. Assuming a break even point of 2 bytes (and thus 2 byte pointer/offset pairs), and one byte newlines, this text compressed with LZSS becomes 95 bytes long:

0: I am Sam
 9:
10: (5,3) (0,4)
16:
17: That(4,4)-I-am!(19,15)
32: I do not like
46: t(21,14)
50: Do you(58,5) green eggs and ham?
79: (49,14) them,(24,9).(112,15)(92,18).

Note: this does not include the 11 bytes of flags indicating whether the next chunk of text is a pointer or a literal. Adding it, the text becomes 106 bytes long, which is still shorter than the original 177 bytes.

## Implementations

\[
[edit](http://en.wikipedia.org/w/index.php?title=Lempel%E2%80%93Ziv%E2%80%93Storer%E2%80%93Szymanski&action=edit&section=2)\]

Many popular archivers like [ARJ](https://en.wikipedia.org/wiki/ARJ), [RAR](<https://en.wikipedia.org/wiki/RAR_(file_format)>), [ZOO](<https://en.wikipedia.org/wiki/Zoo_(file_format)>), [LHarc](https://en.wikipedia.org/wiki/LHarc) use LZSS rather than LZ77 as the primary compression algorithm; the encoding of literal characters and of length-distance pairs varies, with the most common option being [Huffman coding](https://en.wikipedia.org/wiki/Huffman_coding). Most implementations stem from [free](https://en.wikipedia.org/wiki/Free_software) code by [Haruhiko Okumura](https://en.wikipedia.org/wiki/Haruhiko_Okumura).[\[3\]](http://en.wikipedia.org/wiki/Lempel-Ziv-Storer-Szymanski#cite_note-3)<sup>[\[4\]](http://en.wikipedia.org/wiki/Lempel-Ziv-Storer-Szymanski#cite_note-4)</sup> Version 4 of the [Allegro library](https://en.wikipedia.org/wiki/Allegro_library) can encode and decode an LZSS format,<sup>[\[5\]](http://en.wikipedia.org/wiki/Lempel-Ziv-Storer-Szymanski#cite_note-5)</sup> but the feature was cut from version 5. The [Game Boy Advance](https://en.wikipedia.org/wiki/Game_Boy_Advance) BIOS can decode a slightly modified LZSS format.<sup>[\[6\]](http://en.wikipedia.org/wiki/Lempel-Ziv-Storer-Szymanski#cite_note-6)</sup> Apple's [macOS](https://en.wikipedia.org/wiki/MacOS) uses LZSS as one of the compression methods for kernel code.[\[7\]](http://en.wikipedia.org/wiki/Lempel-Ziv-Storer-Szymanski#cite_note-7)

## See also

\[
[edit](http://en.wikipedia.org/w/index.php?title=Lempel%E2%80%93Ziv%E2%80%93Storer%E2%80%93Szymanski&action=edit&section=3)\]

- [Lempel–Ziv–Welch](https://en.wikipedia.org/wiki/Lempel–Ziv–Welch) (LZW)

## References

\[
[edit](http://en.wikipedia.org/w/index.php?title=Lempel%E2%80%93Ziv%E2%80%93Storer%E2%80%93Szymanski&action=edit&section=4)\]

1. [↑](http://en.wikipedia.org/wiki/Lempel-Ziv-Storer-Szymanski#cite_ref-1) Storer, James A.; Szymanski, Thomas G. (October 1982). ["Data Compression via Textual Substitution"](https://doi.org/10.1145%2F322344.322346). *[Journal of the ACM](https://en.wikipedia.org/wiki/Journal_of_the_ACM)*. **29** (4): 928–951. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/322344.322346](https://doi.org/10.1145%2F322344.322346).
2. [↑](http://en.wikipedia.org/wiki/Lempel-Ziv-Storer-Szymanski#cite_ref-floss_2-0) ["10 stories behind Dr. Seuss stories"](http://www.cnn.com/2009/LIVING/wayoflife/01/23/mf.seuss.stories.behind/index.html). [CNN](https://en.wikipedia.org/wiki/CNN). January 23, 2009. Retrieved 2009-01-26.
3. [↑](http://en.wikipedia.org/wiki/Lempel-Ziv-Storer-Szymanski#cite_ref-3) Simtel.net mirror. [Haruhiko Okumura implementation of 1989.](https://web.archive.org/web/19990203141013/http://oak.oakland.edu/pub/simtelnet/msdos/arcutils/lz_comp2.zip) Archived on February 3, 1999.
4. [↑](http://en.wikipedia.org/wiki/Lempel-Ziv-Storer-Szymanski#cite_ref-4) Haruhiko Okumura. [History of Data Compression in Japan.](https://web.archive.org/web/20160110174426/https://oku.edu.mie-u.ac.jp/~okumura/compression/history.html) Archived on January 10, 2016.
5. [↑](http://en.wikipedia.org/wiki/Lempel-Ziv-Storer-Szymanski#cite_ref-5) [Hargreaves, Shawn](https://en.wikipedia.org/wiki/Shawn_Hargreaves), et al. [Allegro source code: lzss.c](https://github.com/liballeg/allegro5/blob/4.4/src/lzss.c). Accessed on July 13, 2016.
6. [↑](http://en.wikipedia.org/wiki/Lempel-Ziv-Storer-Szymanski#cite_ref-6) Korth, Martin. ["GBATEK LZ Decompression Functions"](https://problemkaputt.de/gbatek-lz-decompression-functions.htm). *problemkaputt.de*. Retrieved 7 June 2022.
7. [↑](http://en.wikipedia.org/wiki/Lempel-Ziv-Storer-Szymanski#cite_ref-7) ["kext\_tools/compression.c"](https://github.com/opensource-apple/kext_tools/blob/bc71a85/compression.c). *GitHub*. Apple Open Source. Retrieved 28 December 2019.
