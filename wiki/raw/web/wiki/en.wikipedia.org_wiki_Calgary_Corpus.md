---
source_url: http://en.wikipedia.org/wiki/Calgary_Corpus
ingested: 2026-12-28
kind: web-capture
title: "Calgary corpus"
sha256: b68d7bef9877f561f3f686f14d75dd838bb6b5c0088a21b34ea4749e5129cac7
---
# Calgary corpus

[Calgary Corpus](http://en.wikipedia.org/w/index.php?title=Calgary_Corpus&redirect=no))


The **Calgary corpus** is a collection of [text](https://en.wikipedia.org/wiki/Text_file) and [binary data](https://en.wikipedia.org/wiki/Binary_data) files, commonly used for comparing [data compression](https://en.wikipedia.org/wiki/Data_compression) algorithms. It was created by [Ian Witten](https://en.wikipedia.org/wiki/Ian_Witten), Tim Bell and John Cleary from the [University of Calgary](https://en.wikipedia.org/wiki/University_of_Calgary) in 1987 and was commonly used in the 1990s. In 1997 it was replaced by the [Canterbury corpus](https://en.wikipedia.org/wiki/Canterbury_corpus),<sup>[\[1\]](http://en.wikipedia.org/wiki/Calgary_Corpus#cite_note-1)</sup> based on concerns about how representative the Calgary corpus was,<sup>[\[2\]](http://en.wikipedia.org/wiki/Calgary_Corpus#cite_note-2)</sup> but the Calgary corpus still exists for comparison and is still useful for its originally intended purpose.

## Contents

\[
[edit](http://en.wikipedia.org/w/index.php?title=Calgary_corpus&action=edit&section=1)\]

In its most commonly used form, the corpus consists of 14 files totaling 3,141,622 bytes as follows.

| Size (bytes) | File name | Description | 
|---|---|---|
| 111,261 | BIB | ASCII text in UNIX " [refer](<https://en.wikipedia.org/wiki/Refer_(software)>)" format – 725 bibliographic references. | 
| 768,771 | BOOK1 | unformatted ASCII text – Thomas Hardy: Far from the Madding Crowd. | 
| 610,856 | BOOK2 | ASCII text in UNIX " [troff](https://en.wikipedia.org/wiki/Troff)" format – Witten: Principles of Computer Speech. | 
| 102,400 | GEO | 32 bit numbers in IBM floating point format – seismic data. | 
| 377,109 | NEWS | ASCII text – [USENET](https://en.wikipedia.org/wiki/USENET) batch file on a variety of topics. | 
| 21,504 | OBJ1 | [VAX](https://en.wikipedia.org/wiki/VAX) executable program – compilation of PROGP. | 
| 246,814 | OBJ2 | [Macintosh](https://en.wikipedia.org/wiki/Compact_Macintosh) executable program – "Knowledge Support System" of B.R. Gaines. | 
| 53,161 | PAPER1 | UNIX "troff" format – Witten, Neal, Cleary: Arithmetic Coding for Data Compression. | 
| 82,199 | PAPER2 | UNIX "troff" format – Witten: Computer (in)security. | 
| 513,216 | PIC | 1728 x 2376 [bitmap image](https://en.wikipedia.org/wiki/Bitmap_image) (MSB first): text in French and line diagrams. | 
| 39,611 | PROGC | Source code in C – UNIX [compress](https://en.wikipedia.org/wiki/Compress) v4.0. | 
| 71,646 | PROGL | Source code in Lisp – system software. | 
| 49,379 | PROGP | Source code in Pascal – program to evaluate PPM compression. | 
| 93,695 | TRANS | ASCII and control characters – transcript of a terminal session. | 

There is also a less commonly used 18 file version which include 4 additional text files in UNIX "troff" format, PAPER3 through PAPER6. The maintainers of the Canterbury corpus website notes that "they don't add to the evaluation".[\[3\]](http://en.wikipedia.org/wiki/Calgary_Corpus#cite_note-3)

## Benchmarks

\[
[edit](http://en.wikipedia.org/w/index.php?title=Calgary_corpus&action=edit&section=2)\]

The Calgary corpus was a commonly used [benchmark](<https://en.wikipedia.org/wiki/Benchmark_(computing)>) for data compression in the 1990s. Results were most commonly listed in bits per byte (bpb) for each file and then summarized by averaging. More recently, it has been common to just add the compressed sizes of all of the files. This is called a *[weighted average](https://en.wikipedia.org/wiki/Weighted_average)* because it is equivalent to weighting the compression ratios by the original file sizes. The UCLC benchmark<sup>[\[4\]](http://en.wikipedia.org/wiki/Calgary_Corpus#cite_note-4)</sup> by Johan de Bock uses this method.

For some data compressors it is possible to compress the corpus smaller by combining the inputs into an uncompressed archive (such as a [tar](<https://en.wikipedia.org/wiki/Tar_(file_format)>) file) before compression because of [mutual information](https://en.wikipedia.org/wiki/Mutual_information) between the text files. In other cases, the compression is worse because the compressor handles nonuniform statistics poorly. This method was used in a benchmark in the online book *Data Compression Explained* by Matt Mahoney.[\[5\]](http://en.wikipedia.org/wiki/Calgary_Corpus#cite_note-5)

The table below shows the compressed sizes of the 14 file Calgary corpus using both methods for some popular compression programs. Options, when used, select best compression. For a more complete list, see the above benchmarks.

| Compressor | Options | As 14 separate files | As a tar file | 
|---|---|---|---|
| Uncompressed |  | 3,141,622 | 3,152,896 | 
| [compress](https://en.wikipedia.org/wiki/Compress) |  | 1,272,772 | 1,319,521 | 
| [Info-ZIP](https://en.wikipedia.org/wiki/Info-ZIP) 2.32 | -9 | 1,020,781 | 1,023,042 | 
| [gzip](https://en.wikipedia.org/wiki/Gzip) 1.3.5 | -9 | 1,017,624 | 1,022,810 | 
| [bzip2](https://en.wikipedia.org/wiki/Bzip2) 1.0.3 | -9 | 828,347 | 860,097 | 
| [7-zip](https://en.wikipedia.org/wiki/7-zip) 9.12b |  | 848,687 | 824,573 | 
| [bzip3](https://en.wikipedia.org/wiki/Bzip3?action=edit&redlink=1) 1.1.8 |  | 765,939 | 779,795 | 
| [ppmd](http://compression.ru/ds/) Jr1 | -m256 -o16 | 740,737 | 754,243 | 
| [ppmonstr](http://compression.ru/ds/) J |  | 675,485 | 669,497 | 
| [ZPAQ](https://en.wikipedia.org/wiki/ZPAQ) v7.15 | -method 5 | 659,709 | 659,853 | 

## Compression challenge

\[
[edit](http://en.wikipedia.org/w/index.php?title=Calgary_corpus&action=edit&section=3)\]

The "Calgary corpus Compression and [SHA-1](https://en.wikipedia.org/wiki/SHA-1) crack Challenge"<sup>[\[6\]](http://en.wikipedia.org/wiki/Calgary_Corpus#cite_note-6)</sup> was a contest started by Leonid A. Broukhis on May 21, 1996 to compress the 14 file version of the Calgary corpus. The contest offered a small cash prize which has varied over time. Currently the prize is US $1 per 111 byte improvement over the previous result. According to the rules of the contest, an entry must consist of both the compressed data and the decompression program packed into one of several standard archive formats. Time and memory limits, archive formats, and decompression languages have been relaxed over time. Before the challenge closed, the program must have run within 24 hours on a 2000 MIPS machine under [Windows](https://en.wikipedia.org/wiki/Windows) or [Linux](https://en.wikipedia.org/wiki/Linux) and used less than 800 MB memory. A [SHA-1](https://en.wikipedia.org/wiki/SHA-1) challenge was later added. It allows the decompression program to output files different from the Calgary corpus as long as they hash to the same values as the original files. So far, that part of the challenge has not been met.

The contest has been restarted by [Matt Mahoney](<https://en.wikipedia.org/wiki/Matt_Mahoney_(computer_scientist)>) under amended rules<sup>[\[7\]](http://en.wikipedia.org/wiki/Calgary_Corpus#cite_note-7)</sup>. The contestants submit programs (either 32- or 64-bit Linux or Windows executables, or source code written in C, C++ or Perl) that must run to completion in 6 hours or less on a Core i7 M620 with 4 GB memory.

The history of the winning entries is as follows.

| Size (bytes) | Month/year | Author | 
|---|---|---|
| 759,881 | 09/1997 | Malcolm Taylor | 
| 692,154 | 08/2001 | Maxim Smirnov | 
| 680,558 | 09/2001 | Maxim Smirnov | 
| 653,720 | 11/2002 | Serge Voskoboynikov | 
| 645,667 | 10/01/2004 | Matt Mahoney | 
| 637,116 | 02/04/2004 | Alexander Ratushnyak | 
| 608,980 | 31/12/2004 | Alexander Ratushnyak | 
| 603,416 | 04/04/2005 | Przemysław Skibiński | 
| 596,314 | 10/2005 | Alexander Ratushnyak | 
| 593,620 | 03/12/2005 | Alexander Ratushnyak | 
| 589,863 | 05/2006 | Alexander Ratushnyak | 
| 580,170 | 02/07/2010 | Alexander Ratushnyak | 
| 574,266 | 16/12/2026 | Clinton Mills | 
| 570,421 | 18/12/2026 | [Kamila Szewczyk](https://en.wikipedia.org/wiki/Kamila_Szewczyk?action=edit&redlink=1) | 
| 567,847 | 19/12/2026 | [Kamila Szewczyk](https://en.wikipedia.org/wiki/Kamila_Szewczyk?action=edit&redlink=1) | 
| 561,481 | 20/12/2026 | Jordan Parsons | 
| 548,447 | 22/12/2026 | [Kamila Szewczyk](https://en.wikipedia.org/wiki/Kamila_Szewczyk?action=edit&redlink=1) | 

## See also

\[
[edit](http://en.wikipedia.org/w/index.php?title=Calgary_corpus&action=edit&section=4)\]

## References

\[
[edit](http://en.wikipedia.org/w/index.php?title=Calgary_corpus&action=edit&section=5)\]

1. [↑](http://en.wikipedia.org/wiki/Calgary_Corpus#cite_ref-1) Ian H. Witten; Alistair Moffat; Timothy C. Bell (1999). [*Managing Gigabytes: Compressing and Indexing Documents and Images*](https://books.google.com/books?id=2F74jyPl48EC&q=%22calgary+corpus%22+%22canterbury+corpus%22&pg=PA92). Morgan Kaufmann. p. 92. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [9781558605701](https://en.wikipedia.org/wiki/Special:BookSources/9781558605701).
2. [↑](http://en.wikipedia.org/wiki/Calgary_Corpus#cite_ref-2) Salomon, David (2007). [*Data Compression: The Complete Reference*](https://books.google.com/books?id=ujnQogzx_2EC&q=%22calgary+corpus%22+%22canterbury+corpus+started%22&pg=PA12) (Fourth ed.). Springer. p. 12. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [9781846286032](https://en.wikipedia.org/wiki/Special:BookSources/9781846286032).
3. [↑](http://en.wikipedia.org/wiki/Calgary_Corpus#cite_ref-3) ["The Canterbury Corpus"](https://corpus.canterbury.ac.nz/descriptions/#calgary). *corpus.canterbury.ac.nz*.
4. [↑](http://en.wikipedia.org/wiki/Calgary_Corpus#cite_ref-4) ["UC Learning Center"](http://uclc.info/calgary_corpus_compression_test.htm). 6 January 2023.
5. [↑](http://en.wikipedia.org/wiki/Calgary_Corpus#cite_ref-5) ["Data Compression Explained"](http://mattmahoney.net/dc/dce.html#Section_214). *mattmahoney.net*.
6. [↑](http://en.wikipedia.org/wiki/Calgary_Corpus#cite_ref-6) ["The Compression/SHA-1 Challenge"](http://mailcom.com/challenge/). *mailcom.com*.
7. [↑](http://en.wikipedia.org/wiki/Calgary_Corpus#cite_ref-7) ["Calgary Compression Challenge"](https://mattmahoney.net/dc/calgary.html). *mattmahoney.net*. Retrieved 2026-12-20.

## External links

\[
[edit](http://en.wikipedia.org/w/index.php?title=Calgary_corpus&action=edit&section=6)\]
