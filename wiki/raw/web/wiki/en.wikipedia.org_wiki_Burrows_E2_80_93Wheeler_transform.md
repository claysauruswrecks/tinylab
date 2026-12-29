---
source_url: http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform
ingested: 2026-12-28
kind: web-capture
title: "Burrows–Wheeler transform"
sha256: 16584b66a2f1af74dab86cca76c667e3c399d866b9f43a47e7cd93e3943987fd
---
# Burrows–Wheeler transform

| Burrows–Wheeler transform |  | 
|---|---|
| Class | preprocessing for lossless compression | 
| Data structure | string | 
| [Worst-case](https://en.wikipedia.org/wiki/Best,_worst_and_average_case) [performance](https://en.wikipedia.org/wiki/Time_complexity) | *O*(*n*) | 
| [Worst-case](https://en.wikipedia.org/wiki/Best,_worst_and_average_case) [space complexity](https://en.wikipedia.org/wiki/Space_complexity) | *O*(*n*) | 

The **Burrows–Wheeler transform** (**BWT**) rearranges a [character string](<https://en.wikipedia.org/wiki/Character_string_(computer_science)>) into runs of similar characters, in a manner that can be reversed to recover the original string. Since [compression](https://en.wikipedia.org/wiki/Data_compression) techniques such as [move-to-front transform](https://en.wikipedia.org/wiki/Move-to-front_transform) and [run-length encoding](https://en.wikipedia.org/wiki/Run-length_encoding) are more effective when such runs are present, the BWT can be used as a preparatory step to improve the efficiency of a compression algorithm, and is used this way in software such as [bzip2](https://en.wikipedia.org/wiki/Bzip2). The  algorithm can be implemented efficiently using a [suffix array](https://en.wikipedia.org/wiki/Suffix_array) thus reaching linear time complexity.

It was invented by [David Wheeler](<https://en.wikipedia.org/wiki/David_Wheeler_(computer_scientist)>) in 1983, and later published by him and [Michael Burrows](<https://en.wikipedia.org/wiki/Michael_Burrows_(computer_scientist)>) in 1994. Their paper included a compression algorithm, called the **Block-sorting Lossless Data Compression Algorithm** or **BSLDCA**, that compresses data by using the BWT followed by move-to-front coding and [Huffman coding](https://en.wikipedia.org/wiki/Huffman_coding) or [arithmetic coding](https://en.wikipedia.org/wiki/Arithmetic_coding).[\[1\]](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_note-Burrows1994-1)[\[2\]](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_note-u822-2)

## Description

\[
[edit](http://en.wikipedia.org/w/index.php?title=Burrows%E2%80%93Wheeler_transform&action=edit&section=1)\]

The transform is done by constructing a matrix (known as the Burrows–Wheeler matrix<sup>[\[3\]](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_note-langmead-3)</sup>) whose rows are the [circular shifts](https://en.wikipedia.org/wiki/Circular_shift) of the input text, sorted in [lexicographic order](https://en.wikipedia.org/wiki/Lexicographic_order), then taking the final column of that matrix.

To allow the transform to be reversed, one additional step is necessary: either the index of the original string in the Burrows–Wheeler matrix must be returned along with the transformed string (the approach shown in the original paper by Burrows and Wheeler<sup>[\[1\]](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_note-Burrows1994-1)</sup>) or a special end-of-text character must be added at the start or end of the input text before the transform is executed.[\[3\]](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_note-langmead-3)

### Example

\[
[edit](http://en.wikipedia.org/w/index.php?title=Burrows%E2%80%93Wheeler_transform&action=edit&section=2)\]

Given an input string `S = ^BANANA$` (step 1 in the table below), rotate it *N* times (step 2), where `N = 8` is the length of the `S` string considering also the red `^` character representing the start of the string and the red `$` character representing the [EOF](https://en.wikipedia.org/wiki/End-of-file) pointer; these rotations, or circular shifts, are then sorted lexicographically (step 3). The output of the encoding phase is the last column `L = BNN^AA$A` after step 3, and the index (0-based) `I` of the row containing the original string `S`, in this case `I = 6`.

It is not necessary to use both `$` and `^`, but at least one must be used, else we cannot invert the transform, since all circular permutations of a string have the same Burrows–Wheeler transform.

| Transformation |  |  |  |  | 
|---|---|---|---|---|
| 1. Input | 2. All rotations | 3. Sort into lexical order | 4. Take the last column | 5. Output | 
|---|---|---|---|---|
| ^BANANA$ | ^BANANA$ $^BANANA A$^BANAN NA$^BANA ANA$^BAN NANA$^BA ANANA$^B BANANA$^ | **A**NANA$^B **A**NA$^BAN **A**$^BANAN **B**ANANA$^ **N**ANA$^BA **N**A$^BANA ^BANANA$ **$^**BANANA | ANANA$^**B** ANA$^BA**N** A$^BANA**N** BANANA$**^** NANA$^B**A** NA$^BAN**A** ^BANANA**$** $^BANAN**A** | BNN^AA$A | 

### Pseudocode

\[
[edit](http://en.wikipedia.org/w/index.php?title=Burrows%E2%80%93Wheeler_transform&action=edit&section=3)\]

The following [pseudocode](https://en.wikipedia.org/wiki/Pseudocode) gives a simple (though inefficient) way to calculate the BWT and its inverse. It assumes that the input string `s` contains a special character "EOF", which is the last character and occurs nowhere else in the text.

**function** BWT (*string* s)
    create a table, where the rows are all possible rotations of s
    sort rows alphabetically
    **return** (last column of the table)

**function** inverseBWT (*string* s)
    create empty table
    **repeat** length(s) **times**
        // first insert creates first column
        insert s as a column of table before first column of the table
        sort rows of the table alphabetically
    **return** (row that ends with the "EOF" character)

## Explanation

\[
[edit](http://en.wikipedia.org/w/index.php?title=Burrows%E2%80%93Wheeler_transform&action=edit&section=4)\]

If the original string had several substrings that occurred often, then the BWT-transformed string will have several places where a single character is repeated many times in a row,<sup>[\[4\]](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_note-4)</sup> creating more-easily-compressible data. For instance, consider transforming an English text frequently containing the word "the":

For example:

| Input | `THE.MAN.AND.THE.DOG.WAITED.AT.THE.STATION.FOR.THE.TRAIN.TO.THE.CITY` | 
|---|---|
| Output | `NDEENEEODTRNEGRWM..T.EN.HHHHHT.OTTTTTATAC.AOIATDIFOT.ASI..Y..A..I.T` | 

Sorting the rotations of this text groups rotations starting with "he " together, and the last character of such a rotation (which is also the character before the "he ") will usually be "t" (though perhaps occasionally not, such as if the text contained "ache "), so the result of the transform will contain a run, or runs, of many consecutive "t" characters. Similarly, rotations beginning with "e " are grouped together, but "e " is often preceded by "h", so we see the output above contains a run of five consecutive "h" characters.

Thus it can be seen that the success of this transform depends upon one value having a high probability of occurring before a sequence, so that in general it needs fairly long samples (a few kilobytes at least) of appropriate data (such as text).

BWT is interesting not because it generates a more easily encoded output—an ordinary sort would do that—but rather because it does this *reversibly*, allowing the original document to be re-generated from the last column data.

The inverse can be understood this way. Take the final table in the BWT algorithm, and erase all but the last column. Given only this information, you can easily reconstruct the first column. The last column tells you all the characters in the text, so just sort these characters alphabetically to get the first column. Then, the last and first columns (of each row) together give you all *pairs* of successive characters in the document, where pairs are taken cyclically so that the last and first character form a pair. Sorting the list of pairs gives the first *and second* columns. To obtain the third column, the last column is again prepended to the table, and the rows are sorted lexicographically. Continuing in this manner, you can reconstruct the entire list. Then, the row with the "end of file" character at the end is the original text. Reversing the example above is done like this:

| Inverse transformation |  |  |  | 
|---|---|---|---|
| Input |  |  |  | 
| BNN^AA$A |  |  |  | 
| Add 1 | Sort 1 | Add 2 | Sort 2 | 
| B N N ^ A A $ A | A A A B N N ^ $ | BA NA NA ^B AN AN $^ A$ | AN AN A$ BA NA NA ^B $^ | 
| Add 3 | Sort 3 | Add 4 | Sort 4 | 
| BAN NAN NA$ ^BA ANA ANA $^B A$^ | ANA ANA A$^ BAN NAN NA$ ^BA $^B | BANA NANA NA$^ ^BAN ANAN ANA$ $^BA A$^B | ANAN ANA$ A$^B BANA NANA NA$^ ^BAN $^BA | 
| Add 5 | Sort 5 | Add 6 | Sort 6 | 
| BANAN NANA$ NA$^B ^BANA ANANA ANA$^ $^BAN A$^BA | ANANA ANA$^ A$^BA BANAN NANA$ NA$^B ^BANA $^BAN | BANANA NANA$^ NA$^BA ^BANAN ANANA$ ANA$^B $^BANA A$^BAN | ANANA$ ANA$^B A$^BAN BANANA NANA$^ NA$^BA ^BANAN $^BANA | 
| Add 7 | Sort 7 | Add 8 | Sort 8 | 
| BANANA$ NANA$^B NA$^BAN ^BANANA ANANA$^ ANA$^BA $^BANAN A$^BANA | ANANA$^ ANA$^BA A$^BANA BANANA$ NANA$^B NA$^BAN ^BANANA $^BANAN | BANANA$^ NANA$^BA NA$^BANA ^BANANA$ ANANA$^B ANA$^BAN $^BANANA A$^BANAN | ANANA$^B ANA$^BAN A$^BANAN BANANA$^ NANA$^BA NA$^BANA ^BANANA$ $^BANANA | 
| Output |  |  |  | 
| ^BANANA$ |  |  |  | 

## Optimization

\[
[edit](http://en.wikipedia.org/w/index.php?title=Burrows%E2%80%93Wheeler_transform&action=edit&section=5)\]

A number of [optimizations](<https://en.wikipedia.org/wiki/Optimization_(computer_science)>) can make these algorithms run more efficiently without changing the output. There is no need to represent the table in either the encoder or decoder. In the encoder, each row of the table can be represented by a single pointer into the strings, and the sort performed using the indices. In the decoder, there is also no need to store the table, and the decoded string can be generated one character at a time from left to right. Comparative sorting can even be avoided in favor of linear sorting, with performance proportional to the alphabet size and string length. A "character" in the algorithm can be a byte, or a bit, or any other convenient size.

One may also make the observation that mathematically, the encoded string can be computed as a simple modification of the [suffix array](https://en.wikipedia.org/wiki/Suffix_array), and suffix arrays can be computed with linear time and memory. The BWT can be defined with regards to the suffix array SA of text T as (1-based indexing):

There is no need to have an actual 'EOF' character. Instead, a pointer can be used that remembers where in a string the 'EOF' would be if it existed. In this approach, the output of the BWT must include both the transformed string, and the final value of the pointer. The inverse transform then shrinks it back down to the original size: it is given a string and a pointer, and returns just a string.

A complete description of the algorithms can be found in Burrows and Wheeler's paper, or in a number of online sources.<sup>[\[1\]](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_note-Burrows1994-1)</sup> The algorithms vary somewhat by whether EOF is used, and in which direction the sorting was done. In fact, the original formulation did not use an EOF marker.[\[6\]](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_note-Manzini-6)

## Bijective variant

\[
[edit](http://en.wikipedia.org/w/index.php?title=Burrows%E2%80%93Wheeler_transform&action=edit&section=6)\]

Since any rotation of the input string will lead to the same transformed string, the BWT cannot be inverted without adding an EOF marker to the end of the input or doing something equivalent, making it possible to distinguish the input string from all its rotations. Increasing the size of the alphabet (by appending the EOF character) makes later compression steps awkward.

There is a [bijective](https://en.wikipedia.org/wiki/Bijective) version of the transform, by which the transformed string uniquely identifies the original, and the two have the same length and contain exactly the same characters, just in a different order.[\[7\]](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_note-7)[\[8\]](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_note-8)

The bijective transform is computed by factoring the input into a non-increasing sequence of [Lyndon words](https://en.wikipedia.org/wiki/Lyndon_word); such a factorization exists and is unique by the [Chen–Fox–Lyndon theorem](https://en.wikipedia.org/wiki/Chen–Fox–Lyndon_theorem),<sup>[\[9\]](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_note-9)</sup> and may be found in linear time and constant space.<sup>[\[10\]](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_note-10)</sup> The algorithm sorts the rotations of all the words; as in the Burrows–Wheeler transform, this produces a sorted sequence of *n* strings. The transformed string is then obtained by picking the final character of each string in this sorted list.  The one important caveat here is that strings of different lengths are not ordered in the usual way; the two strings are repeated forever, and the infinite repeats are sorted.  For example, "ORO" precedes "OR" because "OROORO..." precedes "OROROR...".

For example, the text "^BANANA$" is transformed into "ANNBAA^$" through these steps (the red $ character indicates the [EOF](https://en.wikipedia.org/wiki/End-of-file) pointer) in the original string. The EOF character is unneeded in the bijective transform, so it is dropped during the transform and re-added to its proper place in the file.

The string is broken into Lyndon words so the words in the sequence are decreasing using the comparison method above. (Note that we're sorting '^' as succeeding other characters.) "^BANANA" becomes (^) (B) (AN) (AN) (A).

| Bijective transformation |  |  |  |  | 
|---|---|---|---|---|
| Input | All rotations | Sorted alphabetically | Last column of rotated Lyndon word | Output | 
| ^BANANA$ | **^**^^^^^^^... (^) **B**BBBBBBB... (B) **ANAN**ANAN... (AN) **NANA**NANA... (NA) **ANAN**ANAN... (AN) **NANA**NANA... (NA) **A**AAAAAAA... (A) | **A**AAAAAAA... (A) **A**NANANAN... (AN) **A**NANANAN... (AN) **B**BBBBBBB... (B) **N**ANANANA... (NA) **N**ANANANA... (NA) **^**^^^^^^^... (^) | **A**AAAAAAA... (**A**) A**N**ANANAN... (A**N**) A**N**ANANAN... (A**N**) **B**BBBBBBB... (**B**) N**A**NANANA... (N**A**) N**A**NANANA... (N**A**) **^**^^^^^^^... (**^**) | ANNBAA^$ | 

| Inverse bijective transform |  |  |  | 
|---|---|---|---|
| Input |  |  |  | 
| `ANNBAA^` |  |  |  | 
| Add 1 | Sort 1 | Add 2 | Sort 2 | 
| ``` A N N B A A ^ ```  | ``` A A A B N N ^ ```  | AA NA NA BB AN AN ^^ | AA AN AN BB NA NA ^^ | 
| Add 3 | Sort 3 | Add 4 | Sort 4 | 
| AAA NAN NAN BBB ANA ANA ^^^ | AAA ANA ANA BBB NAN NAN ^^^ | AAAA NANA NANA BBBB ANAN ANAN ^^^^ | AAAA ANAN ANAN BBBB NANA NANA ^^^^ | 
| Output |  |  |  | 
| `^BANANA` |  |  |  | 

Up until the last step, the process is identical to the inverse Burrows–Wheeler process, but here it will not necessarily give rotations of a single sequence; it instead gives rotations of Lyndon words (which will start to repeat as the process is continued). Here, we can see (repetitions of) four distinct Lyndon words: (A), (AN) (twice), (B), and (^). (NANA... doesn't represent a distinct word, as it is a cycle of ANAN....) At this point, these words are sorted into reverse order: (^), (B), (AN), (AN), (A). These are then concatenated to get

  ^BANANA

The Burrows–Wheeler transform can indeed be viewed as a special case of this bijective transform; instead of the traditional introduction of a new letter from outside our alphabet to denote the end of the string, we can introduce a new letter that compares as preceding all existing letters that is put at the beginning of the string. The whole string is now a Lyndon word, and running it through the bijective process will therefore result in a transformed result that, when inverted, gives back the Lyndon word, with no need for reassembling at the end.

For example, applying the bijective transform gives:

| Input | `SIX.MIXED.PIXIES.SIFT.SIXTY.PIXIE.DUST.BOXES` | 
|---|---|
| Lyndon words | `SIX.MIXED.PIXIES.SIFT.SIXTY.PIXIE.DUST.BOXES` | 
| Output | `STEYDST.E.IXXIIXXSMPPXS.B..EE..SUSFXDIOIIIIT` | 

The bijective transform includes eight runs of identical
characters. These runs are, in order: `XX`,
`II`,
`XX`,
`PP`,
`..`,
`EE`,
`..`,
and
`IIII`.

In total, 18 characters are used in these runs.

## Dynamic Burrows–Wheeler transform

\[
[edit](http://en.wikipedia.org/w/index.php?title=Burrows%E2%80%93Wheeler_transform&action=edit&section=7)\]

When a text is edited, its Burrows–Wheeler transform will change. Salson *et al.*<sup>[\[11\]](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_note-Salson2009-11)</sup> propose an algorithm that deduces the Burrows–Wheeler transform of an edited text from that of the original text, doing a limited number of local reorderings in the original Burrows–Wheeler transform, which can be faster than constructing the Burrows–Wheeler transform of the edited text directly.

## Sample implementation

\[
[edit](http://en.wikipedia.org/w/index.php?title=Burrows%E2%80%93Wheeler_transform&action=edit&section=8)\]

This [Python](<https://en.wikipedia.org/wiki/Python_(programming_language)>) implementation sacrifices speed for simplicity: the program is short, but takes more than the linear time that would be desired in a practical implementation. It essentially does what the pseudocode section does.

Using the [STX/ETX control codes](https://en.wikipedia.org/wiki/C0_and_C1_control_codes#STX) to mark the start and end of the text, and using `s[i:] + s[:i]` to construct the `i`th rotation of `s`, the forward transform takes the last character of each of the sorted rows:

```
from curses.ascii import STX, ETX
def bwt(s: str, start=chr(STX), end=chr(ETX)) -> str:
    r"""
    Apply Burrows–Wheeler transform to input string.
    >>> bwt('BANANA')
    '\x03ANNB\x02AA'
    >>> bwt('BANANA', start='^', end='$')
    'ANNB^AA$'
    >>> bwt('BANANA', start='%', end='$')
    'A$NNB%AA'
    """
    assert (
        start not in s and end not in s
    ), "Input string cannot contain STX and ETX characters"
    s = f"{start}{s}{end}"  # Add start and end of text marker
    # Table of rotations of string
    table = sorted(f"{s[i:]}{s[:i]}" for i, c in enumerate(s))
    last_column = [row[-1:] for row in table]  # Last characters of each row
    return "".join(last_column)  # Convert list of characters into string
```
The inverse transform repeatedly inserts `r` as the left column of the table and sorts the table.  After the whole table is built, it returns the row that ends with ETX, minus the STX and ETX.

```
def inverse_bwt(r: str, start=chr(STX), end=chr(ETX)) -> str:
    r"""
    Apply inverse Burrows–Wheeler transform.
    >>> inverse_bwt('\x03ANNB\x02AA')
    'BANANA'
    >>> inverse_bwt('ANNB^AA$', start='^', end='$')
    'BANANA'
    >>> inverse_bwt('A$NNB%AA', start='%', end='$')
    'BANANA'
    """
    str_len = len(r)
    table = [""] * str_len  # Make empty table
    for _ in range(str_len):
        table = sorted(rc + tc for rc, tc in zip(r, table))  # Add a column of r
    # Iterate over and check whether last character ends with ETX or not
    s = next((row for row in table if row.endswith(end)), "")
    # Retrieve data from array and get rid of start and end markers
    return s.rstrip(end).strip(start)
```
Following implementation notes from Manzini, it is equivalent to use a simple [null character](https://en.wikipedia.org/wiki/Null_character) suffix instead. The sorting should be done in [colexicographic order](https://en.wikipedia.org/wiki/Colexicographic_order) (string read right-to-left), i.e. `sorted(..., key=lambda s: s[::-1])` in Python.<sup>[\[6\]](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_note-Manzini-6)</sup> (The above control codes actually fail to satisfy EOF being the last character; the two codes are actually the *first*. The rotation holds nevertheless.)

## BWT applications

\[
[edit](http://en.wikipedia.org/w/index.php?title=Burrows%E2%80%93Wheeler_transform&action=edit&section=9)\]

As a [lossless compression](https://en.wikipedia.org/wiki/Lossless_compression) algorithm the Burrows–Wheeler transform offers the important quality that its encoding is reversible and hence the original data may be recovered from the resulting compression. The lossless quality of Burrows algorithm has provided for different algorithms with different purposes in mind. To name a few, Burrows–Wheeler transform is used in algorithms for [sequence alignment](https://en.wikipedia.org/wiki/Sequence_alignment), [image compression](https://en.wikipedia.org/wiki/Image_compression), [data compression](https://en.wikipedia.org/wiki/Data_compression), etc. The following is a compilation of some uses given to the Burrows–Wheeler Transform.

### BWT for sequence alignment

\[
[edit](http://en.wikipedia.org/w/index.php?title=Burrows%E2%80%93Wheeler_transform&action=edit&section=10)\]

The advent of [next-generation sequencing](https://en.wikipedia.org/wiki/Next-generation_sequencing) (NGS) techniques at the end of the 2000s decade has led to another application of the Burrows–Wheeler transformation. In NGS, [DNA](https://en.wikipedia.org/wiki/DNA) is fragmented into small pieces, of which the first few bases are [sequenced](https://en.wikipedia.org/wiki/DNA_sequencing), yielding several millions of "reads", each 30 to 500 [base pairs](https://en.wikipedia.org/wiki/Base_pair) ("DNA characters") long. In many experiments, e.g., in [ChIP-Seq](https://en.wikipedia.org/wiki/ChIP-Seq), the task is now to align these reads to a reference [genome](https://en.wikipedia.org/wiki/Genome), i.e., to the known, nearly complete sequence of the organism in question (which may be up to several billion base pairs long). A number of alignment programs, specialized for this task, were published, which initially relied on [hashing](https://en.wikipedia.org/wiki/Hash_function) (e.g., [Eland](<https://en.wikipedia.org/wiki/Eland_(software)?action=edit&redlink=1>), SOAP,<sup>[\[12\]](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_note-Li,_R2008-12)</sup> or Maq<sup>[\[13\]](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_note-Li,_H2008-13)</sup>). In an effort to reduce the memory requirement for sequence alignment, several alignment programs were developed ([Bowtie](<https://en.wikipedia.org/wiki/Bowtie_(sequence_analysis)>),<sup>[\[14\]](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_note-Langmead2009-14)</sup> BWA,<sup>[\[15\]](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_note-Li,_H2009-15)</sup> and SOAP2<sup>[\[16\]](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_note-Li,_R2009-16)</sup>) that use the Burrows–Wheeler transform.

### BWT for image compression

\[
[edit](http://en.wikipedia.org/w/index.php?title=Burrows%E2%80%93Wheeler_transform&action=edit&section=11)\]

The Burrows–Wheeler transformation has proved to be fundamental for [image compression](https://en.wikipedia.org/wiki/Image_compression) applications. For example,<sup>[\[17\]](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_note-Collin,_P2019-17)</sup> Showed a compression pipeline based on the application of the Burrows–Wheeler transformation followed by inversion, run-length, and arithmetic encoders. The pipeline developed in this case is known as Burrows–Wheeler transform with an inversion encoder (BWIC). The results shown by BWIC are shown to outperform the compression performance of well-known and widely used algorithms like [Lossless JPEG](https://en.wikipedia.org/wiki/Lossless_JPEG) and [JPEG 2000](https://en.wikipedia.org/wiki/JPEG_2000). BWIC is shown to outperform those in terms of final compression size of radiography medical images on the order of 5.1% and 4.1% respectively. The improvements are achieved by combining BWIC and a pre-BWIC scan of the image in a vertical snake order fashion. More recently, additional works have shown the implementation of the Burrows–Wheeler Transform in conjunction with the known [move-to-front transform](https://en.wikipedia.org/wiki/Move-to-front_transform) (MTF) achieve near lossless compression of images.[\[18\]](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_note-Devadoss,_CP2019-18)

### BWT for compression of genomic databases

\[
[edit](http://en.wikipedia.org/w/index.php?title=Burrows%E2%80%93Wheeler_transform&action=edit&section=12)\]

Cox et al.<sup>[\[19\]](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_note-Cox,_AJ2012-19)</sup> presented a genomic compression scheme that uses BWT as the algorithm applied during the first stage of compression of several genomic datasets including the human genomic information. Their work proposed that BWT compression could be enhanced by including a second stage compression mechanism called same-as-previous encoding ("SAP"), which makes use of the fact that suffixes of two or more prefix letters could be equal. With the compression mechanism BWT-SAP, Cox et al. showed that in the genomic database ERA015743, 135.5 GB in size, the compression scheme BWT-SAP compresses the ERA015743 dataset by around 94%, to 8.2 GB.

### BWT for sequence prediction

\[
[edit](http://en.wikipedia.org/w/index.php?title=Burrows%E2%80%93Wheeler_transform&action=edit&section=13)\]

BWT has also been proved to be useful on sequence prediction which is a common area of study in [machine learning](https://en.wikipedia.org/wiki/Machine_learning) and [natural-language processing](https://en.wikipedia.org/wiki/Natural-language_processing). In particular, Ktistakis et al.<sup>[\[20\]](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_note-Ktistakis,_R2019-20)</sup> proposed a sequence prediction scheme called SuBSeq that exploits the lossless compression of data of the Burrows–Wheeler transform. SuBSeq exploits BWT by extracting the [FM-index](https://en.wikipedia.org/wiki/FM-index) and then performing a series of operations called backwardSearch, forwardSearch, neighbourExpansion, and getConsequents in order to search for predictions given a [suffix](https://en.wikipedia.org/wiki/Suffix). The predictions are then classified based on a weight and put into an array from which the element with the highest weight is given as the prediction from the SuBSeq algorithm.

## References

\[
[edit](http://en.wikipedia.org/w/index.php?title=Burrows%E2%80%93Wheeler_transform&action=edit&section=14)\]

1. [1](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_ref-Burrows1994_1-0) [2](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_ref-Burrows1994_1-1) [3](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_ref-Burrows1994_1-2) [Burrows, Michael](<https://en.wikipedia.org/wiki/Michael_Burrows_(computer_scientist)>); [Wheeler, David J.](<https://en.wikipedia.org/wiki/David_Wheeler_(British_computer_scientist)>) (May 10, 1994), [*A block sorting lossless data compression algorithm*](https://web.archive.org/web/20030105080431/https://www.hpl.hp.com/techreports/Compaq-DEC/SRC-RR-124.html), Technical Report 124, Digital Equipment Corporation, archived from [the original](https://www.hpl.hp.com/techreports/Compaq-DEC/SRC-RR-124.html) on January 5, 2003
2. [↑](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_ref-u822_2-0) Arnavut, Z.; Magliveras, S.S. (1997). "Block sorting and compression". *Proceedings DCC '97. Data Compression Conference*. IEEE Comput. Soc. Press. pp. 181–190. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/DCC.1997.582009](https://doi.org/10.1109%2FDCC.1997.582009). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-8186-7761-8](https://en.wikipedia.org/wiki/Special:BookSources/978-0-8186-7761-8).
3. [1](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_ref-langmead_3-0) [2](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_ref-langmead_3-1) Langmead, Ben. ["Burrows-Wheeler Transform and FM Index"](https://www.cs.jhu.edu/~langmea/resources/lecture_notes/bwt_and_fm_index.pdf) (PDF). *Johns Hopkins Whiting School of Engineering*. Retrieved 23 April 2025.
4. [↑](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_ref-4) ["adrien-mogenet/scala-bwt"](https://github.com/adrien-mogenet/scala-bwt/blob/master/src/main/scala/me/algos/bwt/BurrowsWheelerCodec.scala). *GitHub*. Retrieved 19 April 2018.
5. [↑](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_ref-5) Simpson, Jared T.; Durbin, Richard (2010-06-15). ["Efficient construction of an assembly string graph using the FM-index"](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC2881401). *Bioinformatics*. **26** (12): i367–i373. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1093/bioinformatics/btq217](https://doi.org/10.1093%2Fbioinformatics%2Fbtq217). [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [1367-4803](https://search.worldcat.org/issn/1367-4803). [PMC](<https://en.wikipedia.org/wiki/PMC_(identifier)>) [2881401](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC2881401). [PMID](<https://en.wikipedia.org/wiki/PMID_(identifier)>) [20529929](https://pubmed.ncbi.nlm.nih.gov/20529929).
6. [1](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_ref-Manzini_6-0) [2](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_ref-Manzini_6-1) Manzini, Giovanni (1999-08-18). ["The Burrows–Wheeler Transform: Theory and Practice"](https://people.unipmn.it/manzini/papers/mfcs99x.pdf) (PDF). *Mathematical Foundations of Computer Science 1999: 24th International Symposium, MFCS'99 Szklarska Poreba, Poland, September 6-10, 1999 Proceedings*. Springer Science & Business Media. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [9783540664086](https://en.wikipedia.org/wiki/Special:BookSources/9783540664086). [Archived](https://ghostarchive.org/archive/20221009/https://people.unipmn.it/manzini/papers/mfcs99x.pdf) (PDF) from the original on 2022-10-09.
7. [↑](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_ref-7) Gil, J.; Scott, D. A. (2009), [*A bijective string sorting transform*](https://web.archive.org/web/20111008001603/http://bijective.dogma.net/00yyy.pdf) (PDF), archived from [the original](http://bijective.dogma.net/00yyy.pdf) (PDF) on 2011-10-08, retrieved 2009-07-09
8. [↑](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_ref-8) Kufleitner, Manfred (2009), "On bijective variants of the Burrows–Wheeler transform", in Holub, Jan; Žďárek, Jan (eds.), [*Prague Stringology Conference*](http://www.stringology.org/event/2009/p07.html), pp. 65–69, [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[0908.0239](https://arxiv.org/abs/0908.0239), [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2009arXiv0908.0239K](https://scixplorer.org/abs/2009arXiv0908.0239K).
9. [↑](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_ref-9)
   - [Lothaire, M.](https://en.wikipedia.org/wiki/M._Lothaire) (1997), *Combinatorics on words*, Encyclopedia of Mathematics and Its Applications, vol. 17, Perrin, D.; Reutenauer, C.; Berstel, J.; Pin, J. E.; Pirillo, G.; Foata, D.; Sakarovitch, J.; Simon, I.; Schützenberger, M. P.; Choffrut, C.; Cori, R.; Lyndon, Roger; Rota, Gian-Carlo. Foreword by Roger Lyndon (2nd ed.), [Cambridge University Press](https://en.wikipedia.org/wiki/Cambridge_University_Press), p. 67, [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-521-59924-5](https://en.wikipedia.org/wiki/Special:BookSources/978-0-521-59924-5), [Zbl](<https://en.wikipedia.org/wiki/Zbl_(identifier)>) [0874.20040](https://zbmath.org/?format=complete&q=an:0874.20040)
10. [↑](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_ref-10) Duval, Jean-Pierre (1983), "Factorizing words over an ordered alphabet", *Journal of Algorithms*, **4** (4): 363–381, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/0196-6774(83)90017-2](https://doi.org/10.1016%2F0196-6774%2883%2990017-2), [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [0196-6774](https://search.worldcat.org/issn/0196-6774), [Zbl](<https://en.wikipedia.org/wiki/Zbl_(identifier)>) [0532.68061](https://zbmath.org/?format=complete&q=an:0532.68061).
11. [↑](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_ref-Salson2009_11-0) Salson M, Lecroq T, Léonard M, Mouchard L (2009). ["A Four-Stage Algorithm for Updating a Burrows–Wheeler Transform"](https://doi.org/10.1016%2Fj.tcs.2009.07.016). *Theoretical Computer Science*. **410** (43): 4350–4359. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/j.tcs.2009.07.016](https://doi.org/10.1016%2Fj.tcs.2009.07.016).
12. [↑](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_ref-Li,_R2008_12-0) Li R; et al. (2008). ["SOAP: short oligonucleotide alignment program"](https://doi.org/10.1093%2Fbioinformatics%2Fbtn025). *Bioinformatics*. **24** (5): 713–714. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1093/bioinformatics/btn025](https://doi.org/10.1093%2Fbioinformatics%2Fbtn025). [PMID](<https://en.wikipedia.org/wiki/PMID_(identifier)>) [18227114](https://pubmed.ncbi.nlm.nih.gov/18227114).
13. [↑](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_ref-Li,_H2008_13-0) Li H, Ruan J, Durbin R (2008-08-19). ["Mapping short DNA sequencing reads and calling variants using mapping quality scores"](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC2577856). *Genome Research*. **18** (11): 1851–1858. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1101/gr.078212.108](https://doi.org/10.1101%2Fgr.078212.108). [PMC](<https://en.wikipedia.org/wiki/PMC_(identifier)>) [2577856](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC2577856). [PMID](<https://en.wikipedia.org/wiki/PMID_(identifier)>) [18714091](https://pubmed.ncbi.nlm.nih.gov/18714091).
14. [↑](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_ref-Langmead2009_14-0) Langmead B, Trapnell C, Pop M, Salzberg SL (2009). ["Ultrafast and memory-efficient alignment of short DNA sequences to the human genome"](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC2690996). *Genome Biology*. **10** (3) R25. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1186/gb-2009-10-3-r25](https://doi.org/10.1186%2Fgb-2009-10-3-r25). [PMC](<https://en.wikipedia.org/wiki/PMC_(identifier)>) [2690996](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC2690996). [PMID](<https://en.wikipedia.org/wiki/PMID_(identifier)>) [19261174](https://pubmed.ncbi.nlm.nih.gov/19261174).
15. [↑](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_ref-Li,_H2009_15-0) Li H, Durbin R (2009). ["Fast and accurate short read alignment with Burrows–Wheeler Transform"](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC2705234). *Bioinformatics*. **25** (14): 1754–1760. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1093/bioinformatics/btp324](https://doi.org/10.1093%2Fbioinformatics%2Fbtp324). [PMC](<https://en.wikipedia.org/wiki/PMC_(identifier)>) [2705234](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC2705234). [PMID](<https://en.wikipedia.org/wiki/PMID_(identifier)>) [19451168](https://pubmed.ncbi.nlm.nih.gov/19451168).
16. [↑](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_ref-Li,_R2009_16-0) Li R; et al. (2009). "SOAP2: an improved ultrafast tool for short read alignment". *Bioinformatics*. **25** (15): 1966–1967. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1093/bioinformatics/btp336](https://doi.org/10.1093%2Fbioinformatics%2Fbtp336). [PMID](<https://en.wikipedia.org/wiki/PMID_(identifier)>) [19497933](https://pubmed.ncbi.nlm.nih.gov/19497933).
17. [↑](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_ref-Collin,_P2019_17-0) Collin P, Arnavut Z, Koc B (2015). "Lossless compression of medical images using Burrows–Wheeler Transformation with Inversion Coder". *2015 37th Annual International Conference of the IEEE Engineering in Medicine and Biology Society (EMBC)*. Vol. 2015. pp. 2956–2959. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/EMBC.2015.7319012](https://doi.org/10.1109%2FEMBC.2015.7319012). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-1-4244-9271-8](https://en.wikipedia.org/wiki/Special:BookSources/978-1-4244-9271-8). [PMID](<https://en.wikipedia.org/wiki/PMID_(identifier)>) [26736912](https://pubmed.ncbi.nlm.nih.gov/26736912). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [4460328](https://api.semanticscholar.org/CorpusID:4460328).
18. [↑](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_ref-Devadoss,_CP2019_18-0) Devadoss CP, Sankaragomathi B (2019). ["Near lossless medical image compression using block BWT–MTF and hybrid fractal compression techniques"](https://link.springer.com/article/10.1007/s10586-018-1801-3). *Cluster Computing*. **22**: 12929–12937. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/s10586-018-1801-3](https://doi.org/10.1007%2Fs10586-018-1801-3). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [33687086](https://api.semanticscholar.org/CorpusID:33687086).
19. [↑](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_ref-Cox,_AJ2012_19-0) Cox AJ, Bauer MJ, Jakobi T, Rosone G (2012). "Large-scale compression of genomic sequence databases with the Burrows–Wheeler transform". *Bioinformatics*. **28** (11). Oxford University Press: 1415–1419. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1205.0192](https://arxiv.org/abs/1205.0192). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1093/bioinformatics/bts173](https://doi.org/10.1093%2Fbioinformatics%2Fbts173). [PMID](<https://en.wikipedia.org/wiki/PMID_(identifier)>) [22556365](https://pubmed.ncbi.nlm.nih.gov/22556365).
20. [↑](http://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform#cite_ref-Ktistakis,_R2019_20-0) Ktistakis R, Fournier-Viger P, Puglisi SJ, Raman R (2019). ["Succinct BWT-Based Sequence Prediction"](https://figshare.com/articles/conference_contribution/Succinct_BWT-based_Sequence_prediction/10200137). *Database and Expert Systems Applications*. Lecture Notes in Computer Science. Vol. 11707. pp. 91–101. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/978-3-030-27618-8\_7](https://doi.org/10.1007%2F978-3-030-27618-8_7). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-3-030-27617-1](https://en.wikipedia.org/wiki/Special:BookSources/978-3-030-27617-1). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [201058996](https://api.semanticscholar.org/CorpusID:201058996).

## External links

\[
[edit](http://en.wikipedia.org/w/index.php?title=Burrows%E2%80%93Wheeler_transform&action=edit&section=15)\]

- [Article by Mark Nelson on the BWT](http://marknelson.us/1996/09/01/bwt/) [Archived](https://web.archive.org/web/20170325024404/http://marknelson.us/1996/09/01/bwt/) 2017-03-25 at the [Wayback Machine](https://en.wikipedia.org/wiki/Wayback_Machine)
- [A Bijective String-Sorting Transform, by Gil and Scott](http://bijective.dogma.net/00yyy.pdf) [Archived](https://web.archive.org/web/20111008001603/http://bijective.dogma.net/00yyy.pdf) 2011-10-08 at the [Wayback Machine](https://en.wikipedia.org/wiki/Wayback_Machine)
- [Yuta's openbwt-v1.5.zip contains source code for various BWT routines including BWTS for bijective version](https://web.archive.org/web/20170306035431/https://encode.ru/attachment.php?attachmentid=959&d=1249146089)
- [On Bijective Variants of the Burrows–Wheeler Transform, by Kufleitner](https://arxiv.org/abs/0908.0239)
- [Blog post](https://google-opensource.blogspot.com/2008/06/debuting-dcs-bwt-experimental-burrows.html) and [project page](https://code.google.com/p/dcs-bwt-compressor/) for an open-source compression program and library based on the Burrows–Wheeler algorithm
- [MIT open courseware lecture on BWT (Foundations of Computational and Systems Biology)](https://www.youtube.com/watch?v=P3ORBMon8aw)
- [League Table Sort (LTS) or The Weighting algorithm to BWT by Abderrahim Hechachena](https://github.com/abderrahimh/ARahim)
