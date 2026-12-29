---
source_url: http://en.wikipedia.org/wiki/Run-length_encoding
ingested: 2026-12-28
kind: web-capture
title: "Run-length encoding"
sha256: e155693bb2d5f041b98dff0794af1789cc7ed89552928750dd87cfe70f4f07e4
---
# Run-length encoding


**Run-length encoding** (**RLE**) is a form of [lossless data compression](https://en.wikipedia.org/wiki/Lossless_data_compression) in which *runs* of data (consecutive occurrences of the same data value) are stored as a single occurrence of that data value and a count of its consecutive occurrences, rather than as the original run. For example, a sequence of "green green green green green" in an image built up from colored dots could be shortened to "green x 5".

Run-length encoding is most efficient on data that contains many such runs, for example, simple graphic images such as icons, line drawings, games, and animations. For files that do not have many runs, encoding them with RLE could increase the file size.

RLE may also refer to particular image formats that use the encoding. RLE is an early graphics file format supported by [CompuServe](https://en.wikipedia.org/wiki/CompuServe) for compressing black and white images, that was widely supplanted by their later [Graphics Interchange Format](https://en.wikipedia.org/wiki/Graphics_Interchange_Format) (GIF). It is also the name of a little-used image format in [Windows 3.x](https://en.wikipedia.org/wiki/Windows_3.x) that is saved with the file extension `rle`, consisting of a run-length encoded bitmap; it was used as the format for the Windows 3.x startup screen.

## History and applications

\[
[edit](http://en.wikipedia.org/w/index.php?title=Run-length_encoding&action=edit&section=1)\]

Run-length encoding (RLE) schemes were employed in the transmission of analog television signals as far back as 1967.<sup>[\[1\]](http://en.wikipedia.org/wiki/Run-length_encoding#cite_note-robinson-1)</sup> In 1983, run-length encoding was [patented](https://en.wikipedia.org/wiki/Patent) by [Hitachi](https://en.wikipedia.org/wiki/Hitachi).[\[2\]](http://en.wikipedia.org/wiki/Run-length_encoding#cite_note-2)[\[3\]](http://en.wikipedia.org/wiki/Run-length_encoding#cite_note-3)<sup>[\[4\]](http://en.wikipedia.org/wiki/Run-length_encoding#cite_note-4)</sup> RLE is particularly well suited to [palette](<https://en.wikipedia.org/wiki/Palette_(computing)>)-based bitmap images (which use relatively few colors) such as [computer icons](https://en.wikipedia.org/wiki/Computer_icons), and was a popular image compression method on early [online services](https://en.wikipedia.org/wiki/Online_service) such as [CompuServe](https://en.wikipedia.org/wiki/CompuServe) before the advent of more sophisticated formats such as [GIF](https://en.wikipedia.org/wiki/GIF).<sup>[\[5\]](http://en.wikipedia.org/wiki/Run-length_encoding#cite_note-transactor-5)</sup>  It does not work well on continuous-tone images (which use very many colors) such as photographs, although [JPEG](https://en.wikipedia.org/wiki/JPEG) uses it on the coefficients that remain after transforming and [quantizing](<https://en.wikipedia.org/wiki/Quantization_(image_processing)>) image blocks.

Common formats for run-length encoded data include [Truevision TGA](https://en.wikipedia.org/wiki/Truevision_TGA), [PackBits](https://en.wikipedia.org/wiki/PackBits) (by Apple, used in [MacPaint](https://en.wikipedia.org/wiki/MacPaint)), [PCX](https://en.wikipedia.org/wiki/PCX) and [ILBM](https://en.wikipedia.org/wiki/ILBM).  The [International Telecommunication Union](https://en.wikipedia.org/wiki/International_Telecommunication_Union) also describes a standard to encode run-length color for [fax](https://en.wikipedia.org/wiki/Fax) machines, known as T.45.<sup>[\[6\]](http://en.wikipedia.org/wiki/Run-length_encoding#cite_note-itu-6)</sup>  That fax color coding standard, which along with other techniques is incorporated into [Modified Huffman coding](https://en.wikipedia.org/wiki/Modified_Huffman_coding),<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup> is relatively efficient because most faxed documents are primarily white space, with occasional interruptions of black.

## Algorithm

\[
[edit](http://en.wikipedia.org/w/index.php?title=Run-length_encoding&action=edit&section=2)\]

RLE has a space complexity of , where n is the size of the input data.

### Encoding algorithm

\[
[edit](http://en.wikipedia.org/w/index.php?title=Run-length_encoding&action=edit&section=3)\]

Run-length encoding compresses data by reducing the physical size of a repeating string of characters. This process involves converting the input data into a compressed format by identifying and counting consecutive occurrences of each character. The steps are as follows:

1. Traverse the input data.
2. Count the number of consecutive repeating characters (run length).
3. Store the character and its run length.

#### Python implementation

\[
[edit](http://en.wikipedia.org/w/index.php?title=Run-length_encoding&action=edit&section=4)\]

```
from itertools import repeat, compress, groupby
def ilen(iterable):
    """
    Return the number of items in iterable.
    >>> ilen(x for x in range(1000000) if x % 3 == 0)
    333334
    """
    # using zip() to wrap the input with 1-tuples which compress() reads as true values.
    return sum(compress(repeat(1), zip(iterable)))
```
```
def rle_encode(iterable, *, length_first=True):
    """
    >>> "".join(rle_encode("AAAABBBCCDAA"))
    '4A3B2C1D2A'
    >>> "".join(rle_encode("AAAABBBCCDAA", length_first=False))
    'A4B3C2D1A2'
    """
    return (
        f"{ilen(g)}{k}" if length_first else f"{k}{ilen(g)}" # ilen(g): length of iterable g
        for k, g in groupby(iterable)
    )
```
### Decoding algorithm

\[
[edit](http://en.wikipedia.org/w/index.php?title=Run-length_encoding&action=edit&section=5)\]

The decoding process involves reconstructing the original data from the encoded format by repeating characters according to their counts. The steps are as follows:

1. Traverse the encoded data.
2. For each count-character pair, repeat the character count times.
3. Append these characters to the result string.

#### Python implementation

\[
[edit](http://en.wikipedia.org/w/index.php?title=Run-length_encoding&action=edit&section=6)\]

```
from itertools import chain, repeat, batched
```
```
def rle_decode(iterable, *, length_first=True):
    """
    >>> "".join(rle_decode("4A3B2C1D2A"))
    'AAAABBBCCDAA'
    >>> "".join(rle_decode("A4B3C2D1A2", length_first=False))
    'AAAABBBCCDAA'
    """
    return chain.from_iterable(
        repeat(b, int(a)) if length_first else repeat(a, int(b))
        for a, b in batched(iterable, 2)
    )
```
## Example

\[
[edit](http://en.wikipedia.org/w/index.php?title=Run-length_encoding&action=edit&section=7)\]

Consider a screen containing plain black text on a solid white background.  There will be many long runs of white [pixels](https://en.wikipedia.org/wiki/Pixel) in the blank space, and many short runs of black pixels within the text. A hypothetical [scan line](https://en.wikipedia.org/wiki/Scan_line), with B representing a black pixel and W representing white, might read as follows:

   `WWWWWWWWWWWWBWWWWWWWWWWWWBBBWWWWWWWWWWWWWWWWWWWWWWWWBWWWWWWWWWWWWWW` 

With a run-length encoding (RLE) data compression algorithm applied to the above hypothetical scan line, it can be rendered as follows:

   `12W1B12W3B24W1B14W` 

This can be interpreted as a sequence of twelve Ws, one B, twelve Ws, three Bs, etc., and represents the original 67 characters in only 18.  While the actual format used for the storage of images is generally binary rather than [ASCII](https://en.wikipedia.org/wiki/ASCII) characters like this, the principle remains the same.  Even binary data files can be compressed with this method; file format specifications often dictate repeated bytes in files as padding space.  However, newer compression methods such as [DEFLATE](https://en.wikipedia.org/wiki/DEFLATE) often use [LZ77](https://en.wikipedia.org/wiki/LZ77)-based algorithms, a generalization of run-length encoding that can take advantage of runs of strings of characters (such as `BWWBWWBWWBWW`).

Run-length encoding can be expressed in multiple ways to accommodate data properties as well as additional compression algorithms. For instance, one popular method encodes run lengths for runs of two or more characters only, using an "escape" symbol to identify runs, or using the character itself as the escape, so that any time a character appears twice it denotes a run. On the previous example, this would give the following:

  `WW12BWW12BB3WW24BWW14`

This would be interpreted as a run of twelve Ws, a B, a run of twelve Ws, a run of three Bs, etc. In data where runs are less frequent, this can significantly improve the compression rate.

One other matter is the application of additional compression algorithms.  Even with the runs extracted, the frequencies of different characters may be large, allowing for further compression; however, if the run lengths are written in the file in the locations where the runs occurred, the presence of these numbers interrupts the normal flow and makes it harder to compress.  To overcome this, some run-length encoders separate the data and escape symbols from the run lengths, so that the two can be handled independently.  For the example data, this would result in two outputs, the string "`WWBWWBBWWBWW`" and the numbers (`12,12,3,24,14`).

## Variants

\[
[edit](http://en.wikipedia.org/w/index.php?title=Run-length_encoding&action=edit&section=8)\]

- Sequential RLE: This method processes data one line at a time, scanning from left to right. It is commonly employed in image compression. Other variations of this technique include scanning the data vertically, diagonally, or in blocks.
- Lossy RLE: In this variation, some bits are intentionally discarded during compression (often by setting one or two significant bits of each pixel to 0). This leads to higher compression rates while minimally impacting the visual quality of the image.
- Adaptive RLE: Uses different encoding schemes depending on the length of runs to optimize compression ratios. For example, short runs might use a different encoding format than long runs.

## See also

\[
[edit](http://en.wikipedia.org/w/index.php?title=Run-length_encoding&action=edit&section=9)\]

- [Kolakoski sequence](https://en.wikipedia.org/wiki/Kolakoski_sequence)
- [Look-and-say sequence](https://en.wikipedia.org/wiki/Look-and-say_sequence)
- [Comparison of graphics file formats](https://en.wikipedia.org/wiki/Comparison_of_graphics_file_formats)
- [Golomb coding](https://en.wikipedia.org/wiki/Golomb_coding)
- [Burrows–Wheeler transform](https://en.wikipedia.org/wiki/Burrows–Wheeler_transform)
- [Recursive indexing](https://en.wikipedia.org/wiki/Recursive_indexing)
- [Run-length limited](https://en.wikipedia.org/wiki/Run-length_limited)
- [Bitmap index](https://en.wikipedia.org/wiki/Bitmap_index)
- [Forsyth–Edwards Notation](https://en.wikipedia.org/wiki/Forsyth–Edwards_Notation), which uses run-length-encoding for empty spaces in chess positions.
- [DEFLATE](https://en.wikipedia.org/wiki/DEFLATE)
- [Convolution](https://en.wikipedia.org/wiki/Convolution)
- [Huffman coding](https://en.wikipedia.org/wiki/Huffman_coding)
- [Arithmetic coding](https://en.wikipedia.org/wiki/Arithmetic_coding)

## References

\[
[edit](http://en.wikipedia.org/w/index.php?title=Run-length_encoding&action=edit&section=10)\]

1. [↑](http://en.wikipedia.org/wiki/Run-length_encoding#cite_ref-robinson_1-0) Robinson, A. H.; Cherry, C. (1967). "Results of a prototype television bandwidth compression scheme". *[Proceedings of the IEEE](https://en.wikipedia.org/wiki/Proceedings_of_the_IEEE)*. **55** (3). [IEEE](https://en.wikipedia.org/wiki/IEEE): 356–364. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/PROC.1967.5493](https://doi.org/10.1109%2FPROC.1967.5493).
2. [↑](http://en.wikipedia.org/wiki/Run-length_encoding#cite_ref-2) ["Run Length Encoding Patents"](http://www.ross.net/compression/patents_notes_from_ccfaq.html). Internet FAQ Consortium. 21 March 1996. Retrieved 14 July 2019.
3. [↑](http://en.wikipedia.org/wiki/Run-length_encoding#cite_ref-3) ["Method and system for data compression and restoration"](https://patents.google.com/patent/US4586027A). *[Google Patents](https://en.wikipedia.org/wiki/Google_Patents)*. 7 August 1984. Retrieved 14 July 2019.
4. [↑](http://en.wikipedia.org/wiki/Run-length_encoding#cite_ref-4) ["Data recording method"](https://patents.google.com/patent/JPH0828053B2/en). *[Google Patents](https://en.wikipedia.org/wiki/Google_Patents)*. 8 August 1983. Retrieved 14 July 2019.
5. [↑](http://en.wikipedia.org/wiki/Run-length_encoding#cite_ref-transactor_5-0) [Dunn, Christopher](<https://en.wikipedia.org/wiki/Christopher_Dunn_(computer_enthusiast)>) (1987). ["Smile! You're on RLE!"](http://csbruce.com/cbm/transactor/pdfs/trans_v7_i06.pdf) (PDF). *[The Transactor](https://en.wikipedia.org/wiki/The_Transactor)*. **7** (6). [Transactor Publishing](https://en.wikipedia.org/wiki/Transactor_Publishing): 16–18. Retrieved 2015-12-06.
6. [↑](http://en.wikipedia.org/wiki/Run-length_encoding#cite_ref-itu_6-0) [*Recommendation T.45 (02/00): Run-length colour encoding*](http://www.itu.int/rec/T-REC-T.45). [International Telecommunication Union](https://en.wikipedia.org/wiki/International_Telecommunication_Union). 2000. Retrieved 2015-12-06.
7. [1](http://en.wikipedia.org/wiki/Run-length_encoding#cite_ref-more-itertools_7-0) [2](http://en.wikipedia.org/wiki/Run-length_encoding#cite_ref-more-itertools_7-1) ["more-itertools 10.4.0 documentation"](https://more-itertools.readthedocs.io/en/stable/_modules/more_itertools/more.html#run_length). August 2024.

## External links

\[
[edit](http://en.wikipedia.org/w/index.php?title=Run-length_encoding&action=edit&section=11)\]

- [Run-length encoding implemented in different programming languages](http://rosettacode.org/wiki/Run-length_encoding) (on [Rosetta Code](https://en.wikipedia.org/wiki/Rosetta_Code))
- [Single Header Run-Length Encoding Library](https://gitlab.com/bztsrc/rle) smallest possible implementation (about 20 SLoC) in ANSI C. FOSS, compatible with [Truevision TGA](https://en.wikipedia.org/wiki/Truevision_TGA), supports 8, 16, 24 and 32 bit elements too.
