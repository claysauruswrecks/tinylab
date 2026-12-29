---
source_url: http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm
ingested: 2026-12-28
kind: web-capture
title: "LZMA"
sha256: e29fede3128b3c452a2105bb4b49b402d7e99889eb93faa0769cb63ca0fefa7c
---
# LZMA

[Lempel-Ziv-Markov chain algorithm](http://en.wikipedia.org/w/index.php?title=Lempel-Ziv-Markov_chain_algorithm&redirect=no))

**LZMA** (**Lempel–Ziv–Markov chain algorithm**<sup>[\[1\]](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_note-1)</sup>) is a [lossless data compression](https://en.wikipedia.org/wiki/Lossless_data_compression) algorithm developed since 1998 by Igor Pavlov, the developer of [7-Zip](https://en.wikipedia.org/wiki/7-Zip). It has been used in the [7z](https://en.wikipedia.org/wiki/7z) format of the 7-Zip archiver since 2001.<sup>[\[2\]](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_note-7z_format-2)</sup> This algorithm uses a [dictionary compression](https://en.wikipedia.org/wiki/Dictionary_coder) scheme somewhat similar to the [LZ77](https://en.wikipedia.org/wiki/LZ77) algorithm published by [Abraham Lempel](https://en.wikipedia.org/wiki/Abraham_Lempel) and [Jacob Ziv](https://en.wikipedia.org/wiki/Jacob_Ziv) in 1977 and features a high compression ratio (generally higher than [bzip2](https://en.wikipedia.org/wiki/Bzip2))[\[3\]](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_note-gzip_bzip_lzma_bench-3)<sup>[\[4\]](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_note-4)</sup> and a variable compression-dictionary size (up to 4 [GB](https://en.wikipedia.org/wiki/Gigabyte)),<sup>[\[5\]](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_note-LZMA_Format-5)</sup> while still maintaining decompression speed similar to other commonly used compression algorithms.[\[6\]](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_note-6)

**LZMA2** is a simple container format that allows multi-threaded compression and decompression using multiple separate LZMA streams. It is used in both in the 7z and the xz format.[\[7\]](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_note-7)

## Overview

\[
[edit](http://en.wikipedia.org/w/index.php?title=LZMA&action=edit&section=1)\]

LZMA uses a [dictionary compression](https://en.wikipedia.org/wiki/Dictionary_coder) algorithm (a variant of [LZ77](https://en.wikipedia.org/wiki/LZ77) with huge dictionary sizes and special support for repeatedly used match distances), whose output is then encoded with a [range encoder](https://en.wikipedia.org/wiki/Range_encoding), using a complex model to make a probability prediction of each bit.  The dictionary compressor finds matches using sophisticated dictionary data structures, and produces a stream of literal symbols and phrase references, which is encoded one bit at a time by the range encoder: many encodings are possible, and a [dynamic programming](https://en.wikipedia.org/wiki/Dynamic_programming) algorithm is used to select an optimal one under certain approximations.[\[8\]](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_note-lzma-sdk-format-8)

Prior to LZMA, most encoder models were purely byte-based (i.e. they coded each bit using only a cascade of contexts to represent the dependencies on previous bits from the same byte).  The main innovation of LZMA is that instead of a generic byte-based model, LZMA's model uses contexts specific to the bitfields in each representation of a literal or phrase: this is nearly as simple as a generic byte-based model, but gives much better compression because it avoids mixing unrelated bits together in the same context. Furthermore, compared to classic dictionary compression (such as the one used in [zip](<https://en.wikipedia.org/wiki/ZIP_(file_format)>) and [gzip](https://en.wikipedia.org/wiki/Gzip) formats), the dictionary sizes can be and usually are much larger, taking advantage of the large amount of memory available on modern systems.[\[8\]](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_note-lzma-sdk-format-8)

## Compressed format overview

\[
[edit](http://en.wikipedia.org/w/index.php?title=LZMA&action=edit&section=2)\]

In LZMA compression, the compressed stream is a stream of bits, encoded using an adaptive binary range coder. The stream is divided into packets, each packet describing either a single byte, or an LZ77 sequence with its length and distance implicitly or explicitly encoded.  Each part of each packet is modelled with independent contexts, so the probability predictions for each bit are correlated with the values of that bit (and related bits from the same field) in previous packets of the same type.
Both the lzip<sup>[\[9\]](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_note-lzip-format-9)</sup> and the LZMA SDK documentation describe this stream format.[\[8\]](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_note-lzma-sdk-format-8)

There are 7 types of packets:[\[9\]](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_note-lzip-format-9)

| Packed code (bit sequence) | Packet name | Packet description | 
|---|---|---|
| 0 + byteCode | LIT | A single byte encoded using an adaptive binary range coder. | 
| 1+0 + len + dist | MATCH | A typical LZ77 sequence describing sequence length and distance. | 
| 1+1+0+0 | SHORTREP | A one-byte LZ77 sequence. Distance is equal to the last used LZ77 distance. | 
| 1+1+0+1 + len | LONGREP\[0\] | An LZ77 sequence. Distance is equal to the last used LZ77 distance. | 
| 1+1+1+0 + len | LONGREP\[1\] | An LZ77 sequence. Distance is equal to the second last used LZ77 distance. | 
| 1+1+1+1+0 + len | LONGREP\[2\] | An LZ77 sequence. Distance is equal to the third last used LZ77 distance. | 
| 1+1+1+1+1 + len | LONGREP\[3\] | An LZ77 sequence. Distance is equal to the fourth last used LZ77 distance. | 

LONGREP\[\*\] refers to LONGREP\[0–3\] packets, \*REP refers to both LONGREP and SHORTREP, and \*MATCH refers to both MATCH and \*REP.

LONGREP\[n\] packets remove the distance used from the list of the most recent distances and reinsert it at the front, to avoid useless repeated entry, while MATCH just adds the distance to the front even if already present in the list and SHORTREP and LONGREP\[0\] don't alter the list.

The length is encoded as follows:

| Length code (bit sequence) | Description | 
|---|---|
| 0+ 3 bits | The length encoded using 3 bits, gives the lengths range from 2 to 9. | 
| 1+0+ 3 bits | The length encoded using 3 bits, gives the lengths range from 10 to 17. | 
| 1+1+ 8 bits | The length encoded using 8 bits, gives the lengths range from 18 to 273. | 

As in LZ77, the length is not limited by the distance, because copying from the dictionary is defined as if the copy was performed byte by byte, keeping the distance constant.

Distances are logically 32-bit and distance 0 points to the most recently added byte in the dictionary.

The distance encoding starts with a 6-bit "distance slot", which determines how many further bits are needed. Distances are decoded as a binary concatenation of, from most to least significant, two bits depending on the distance slot, some bits encoded with fixed 0.5 probability, and some context encoded bits, according to the following table (distance slots 0−3 directly encode distances 0−3).

| Distance encoding \[8\] |  |  |  | 
|---|---|---|---|
| 6-bit distance slot | Highest 2 bits | Fixed 0.5 probability bits | Context encoded bits | 
|---|---|---|---|
| 0 | 00 | 0 | 0 | 
| 1 | 01 | 0 | 0 | 
| 2 | 10 | 0 | 0 | 
| 3 | 11 | 0 | 0 | 
| 4 | 10 | 0 | 1 | 
| 5 | 11 | 0 | 1 | 
| 6 | 10 | 0 | 2 | 
| 7 | 11 | 0 | 2 | 
| 8 | 10 | 0 | 3 | 
| 9 | 11 | 0 | 3 | 
| 10 | 10 | 0 | 4 | 
| 11 | 11 | 0 | 4 | 
| 12 | 10 | 0 | 5 | 
| 13 | 11 | 0 | 5 | 
| 14–62 (even) | 10 | slot / 2 − 5 | 4 | 
| 15–63 (odd) | 11 | (slot − 1) / 2 − 5 | 4 | 

## Decompression algorithm details

\[
[edit](http://en.wikipedia.org/w/index.php?title=LZMA&action=edit&section=3)\]

No complete natural language specification of the compressed format seems to exist, other than the one attempted in the following text.

The description below is based on the compact [XZ](https://en.wikipedia.org/wiki/XZ_Utils) Embedded decoder by Lasse Collin included in the Linux kernel source<sup>[\[10\]](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_note-10)</sup> from which the LZMA and LZMA2 algorithm details can be relatively easily deduced: thus, while citing source code as reference is not ideal, any programmer should be able to check the claims below with a few hours of work.

### Range coding of bits

\[
[edit](http://en.wikipedia.org/w/index.php?title=LZMA&action=edit&section=4)\]

LZMA data is at the lowest level decoded one bit at a time by the range decoder, at the direction of the LZMA decoder.

Context-based range decoding is invoked by the LZMA algorithm passing it a reference to the "context", which consists of the unsigned 11-bit variable *prob* (typically implemented using a 16-bit data type) representing the predicted probability of the bit being 0, which is read and updated by the range decoder (and should be initialized to , representing 0.5 probability).

Fixed probability range decoding instead assumes a 0.5 probability, but operates slightly differently from context-based range decoding.

The range decoder state consists of two unsigned 32-bit variables, *range* (representing the range size), and *code* (representing the encoded point within the range).

Initialization of the range decoder consists of setting *range* to 2<sup>32</sup> − 1, and *code* to the 32-bit value starting at the second byte in the stream interpreted as big-endian; the first byte in the stream is completely ignored.

Normalization proceeds in this way:

1. Shift both *range* and *code* left by 8 bits
2. Read a byte from the compressed stream
3. Set the least significant 8 bits of *code* to the byte value read

Context-based range decoding of a bit using the *prob* probability variable proceeds in this way:

1. If *range* is less than , perform normalization
2. Set *bound* to 
3. If *code* is less than *bound*:
   1. Set *range* to *bound*
   2. Set *prob* to *prob* + 
   3. Return bit 0
4. Otherwise (if *code* is greater than or equal to the *bound*):
   1. Set *range* to *range* − *bound*
   2. Set *code* to *code* − *bound*
   3. Set *prob* to 
   4. Return bit 1

Fixed-probability range decoding of a bit proceeds in this way:

1. If *range* is less than , perform normalization
2. Set *range* to 
3. If *code* is less than *range*:
   1. Return bit 0
4. Otherwise (if *code* is greater or equal than *range*):
   1. Set *code* to *code* − *range*
   2. Return bit 1

The Linux kernel implementation of fixed-probability decoding in `rc_direct()`, for performance reasons, does not include a conditional branch, but instead subtracts *range* from *code* unconditionally. The resulting sign bit is used to both decide the bit to return and to generate a mask that is combined with *code* and added to *range*.

Note that:

1. The division by  when computing *bound* and floor operation is done before the multiplication, not after (apparently to avoid requiring fast hardware support for 32-bit multiplication with a 64-bit result)
2. Fixed probability decoding is not strictly equivalent to context-based range decoding with any *prob* value, due to the fact that context-based range decoding discards the lower 11 bits of *range* before multiplying by *prob* as just described, while fixed probability decoding only discards the last bit

### Range coding of integers

\[
[edit](http://en.wikipedia.org/w/index.php?title=LZMA&action=edit&section=5)\]

The range decoder also provides the bit-tree, reverse bit-tree and fixed probability integer decoding facilities, which are used to decode integers, and generalize the single-bit decoding described above.
To decode unsigned integers less than *limit*, an array of (*limit* − 1) 11-bit probability variables is provided, which are conceptually arranged as the internal nodes of a complete binary tree with *limit* leaves.

Non-reverse bit-tree decoding works by keeping a pointer to the tree of variables, which starts at the root. As long as the pointer does not point to a leaf, a bit is decoded using the variable indicated by the pointer, and the pointer is moved to either the left or right children depending on whether the bit is 0 or 1; when the pointer points to a leaf, the number associated with the leaf is returned.

Non-reverse bit-tree decoding thus happens from most significant to least significant bit, stopping when only one value in the valid range is possible (this conceptually allows to have range sizes that are not powers of two, even though LZMA does not make use of this).

Reverse bit-tree decoding instead decodes from least significant bit to most significant bits, and thus only supports ranges that are powers of two, and always decodes the same number of bits. It is equivalent to performing non-reverse bittree decoding with a power of two *limit*, and reversing the last log<sub>2</sub>(*limit*) bits of the result.

In the rc\_bittree function in the Linux kernel, integers are actually returned in the \[*limit*, 2 × *limit*) range (with *limit* added to the conceptual value), and the variable at index 0 in the array is unused, while the one at index 1 is the root, and the left and right children indices are computed as 2*i* and 2*i* + 1. The rc\_bittree\_reverse function instead adds integers in the \[0, *limit*) range to a caller-provided variable, where *limit* is implicitly represented by its logarithm, and has its own independent implementation for efficiency reasons.

Fixed probability integer decoding simply performs fixed probability bit decoding repeatedly, reading bits from the most to the least significant.

### LZMA configuration

\[
[edit](http://en.wikipedia.org/w/index.php?title=LZMA&action=edit&section=6)\]

The LZMA decoder is configured by an *lclppb* "properties" byte and a dictionary size. The value of the *lclppb* byte is , where:*lc* + *lp* \* 9 + *pb* \* 9 \* 5

- *lc* is the number of high bits of the previous byte to use as a context for literal encoding (the default value used by the LZMA SDK is 3)
- *lp* is the number of low bits of the dictionary position to include in *literal\_pos\_state* (the default value used by the LZMA SDK is 0)
- *pb* is the number of low bits of the dictionary position to include in *pos\_state* (the default value used by the LZMA SDK is 2)

In non-LZMA2 streams, *lc* must not be greater than 8, and *lp* and *pb* must not be greater than 4; this results in a range of 0 to 224. In LZMA2 streams,  and *lc* + *lppb* must not be greater than 4; this provides a much larger set of impossible values.

In the 7-zip LZMA file format, configuration is performed by a header containing the "properties" byte followed by the 32-bit little-endian dictionary size in bytes. In LZMA2, the properties byte can optionally be changed at the start of LZMA2 LZMA packets, while the dictionary size is specified in the LZMA2 header as later described.

### LZMA coding contexts

\[
[edit](http://en.wikipedia.org/w/index.php?title=LZMA&action=edit&section=7)\]

The LZMA packet format has already been described, and this section specifies how LZMA statistically models the LZ-encoded streams, or in other words which probability variables are passed to the range decoder to decode each bit.

Those probability variables are implemented as multi-dimensional arrays; before introducing them, a few values that are used as indices in these multidimensional arrays are defined.

The *state* value is conceptually based on which of the patterns in the following table match the latest 2–4 packet types seen, and is implemented as a state machine state updated according to the transition table listed in the table every time a packet is output.

The initial state is 0, and thus packets before the beginning are assumed to be LIT packets.

| state | previous packets |  |  |  | next state when next packet is |  |  |  | 
|---|---|---|---|---|---|---|---|---|
|  | 4th previous | 3rd previous | 2nd previous | previous | LIT | MATCH | LONGREP\[\*\] | SHORTREP | 
| 0 |  | LIT | LIT | LIT | 0 | 7 | 8 | 9 | 
| 1 |  | MATCH | LIT | LIT | 0 | 7 | 8 | 9 | 
| 2 |  | LONGREP\[\*\] | LIT | LIT | 0 | 7 | 8 | 9 | 
|  | \*MATCH | SHORTREP |  |  |  |  |  |  | 
| 3 | LIT | SHORTREP | LIT | LIT | 0 | 7 | 8 | 9 | 
| 4 |  |  | MATCH | LIT | 1 | 7 | 8 | 9 | 
| 5 |  |  | LONGREP\[\*\] | LIT | 2 | 7 | 8 | 9 | 
|  |  | \*MATCH | SHORTREP |  |  |  |  |  | 
| 6 |  | LIT | SHORTREP | LIT | 3 | 7 | 8 | 9 | 
| 7 |  |  | LIT | MATCH | 4 | 10 | 11 | 11 | 
| 8 |  |  | LIT | LONGREP\[\*\] | 5 | 10 | 11 | 11 | 
| 9 |  |  | LIT | SHORTREP | 6 | 10 | 11 | 11 | 
| 10 |  |  | \*MATCH | MATCH | 4 | 10 | 11 | 11 | 
| 11 |  |  | \*MATCH | \*REP | 5 | 10 | 11 | 11 | 

The *pos\_state* and *literal\_pos\_state* values consist of respectively the *pb* and *lp* (up to 4, from the LZMA header or LZMA2 properties packet) least significant bits of the dictionary position (the number of bytes coded since the last dictionary reset modulo the dictionary size). Note that the dictionary size is normally the multiple of a large power of 2, so these values are equivalently described as the least significant bits of the number of uncompressed bytes seen since the last dictionary reset.

The *prev\_byte\_lc\_msbs* value is set to the *lc* (up to 4, from the LZMA header or LZMA2 properties packet) most significant bits of the previous uncompressed byte.

The *is\_REP* value denotes whether a packet that includes a length is a LONGREP rather than a MATCH.

The *match\_byte* value is the byte that would have been decoded if a SHORTREP packet had been used (in other words, the byte found at the dictionary at the last used distance); it is only used just after a \*MATCH packet.

*literal\_bit\_mode* is an array of 8 values in the 0–2 range, one for each bit position in a byte, which are 1 or 2 if the previous packet was a \*MATCH and it is either the most significant bit position or all the more significant bits in the literal to encode/decode are equal to the bits in the corresponding positions in *match\_byte*, while otherwise it is 0; the choice between the 1 or 2 values depends on the value of the bit at the same position in *match\_byte*.

The literal/Literal set of variables can be seen as a "pseudo-bit-tree" similar to a bit-tree but with 3 variables instead of 1 in every node, chosen depending on the *literal\_bit\_mode* value at the bit position of the next bit to decode after the bit-tree context denoted by the node.

The claim, found in some sources, that literals after a \*MATCH are coded as the XOR of the byte value with *match\_byte* is incorrect; they are instead coded simply as their byte value, but using the pseudo-bit-tree just described and the additional context listed in the table below.

The probability variable groups used in LZMA are those:

| XZ name | LZMA SDK name | Parameterized by | Used when | Coding mode | If bit 0 then | If bit 1 then | 
|---|---|---|---|---|---|---|
| is\_match | IsMatch | *state*, *pos\_state* | packet start | bit | LIT | \*MATCH | 
| is\_rep | IsRep | *state* | after bit sequence 1 | bit | MATCH | \*REP | 
| is\_rep0 | IsRepG0 | *state* | after bit sequence 11 | bit | SHORTREP/LONGREP\[0\] | LONGREP\[1–3\] | 
| is\_rep0\_long | IsRep0Long | *state*, *pos\_state* | after bit sequence 110 | bit | SHORTREP | LONGREP\[0\] | 
| is\_rep1 | IsRepG1 | *state* | after bit sequence 111 | bit | LONGREP\[1\] | LONGREP\[2/3\] | 
| is\_rep2 | IsRepG2 | *state* | after bit sequence 1111 | bit | LONGREP\[2\] | LONGREP\[3\] | 
| literal | Literal | *prev\_byte\_lc\_msbs*, *literal\_pos\_state*, *literal_bit_mode*[bit position], bit-tree context | after bit sequence 0 | 256 values pseudo-bit-tree | literal byte value |  | 
| dist\_slot | PosSlot | `min(`*match_length*, 5), bit-tree context | distance: start | 64 values bit-tree | distance slot |  | 
| dist\_special | SpecPos | *distance\_slot*, reverse bit-tree context | distance: 4–13 distance slots | `((`*distance_slot* >> 1) − 1)-bit reverse bit-tree | low bits of distance |  | 
| dist\_align | Align | reverse bit-tree context | distance: 14+ distance slots, after fixed probability bits | 4-bit reverse bit-tree | low bits of distance |  | 
| len\_dec.choice | LenChoice | *is\_REP* | match length: start | bit | 2–9 length | 10+ length | 
| len\_dec.choice2 | LenChoice2 | *is\_REP* | match length: after bit sequence 1 | bit | 10–17 length | 18+ length | 
| len\_dec.low | LenLow | *is\_REP*, *pos\_state*, bit-tree context | match length: after bit sequence 0 | 8 values bit-tree | low bits of length |  | 
| len\_dec.mid | LenMid | *is\_REP*, *pos\_state*, bit-tree context | match length: after bit sequence 10 | 8 values bit-tree | middle bits of length |  | 
| len\_dec.high | LenHigh | *is\_REP*, bit-tree context | match length: after bit sequence 11 | 256 values bit-tree | high bits of length |  | 

### LZMA2 format

\[
[edit](http://en.wikipedia.org/w/index.php?title=LZMA&action=edit&section=8)\]

The LZMA2 container supports multiple runs of compressed LZMA data and uncompressed data. Each LZMA compressed run can have a different LZMA configuration and dictionary. This improves the compression of partially or completely incompressible files and allows multithreaded compression and multithreaded decompression by breaking the file into runs that can be compressed or decompressed independently in parallel.

The LZMA2 header consists of a byte indicating the dictionary size:

- 40 indicates a 4 GB − 1 dictionary size
- Even values less than 40 indicate a 2<sup>*v*/2 + 12</sup> bytes dictionary size
- Odd values less than 40 indicate a 3×2<sup>(*v* − 1)/2 + 11</sup> bytes dictionary size
- Values higher than 40 are invalid

LZMA2 data consists of packets starting with a control byte, with the following values:

- 0 denotes the end of the file
- 1 denotes a dictionary reset followed by an uncompressed chunk
- 2 denotes an uncompressed chunk without a dictionary reset
- 3–0x7f are invalid values
- 0x80–0xff denotes an LZMA chunk, where the lowest 5 bits are used as bit 16–20 of the uncompressed size minus one, and bit 5–6 indicates what should be reset

Bits 5–6 for LZMA chunks can be:

- 0: nothing reset
- 1: state reset
- 2: state reset, properties reset using properties byte
- 3: state reset, properties reset using properties byte, dictionary reset

LZMA state resets cause a reset of all LZMA state except the dictionary, and specifically:

- The range coder
- The *state* value
- The last distances for repeated matches
- All LZMA probabilities

Uncompressed chunks consist of:

- A 16-bit big-endian value encoding the data size minus one
- The data to be copied verbatim into the dictionary and the output

LZMA chunks consist of:

- A 16-bit big-endian value encoding the low 16 bits of the uncompressed size minus one
- A 16-bit big-endian value encoding the compressed size minus one
- A properties/lclppb byte if bit 6 in the control byte is set
- The LZMA compressed data, starting with the 5 bytes (of which the first is ignored) used to initialize the range coder (which are included in the compressed size)

### xz and 7z formats

\[
[edit](http://en.wikipedia.org/w/index.php?title=LZMA&action=edit&section=9)\]

The .[xz](https://en.wikipedia.org/wiki/XZ_Utils) format, which can contain LZMA2 data, is documented at *tukaani.org*,<sup>[\[11\]](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_note-11)</sup> while the .7z file format, which can contain either LZMA or LZMA2 data, is documented in the 7zformat.txt file contained in the LZMA SDK.[\[12\]](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_note-LZMA_SDK-12)

## 7-Zip reference implementation

\[
[edit](http://en.wikipedia.org/w/index.php?title=LZMA&action=edit&section=10)\]

The LZMA implementation extracted from [7-Zip](https://en.wikipedia.org/wiki/7-Zip) is available as LZMA SDK. It was originally dual-licensed under both the [GNU LGPL](https://en.wikipedia.org/wiki/GNU_Lesser_General_Public_License) and [Common Public License](https://en.wikipedia.org/wiki/Common_Public_License),<sup>[\[13\]](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_note-13)</sup> with an additional special exception for linked binaries, but was placed by [Igor Pavlov](<https://en.wikipedia.org/wiki/Igor_Pavlov_(programmer)>) in the [public domain](https://en.wikipedia.org/wiki/Public_domain) on December 2, 2008, with the release of version 4.62.[\[12\]](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_note-LZMA_SDK-12)

LZMA2 compression, which is an improved version of LZMA,<sup>[\[14\]](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_note-14)</sup> is now the default compression method for the .7z format, starting with version 9.30 on October 26, 2012.[\[15\]](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_note-15)

The reference [open source](https://en.wikipedia.org/wiki/Open-source_license) LZMA compression library was originally written in [C++](https://en.wikipedia.org/wiki/C++) but has been ported to [ANSI C](<https://en.wikipedia.org/wiki/C_(programming_language)>), [C#](<https://en.wikipedia.org/wiki/C_Sharp_(programming_language)>), and [Java](<https://en.wikipedia.org/wiki/Java_(programming_language)>).<sup>[\[12\]](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_note-LZMA_SDK-12)</sup> There are also third-party [Python](<https://en.wikipedia.org/wiki/Python_(programming_language)>) bindings for the C++ library,<sup>[\[16\]](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_note-16)</sup> as well as ports of LZMA to [Pascal](<https://en.wikipedia.org/wiki/Pascal_(programming_language)>),[\[17\]](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_note-17)[Go](<https://en.wikipedia.org/wiki/Go_(programming_language)>)<sup>[\[18\]](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_note-18)</sup> and [Ada](<https://en.wikipedia.org/wiki/Ada_(programming_language)>).[\[19\]](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_note-19)

The 7-Zip implementation uses several variants of [hash chains](https://en.wikipedia.org/wiki/Hash_chain), [binary trees](https://en.wikipedia.org/wiki/Binary_tree) and [Patricia trees](https://en.wikipedia.org/wiki/Patricia_tree) as the basis for its dictionary search algorithm.

In addition to LZMA, the SDK and 7-Zip also implements multiple [preprocessing filters](https://en.wikipedia.org/wiki/7z#Pre-processing_filters) intended to improve compression, ranging from simple [delta encoding](https://en.wikipedia.org/wiki/Delta_encoding) (for images) and [BCJ](<https://en.wikipedia.org/wiki/BCJ_(algorithm)>) for executable code. It also provides some other compression algorithms used in 7z.

Decompression-only code for LZMA generally compiles to around 5 KB, and the amount of RAM required during decompression is principally determined by the size of the [sliding window](https://en.wikipedia.org/wiki/LZ77_and_LZ78) used during compression. Small code size and relatively low memory overhead, particularly with smaller dictionary lengths, and free source code make the LZMA decompression algorithm well-suited to [embedded](https://en.wikipedia.org/wiki/Embedded_system) applications.

## Other implementations

\[
[edit](http://en.wikipedia.org/w/index.php?title=LZMA&action=edit&section=11)\]

In addition to the 7-Zip reference implementation, the following support the LZMA format.

- [xz](https://en.wikipedia.org/wiki/XZ_Utils): a streaming implementation that contains a [gzip](https://en.wikipedia.org/wiki/Gzip)-like command line tool supporting LZMA2 in its xz file format. It made its way into several software of the [Unix-like](https://en.wikipedia.org/wiki/Unix-like) world with its high performance (compared to [bzip2](https://en.wikipedia.org/wiki/Bzip2)) and small size (compared to [gzip](https://en.wikipedia.org/wiki/Gzip)).<sup>[\[3\]](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_note-gzip_bzip_lzma_bench-3)</sup> The [Linux kernel](https://en.wikipedia.org/wiki/Linux_kernel), [dpkg](https://en.wikipedia.org/wiki/Dpkg) and [RPM](https://en.wikipedia.org/wiki/RPM_Package_Manager) systems contains xz code, and many software distributors like [kernel.org](https://en.wikipedia.org/wiki/Linux_kernel), [Debian](https://en.wikipedia.org/wiki/Debian)<sup>[\[20\]](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_note-dpkg_use_xz-20)</sup> and [Fedora](<https://en.wikipedia.org/wiki/Fedora_(operating_system)>) now use xz for compressing their releases.
- [lzip](https://en.wikipedia.org/wiki/Lzip): another LZMA implementation mostly for Unix-like systems that is an alternative to xz.<sup>[\[21\]](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_note-lzip_bench-21)</sup> It features a simpler file format with easier error recovery.<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>
- [ZIPX](<https://en.wikipedia.org/wiki/Zip_(file_format)>): an extension to the [ZIP](<https://en.wikipedia.org/wiki/Zip_(file_format)>) compression format that was created by [WinZip](https://en.wikipedia.org/wiki/WinZip) starting with version 12.1.  It also can use various other compression methods such as [BZip](https://en.wikipedia.org/wiki/Bzip2) and [PPMd](https://en.wikipedia.org/wiki/Prediction_by_partial_matching).<sup>[\[22\]](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_note-zipx-22)</sup>

## References

\[
[edit](http://en.wikipedia.org/w/index.php?title=LZMA&action=edit&section=12)\]

1. [↑](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_ref-1) Salomon, David (March 20, 2007). *Data Compression: The Complete Reference*. Springer London. p. 242. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [9781846286032](https://en.wikipedia.org/wiki/Special:BookSources/9781846286032).
2. [↑](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_ref-7z_format_2-0) Igor Pavlov (2001-12-05). ["7z Format"](https://www.7-zip.org/7z.html). [Archived](https://web.archive.org/web/20011205060104/http://www.7-zip.org/7z.html) from the original on 5 December 2001.
3. [1](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_ref-gzip_bzip_lzma_bench_3-0) [2](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_ref-gzip_bzip_lzma_bench_3-1) Lasse Collin (2005-05-31). ["A Quick Benchmark: Gzip vs. Bzip2 vs. LZMA"](http://tukaani.org/lzma/benchmarks.html). Retrieved 2015-10-21. - LZMA Unix Port was finally replaced by xz which features better and faster compression; from here we know even LZMA Unix Port was a lot better than gzip and bzip2.
4. [↑](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_ref-4) Klausmann, Tobias (2008-05-08). ["Gzip, Bzip2 and Lzma compared"](https://web.archive.org/web/20130106193958/http://blog.i-no.de/archives/2008/05/08/index.html#e2008-05-08T16_35_13.txt). *Blog of an Alpha animal*. Archived from [the original](http://blog.i-no.de/archives/2008/05/08/index.html#e2008-05-08T16_35_13.txt) on 2013-01-06. Retrieved 2013-06-16.
5. [↑](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_ref-LZMA_Format_5-0) Unknown (2013). ["7z Format"](http://www.7-zip.org/7z.html). Retrieved 2013-06-16.
6. [↑](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_ref-6) Mahoney, Matt. ["Data Compression Explained"](http://mattmahoney.net/dc/dce.html#Section_52). Retrieved 2013-11-13.
7. [↑](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_ref-7) ["XZ data compression in Linux — The Linux Kernel documentation"](https://www.kernel.org/doc/html/latest/staging/xz.html). *www.kernel.org*. Retrieved 2025-12-22.
8. [1](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_ref-lzma-sdk-format_8-0) [2](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_ref-lzma-sdk-format_8-1) [3](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_ref-lzma-sdk-format_8-2) [4](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_ref-lzma-sdk-format_8-3) ["LZMA Specification.7z in LZMA SDK"](https://www.7-zip.org/sdk.html). *7-zip.org*.
9. [1](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_ref-lzip-format_9-0) [2](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_ref-lzip-format_9-1) ["Lzip Stream Format"](https://www.nongnu.org/lzip/manual/lzip_manual.html#Stream-format). *Lzip Manual*. Retrieved 14 November 2019.
10. [↑](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_ref-10) Collin, Lasse; Pavlov, Igor. ["lib/xz/xz\_dec\_lzma2.c"](https://git.kernel.org/cgit/linux/kernel/git/torvalds/linux.git/tree/lib/xz/xz_dec_lzma2.c). Retrieved 2013-06-16.
11. [↑](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_ref-11) ["The .xz File Format"](http://tukaani.org/xz/xz-file-format.txt). 2009-08-27. Retrieved 2013-06-16.
12. [1](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_ref-LZMA_SDK_12-0) [2](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_ref-LZMA_SDK_12-1) [3](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_ref-LZMA_SDK_12-2) Igor Pavlov (2013). ["LZMA SDK (Software Development Kit)"](http://7-zip.org/sdk.html). Retrieved 2013-06-16.
13. [↑](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_ref-13) ["Browse /LZMA SDK/4.23"](https://sourceforge.net/projects/sevenzip/files/LZMA%20SDK/4.23/). [SourceForge](https://en.wikipedia.org/wiki/SourceForge). Retrieved 2014-02-12.
14. [↑](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_ref-14) ["Inno Setup Help"](http://www.jrsoftware.org/ishelp/index.php?topic=setup_compression). jrsoftware.org. Retrieved 2013-06-16. LZMA2 is a modified version of LZMA that offers a better compression ratio for uncompressible data (random data expands about 0.005%, compared to 1.35% with original LZMA), and optionally can compress multiple parts of large files in parallel, greatly increasing compression speed but with a possible reduction in compression ratio.
15. [↑](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_ref-15) ["HISTORY of the 7-Zip"](http://www.7-zip.org/history.txt). 2012-10-26. Retrieved 2013-06-16.
16. [↑](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_ref-16) Bauch, Joachim (2010-04-07). ["PyLZMA – Platform independent python bindings for the LZMA compression library"](http://www.joachim-bauch.de/projects/pylzma/). Retrieved 2013-06-16.
17. [↑](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_ref-17) Birtles, Alan (2006-06-13). ["Programming Help: Pascal LZMA SDK"](http://www.birtles.org.uk/programming). Retrieved 2013-06-16.
18. [↑](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_ref-18) Vieru, Andrei (2012-06-28). ["compress/lzma package for Go 1"](http://webarchive.loc.gov/all/20160921065754/http://lzma.googlecode.com/). Archived from [the original](http://lzma.googlecode.com/) on 2016-09-21. Retrieved 2013-06-16.
19. [↑](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_ref-19) ["Zip-Ada"](https://unzip-ada.sourceforge.net/).
20. [↑](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_ref-dpkg_use_xz_20-0) Guillem Jover. ["Accepted dpkg 1.17.0 (source amd64 all)"](http://packages.qa.debian.org/d/dpkg/news/20130727T040302Z.html). *Debian Package QA*. Retrieved 2015-10-21.
21. [↑](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_ref-lzip_bench_21-0) Diaz, Diaz. ["Lzip Benchmarks"](http://lzip.nongnu.org/lzip_benchmark.html). LZIP (nongnu).
22. [↑](http://en.wikipedia.org/wiki/Lempel-Ziv-Markov_chain_algorithm#cite_ref-zipx_22-0) ["What is a Zipx File?"](http://kb.winzip.com/kb/entry/7). WinZip.com. Retrieved 2016-03-14.

## External links

\[
[edit](http://en.wikipedia.org/w/index.php?title=LZMA&action=edit&section=13)\]
