---
source_url: http://en.wikipedia.org/wiki/LZ77_and_LZ78
ingested: 2026-12-28
kind: web-capture
title: "LZ77 and LZ78"
sha256: 4a059bc960d02583fcba0c18c6a328d51616b209d08535ef309e19ef72523fdd
---
# LZ77 and LZ78

**LZ77** and **LZ78** are the two [lossless data compression](https://en.wikipedia.org/wiki/Lossless_data_compression) [algorithms](https://en.wikipedia.org/wiki/Algorithm) published in [papers](https://en.wikipedia.org/wiki/Scholarly_paper) by [Abraham Lempel](https://en.wikipedia.org/wiki/Abraham_Lempel) and [Jacob Ziv](https://en.wikipedia.org/wiki/Jacob_Ziv) in 1977<sup>[\[1\]](http://en.wikipedia.org/wiki/LZ77_and_LZ78#cite_note-1)</sup> and 1978.<sup>[\[2\]](http://en.wikipedia.org/wiki/LZ77_and_LZ78#cite_note-2)</sup>
They are also known as **Lempel-Ziv 1** (LZ1) and **Lempel-Ziv 2** (LZ2) respectively.<sup>[\[3\]](http://en.wikipedia.org/wiki/LZ77_and_LZ78#cite_note-3)</sup> These two algorithms form the basis for many variations including [LZW](https://en.wikipedia.org/wiki/Lempel–Ziv–Welch), [LZSS](https://en.wikipedia.org/wiki/Lempel–Ziv–Storer–Szymanski), [LZMA](https://en.wikipedia.org/wiki/LZMA) and others. Besides their academic influence, these algorithms formed the basis of several ubiquitous compression schemes, including the one used in [GIF](https://en.wikipedia.org/wiki/GIF) and the [DEFLATE](https://en.wikipedia.org/wiki/DEFLATE) algorithm used in [PNG](https://en.wikipedia.org/wiki/Portable_Network_Graphics) and [ZIP](<https://en.wikipedia.org/wiki/Zip_(file_format)>).

They are both theoretically [dictionary coders](https://en.wikipedia.org/wiki/Dictionary_coder). LZ77 maintains a sliding window during compression. This was later shown to be equivalent to the *explicit dictionary* constructed by LZ78—however, they are only equivalent when the entire data is intended to be decompressed.

Since LZ77 encodes and decodes from a sliding window over previously seen characters, decompression must always start at the beginning of the input.  Conceptually, LZ78 decompression could allow random access to the input if the entire dictionary were known in advance.  However, in practice the dictionary is created during encoding and decoding by creating a new phrase whenever a token is output.[\[4\]](http://en.wikipedia.org/wiki/LZ77_and_LZ78#cite_note-4)

The algorithms were named an [IEEE Milestone](https://en.wikipedia.org/wiki/List_of_IEEE_milestones) in 2004.<sup>[\[5\]](http://en.wikipedia.org/wiki/LZ77_and_LZ78#cite_note-5)</sup> In 2021 Jacob Ziv was awarded the [IEEE Medal of Honor](https://en.wikipedia.org/wiki/IEEE_Medal_of_Honor) for his involvement in their development.[\[6\]](http://en.wikipedia.org/wiki/LZ77_and_LZ78#cite_note-6)

## Theoretical efficiency

\[
[edit](http://en.wikipedia.org/w/index.php?title=LZ77_and_LZ78&action=edit&section=1)\]

In the second of the two papers that introduced these algorithms they are analyzed as encoders defined by finite-state machines. A measure analogous to [information entropy](https://en.wikipedia.org/wiki/Information_entropy) is developed for individual sequences (as opposed to probabilistic ensembles). This measure gives a bound on the [data compression ratio](https://en.wikipedia.org/wiki/Data_compression_ratio) that can be achieved. It is then shown that there exists finite lossless encoders for every sequence that achieve this bound as the length of the sequence grows to infinity. In this sense an algorithm based on this scheme produces asymptotically optimal encodings. This result can be proven more directly, as for example in notes by [Peter Shor](https://en.wikipedia.org/wiki/Peter_Shor).[\[7\]](http://en.wikipedia.org/wiki/LZ77_and_LZ78#cite_note-7)

Formally, (Theorem 13.5.2 <sup>[\[8\]](http://en.wikipedia.org/wiki/LZ77_and_LZ78#cite_note-8)</sup>).

**LZ78 is universal and entropic**—If  is a binary source that is stationary and ergodic, then  with probability 1. Here  is the entropy rate of the source.

Similar theorems apply to other versions of LZ algorithm.

## LZ77

\[
[edit](http://en.wikipedia.org/w/index.php?title=LZ77_and_LZ78&action=edit&section=2)\]

LZ77 algorithms achieve compression by replacing repeated occurrences of data with references to a single copy of that data existing earlier in the uncompressed data stream. A match is encoded by a pair of numbers called a *length–distance pair*, which is equivalent to the statement "each of the next *length* characters is equal to the characters exactly *distance* characters behind it in the uncompressed stream". (The *distance* is sometimes called the *offset* instead.)

To spot matches, the encoder must keep track of some amount of the most recent data, such as the last 2 [KB](https://en.wikipedia.org/wiki/Kilobyte), 4 KB, or 32 KB. The structure in which this data is held is called a *sliding window*, which is why LZ77 is sometimes called *sliding-window compression*. The encoder needs to keep this data to look for matches, and the decoder needs to keep this data to interpret the matches the encoder refers to. The larger the sliding window is, the longer back the encoder may search for creating references.

It is not only acceptable but frequently useful to allow length–distance pairs to specify a length that actually exceeds the distance. As a copy command, this is puzzling: "Go back *four* characters and copy *ten* characters from that position into the current position". How can ten characters be copied over when only four of them are actually in the buffer? Tackling one byte at a time, there is no problem serving this request, because as a byte is copied over, it may be fed again as input to the copy command. When the copy-from position makes it to the initial destination position, it is consequently fed data that was pasted from the *beginning* of the copy-from position. The operation is thus equivalent to the statement "copy the data you were given and repetitively paste it until it fits". As this type of pair repeats a single copy of data multiple times, it can be used to incorporate a flexible and easy form of [run-length encoding](https://en.wikipedia.org/wiki/Run-length_encoding).

Another way to see things is as follows: While encoding, for the search pointer to continue finding matched pairs past the end of the search window, all characters from the first match at offset *D* and forward to the end of the search window must have matched input, and these are the (previously seen) characters that compose a single run unit of length *L*<sub>R</sub>, which must equal *D*. Then as the search pointer proceeds past the search window and forward, as far as the run pattern repeats in the input, the search and input pointers will be in sync and match characters until the run pattern is interrupted. Then *L* characters have been matched in total, *L* > *D*, and the code is \[*D*, *L*, *c*\].

Upon decoding \[*D*, *L*, *c*\], again, *D* = *L*<sub>R</sub>. When the first *L*<sub>R</sub> characters are read to the output, this corresponds to a single run unit appended to the output buffer. At this point, the read pointer could be thought of as only needing to return int(*L*/*L*<sub>R</sub>) + (1 if *L* mod *L*<sub>R</sub> ≠ 0) times to the start of that single buffered run unit, read *L*<sub>R</sub> characters (or maybe fewer on the last return), and repeat until a total of *L* characters are read. But mirroring the encoding process, since the pattern is repetitive, the read pointer need only trail in sync with the write pointer by a fixed distance equal to the run length *L*<sub>R</sub> until *L* characters have been copied to output in total.

Considering the above, especially if the compression of data runs is expected to predominate, the window search should begin at the end of the window and proceed backwards, since run patterns, if they exist, will be found first and allow the search to terminate, absolutely if the current maximal matching sequence length is met, or judiciously, if a sufficient length is met, and finally for the simple possibility that the data is more recent and may correlate better with the next input.

### Pseudocode

\[
[edit](http://en.wikipedia.org/w/index.php?title=LZ77_and_LZ78&action=edit&section=3)\]

The following [pseudocode](https://en.wikipedia.org/wiki/Pseudocode) is a reproduction of the LZ77 compression algorithm sliding window.

**while** input is not empty **do**
    match := longest repeated occurrence of input that begins in window
    
    **if** match exists **then**
        d := distance to start of match
        l := length of match
        c := char following match in input
    **else**
        d := 0
        l := 0
        c := first char of input
    **end if
    
    output** (d, l, c)
    
    discard *l* + 1 chars from front of window
    s := pop *l* + 1 chars from front of input
    append s to back of window
**repeat**

### Implementations

\[
[edit](http://en.wikipedia.org/w/index.php?title=LZ77_and_LZ78&action=edit&section=4)\]

Even though all LZ77 algorithms work by definition on the same basic principle, they can vary widely in how they encode their compressed data to vary the numerical ranges of a length–distance pair, alter the number of bits consumed for a length–distance pair, and distinguish their length–distance pairs from *literals* (raw data encoded as itself, rather than as part of a length–distance pair). A few examples:

- The algorithm illustrated in Lempel and Ziv's original 1977 article outputs all its data three values at a time: the length and distance of the longest match found in the buffer, and the literal that followed that match. If two successive characters in the input stream could be encoded only as literals, the length of the length–distance pair would be 0.
- [LZSS](https://en.wikipedia.org/wiki/Lempel–Ziv–Storer–Szymanski) improves on LZ77 by using a 1-bit flag to indicate whether the next chunk of data is a literal or a length–distance pair, and using literals if a length–distance pair would be longer.
- In the PalmDoc format, a length–distance pair is always encoded by a two-byte sequence. Of the 16 bits that make up these two bytes, 11 bits go to encoding the distance, 3 go to encoding the length, and the remaining two are used to make sure the decoder can identify the first byte as the beginning of such a two-byte sequence.
- In the implementation used for many games by [Electronic Arts](https://en.wikipedia.org/wiki/Electronic_Arts),<sup>[\[9\]](http://en.wikipedia.org/wiki/LZ77_and_LZ78#cite_note-9)</sup> the size in bytes of a length–distance pair can be specified inside the first byte of the length–distance pair itself; depending on whether the first byte begins with a 0, 10, 110, or 111 (when read in [big-endian](https://en.wikipedia.org/wiki/Endianness) bit orientation), the length of the entire length–distance pair can be 1 to 4 bytes.
- As of 2008<sup>[\[update\]](https://en.wikipedia.org/w/index.php?title=LZ77_and_LZ78&action=edit)</sup>, the most popular LZ77-based compression method is [DEFLATE](https://en.wikipedia.org/wiki/DEFLATE); it combines LZSS with [Huffman coding](https://en.wikipedia.org/wiki/Huffman_coding).<sup>[\[10\]](http://en.wikipedia.org/wiki/LZ77_and_LZ78#cite_note-10)</sup> Literals, lengths, and a symbol to indicate the end of the current block of data are all placed together into one alphabet. Distances can be safely placed into a separate alphabet; because a distance only occurs just after a length, it cannot be mistaken for another kind of symbol or vice versa.

## LZ78

\[
[edit](http://en.wikipedia.org/w/index.php?title=LZ77_and_LZ78&action=edit&section=5)\]

The LZ78 algorithms compress sequential data by building a dictionary of token sequences from the input, and then replacing the second and subsequent occurrence of the sequence in the data stream with a reference to the dictionary entry. The observation is that the number of repeated sequences is a good measure of the non-random nature of a sequence. The algorithms represent the dictionary as an *n*-ary tree, where *n* is the number of tokens used to form token sequences. Each dictionary entry is of the form `dictionary[...] = {index, token}`, where `index` is the index to a dictionary entry representing a previously seen sequence, and `token` is the next token from the input that makes this entry unique in the dictionary. Note how the algorithm is greedy, and so nothing is added to the table until a unique making token is found. The algorithm is to initialize last matching index = 0 and next available index = 1 and then, for each token of the input stream, the dictionary searched for a match: `{last matching index, token}`. If a match is found, then last matching index is set to the index of the matching entry, nothing is output, and last matching index is left representing the input so far. Input is processed until a match is *not* found. Then a new dictionary entry is created, `dictionary[next available index] = {last matching index, token}`, and the algorithm outputs last matching index, followed by token, then resets last matching index = 0 and increments next available index. As an example, consider the sequence of tokens `AABBA`, which would assemble the dictionary;

```
0 {0,_}
1 {0,A}
2 {1,B}
3 {0,B}
```
and the output sequence of the compressed data would be `0A1B0B`. Note that the last `A` is not represented yet, as the algorithm cannot know what comes next. In practice, an EOF marker is added to the input: `AABBA$`, for example. Note also that in this case the output `0A1B0B1$` is longer than the original input, but compression ratio improves considerably as the dictionary grows, and in binary the indexes need not be represented by any more than the minimum number of bits.[\[11\]](http://en.wikipedia.org/wiki/LZ77_and_LZ78#cite_note-11)

Decompression consists of rebuilding the dictionary from the compressed sequence. From the sequence `0A1B0B1$` the first entry is always the terminator `0 {...}` , and the first from the sequence would be `1 {0,A}` . The `A` is added to the output. The second pair from the input is `1B` and results in entry number 2 in the dictionary, `{1,B}`. The token `B` is output, preceded by the sequence represented by dictionary entry 1. Entry 1 is an `A` (followed by "entry 0" – nothing) so `AB` is added to the output. Next `0B` is added to the dictionary as the next entry, `3 {0,B}` , and `B` (preceded by nothing) is added to the output. Finally a dictionary entry for `1$` is created, and `A$` is output, resulting in `A AB B A$`, or `AABBA`, removing the spaces and EOF marker.

## LZW

\[
[edit](http://en.wikipedia.org/w/index.php?title=LZ77_and_LZ78&action=edit&section=6)\]

[LZW](https://en.wikipedia.org/wiki/Lempel–Ziv–Welch) is an LZ78-based algorithm that uses a dictionary pre-initialized with all possible characters (symbols) or emulation of a pre-initialized dictionary. The main improvement of [LZW](https://en.wikipedia.org/wiki/Lempel–Ziv–Welch) is that when a match is not found, the current input stream character is assumed to be the first character of an existing string in the dictionary (since the dictionary is initialized with all possible characters), so only the *last matching index* is output (which may be the pre-initialized dictionary index corresponding to the previous (or the initial) input character). Refer to the [LZW](https://en.wikipedia.org/wiki/Lempel–Ziv–Welch) article for implementation details.

[BTLZ](https://en.wikipedia.org/wiki/BTLZ?action=edit&redlink=1) is an LZ78-based algorithm that was developed for use in real-time communications systems (originally modems) and standardized by CCITT/ITU as [V.42bis](https://en.wikipedia.org/wiki/V.42bis). When the [trie](https://en.wikipedia.org/wiki/Trie)-structured dictionary is full, a simple re-use/recovery algorithm is used to ensure that the dictionary can keep adapting to changing data. A counter cycles through the dictionary.  When a new entry is needed, the counter steps through the dictionary until a leaf node is found (a node with no dependents).  This is deleted and the space re-used for the new entry. This is simpler to implement than LRU or LFU and achieves equivalent performance.

## See also

\[
[edit](http://en.wikipedia.org/w/index.php?title=LZ77_and_LZ78&action=edit&section=7)\]

- [Lempel–Ziv–Stac](https://en.wikipedia.org/wiki/Lempel–Ziv–Stac) (LZS)

## References

\[
[edit](http://en.wikipedia.org/w/index.php?title=LZ77_and_LZ78&action=edit&section=8)\]

1. [↑](http://en.wikipedia.org/wiki/LZ77_and_LZ78#cite_ref-1) [Ziv, Jacob](https://en.wikipedia.org/wiki/Jacob_Ziv); [Lempel, Abraham](https://en.wikipedia.org/wiki/Abraham_Lempel) (May 1977). "A Universal Algorithm for Sequential Data Compression". *[IEEE Transactions on Information Theory](https://en.wikipedia.org/wiki/IEEE_Transactions_on_Information_Theory)*. **23** (3): 337–343. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/TIT.1977.1055714](https://doi.org/10.1109%2FTIT.1977.1055714). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [9267632](https://api.semanticscholar.org/CorpusID:9267632).
2. [↑](http://en.wikipedia.org/wiki/LZ77_and_LZ78#cite_ref-2) [Ziv, Jacob](https://en.wikipedia.org/wiki/Jacob_Ziv); [Lempel, Abraham](https://en.wikipedia.org/wiki/Abraham_Lempel) (September 1978). "Compression of Individual Sequences via Variable-Rate Coding". *[IEEE Transactions on Information Theory](https://en.wikipedia.org/wiki/IEEE_Transactions_on_Information_Theory)*. **24** (5): 530–536. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/TIT.1978.1055934](https://doi.org/10.1109%2FTIT.1978.1055934).
3. [↑](http://en.wikipedia.org/wiki/LZ77_and_LZ78#cite_ref-3) [US Patent No. 5532693](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/5532693) Adaptive data compression system with systolic string matching logic
4. [↑](http://en.wikipedia.org/wiki/LZ77_and_LZ78#cite_ref-4) ["Lossless Data Compression: LZ78"](https://cs.stanford.edu/people/eroberts/courses/soco/projects/data-compression/lossless/lz78/concept.htm). *cs.stanford.edu*.
5. [↑](http://en.wikipedia.org/wiki/LZ77_and_LZ78#cite_ref-5) ["Milestones:Lempel–Ziv Data Compression Algorithm, 1977"](https://www.ieeeghn.org/wiki/index.php/Milestones:Lempel-Ziv_Data_Compression_Algorithm,_1977). *IEEE Global History Network*. [Institute of Electrical and Electronics Engineers](https://en.wikipedia.org/wiki/Institute_of_Electrical_and_Electronics_Engineers). 22 July 2014. Retrieved 9 November 2014.
6. [↑](http://en.wikipedia.org/wiki/LZ77_and_LZ78#cite_ref-6) Joanna, Goodrich. ["IEEE Medal of Honor Goes to Data Compression Pioneer Jacob Ziv"](https://spectrum.ieee.org/ieee-medal-of-honor-goes-to-data-compression-pioneer-jacob-ziv). *IEEE Spectrum: Technology, Engineering, and Science News*. Retrieved 18 January 2021.
7. [↑](http://en.wikipedia.org/wiki/LZ77_and_LZ78#cite_ref-7) [Peter Shor](https://en.wikipedia.org/wiki/Peter_Shor) (14 October 2005). ["Lempel–Ziv notes"](https://web.archive.org/web/20210528171521/http://www-math.mit.edu/~shor/PAM/lempel_ziv_notes.pdf) (PDF). Archived from [the original](https://math.mit.edu/~shor/PAM/lempel_ziv_notes.pdf) (PDF) on 28 May 2021. Retrieved 9 November 2014.
8. [↑](http://en.wikipedia.org/wiki/LZ77_and_LZ78#cite_ref-8) Cover, Thomas M.; Thomas, Joy A. (2006). *Elements of information theory* (2nd ed.). Hoboken, N.J: Wiley-Interscience. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-471-24195-9](https://en.wikipedia.org/wiki/Special:BookSources/978-0-471-24195-9).
9. [↑](http://en.wikipedia.org/wiki/LZ77_and_LZ78#cite_ref-9) ["QFS Compression (RefPack)"](http://wiki.niotso.org/QFS_compression). *Niotso Wiki*. Retrieved 9 November 2014.
10. [↑](http://en.wikipedia.org/wiki/LZ77_and_LZ78#cite_ref-10) Feldspar, Antaeus (23 August 1997). ["An Explanation of the Deflate Algorithm"](https://www.zlib.net/feldspar.html). *comp.compression [newsgroup](https://en.wikipedia.org/wiki/Usenet_newsgroup)*. zlib.net. Retrieved 9 November 2014.
11. [↑](http://en.wikipedia.org/wiki/LZ77_and_LZ78#cite_ref-11) Goemans, Michel (27 April 2015). ["Lempel-Ziv codes"](https://math.mit.edu/~goemans/18310S15/lempel-ziv-notes.pdf) (PDF). *MIT Mathematics*.

## External links

\[
[edit](http://en.wikipedia.org/w/index.php?title=LZ77_and_LZ78&action=edit&section=9)\]

- Media related to [LZ77 algorithm](https://commons.wikimedia.org/wiki/Category:LZ77%20algorithm) at Wikimedia Commons
- Media related to [LZ78 algorithm](https://commons.wikimedia.org/wiki/Category:LZ78%20algorithm) at Wikimedia Commons
- ["The LZ77 algorithm"](http://oldwww.rasip.fer.hr/research/compress/algorithms/fund/lz/lz77.html). *Data Compression Reference Center: RASIP working group*. [Faculty of Electrical Engineering and Computing, University of Zagreb](https://en.wikipedia.org/wiki/Faculty_of_Electrical_Engineering_and_Computing,_University_of_Zagreb). 1997. Retrieved 22 June 2012.`{{`[cite web](https://en.wikipedia.org/wiki/Template:Cite_web)}}
:  CS1 maint: deprecated archival service ([link](https://en.wikipedia.org/wiki/Category:CS1_maint:_deprecated_archival_service))

- ["The LZ78 algorithm"](http://oldwww.rasip.fer.hr/research/compress/algorithms/fund/lz/lz78.html). *Data Compression Reference Center: RASIP working group*. Faculty of Electrical Engineering and Computing, University of Zagreb. 1997. Retrieved 22 June 2012.`{{`[cite web](https://en.wikipedia.org/wiki/Template:Cite_web)}}
:  CS1 maint: deprecated archival service ([link](https://en.wikipedia.org/wiki/Category:CS1_maint:_deprecated_archival_service))

- ["The LZW algorithm"](http://oldwww.rasip.fer.hr/research/compress/algorithms/fund/lz/lzw.html). *Data Compression Reference Center: RASIP working group*. Faculty of Electrical Engineering and Computing, University of Zagreb. 1997. Retrieved 22 June 2012.`{{`[cite web](https://en.wikipedia.org/wiki/Template:Cite_web)}}
:  CS1 maint: deprecated archival service ([link](https://en.wikipedia.org/wiki/Category:CS1_maint:_deprecated_archival_service))
