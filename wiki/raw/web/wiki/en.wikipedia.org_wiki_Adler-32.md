---
source_url: http://en.wikipedia.org/wiki/Adler-32
ingested: 2026-12-28
kind: web-capture
title: "Adler-32"
sha256: 77dcd2ced308b88e13bcad7bb6223c77aa51a681f8eeffeaf101922a0de87aa7
---
# Adler-32

**Adler-32** is a [checksum](https://en.wikipedia.org/wiki/Checksum) [algorithm](https://en.wikipedia.org/wiki/Algorithm) written by [Mark Adler](https://en.wikipedia.org/wiki/Mark_Adler) in 1995,<sup>[\[1\]](http://en.wikipedia.org/wiki/Adler-32#cite_note-1)</sup> modifying [Fletcher's checksum](https://en.wikipedia.org/wiki/Fletcher's_checksum). Compared to a [cyclic redundancy check](https://en.wikipedia.org/wiki/Cyclic_redundancy_check) of the same length, it trades reliability for speed. Adler-32 is more reliable than [Fletcher-16](https://en.wikipedia.org/wiki/Fletcher-16), and slightly less reliable than [Fletcher-32](https://en.wikipedia.org/wiki/Fletcher-32).[\[2\]](http://en.wikipedia.org/wiki/Adler-32#cite_note-2)

## History

\[
[edit](http://en.wikipedia.org/w/index.php?title=Adler-32&action=edit&section=1)\]

The Adler-32 checksum is part of the widely used [zlib](https://en.wikipedia.org/wiki/Zlib) compression library, as both were developed by [Mark Adler](https://en.wikipedia.org/wiki/Mark_Adler). A "[rolling checksum](https://en.wikipedia.org/wiki/Rolling_checksum)" version of Adler-32 is used in the [rsync](https://en.wikipedia.org/wiki/Rsync) utility.

## Calculation

\[
[edit](http://en.wikipedia.org/w/index.php?title=Adler-32&action=edit&section=2)\]

An Adler-32 checksum is obtained by calculating two [16-bit](https://en.wikipedia.org/wiki/16-bit) checksums *A* and *B* and concatenating their bits into a 32-bit integer. *A* is the sum of all [bytes](https://en.wikipedia.org/wiki/Byte) in the stream plus one, and *B* is the sum of the individual values of *A* from each step.

At the beginning of an Adler-32 run, *A* is initialized to 1, *B* to 0. The sums are done [modulo](https://en.wikipedia.org/wiki/Modular_arithmetic) 65521 (the largest [prime number](https://en.wikipedia.org/wiki/Prime_number) smaller than 2<sup>16</sup>). The bytes are stored in network order ([big endian](https://en.wikipedia.org/wiki/Endianness)), *B* occupying the two most significant bytes.

The function may be expressed as

*A* = 1 + *D*<sub>1</sub> + *D*<sub>2</sub> + ... + *D*<sub>*n*</sub> (mod 65521)
*B* = (1 + *D*<sub>1</sub>) + (1 + *D*<sub>1</sub> + *D*<sub>2</sub>) + ... + (1 + *D*<sub>1</sub> + *D*<sub>2</sub> + ... + *D*<sub>*n*</sub>) (mod 65521)
  = *n*×*D*<sub>1</sub> + (*n*−1)×*D*<sub>2</sub> + (*n*−2)×*D*<sub>3</sub> + ... + *D*<sub>*n*</sub> + *n* (mod 65521)
*Adler-32*(*D*) = *B* × 65536 + *A*

where *D* is the string of bytes for which the checksum is to be calculated, and *n* is the length of *D*.

## Example

\[
[edit](http://en.wikipedia.org/w/index.php?title=Adler-32&action=edit&section=3)\]

The Adler-32 sum of the [ASCII](https://en.wikipedia.org/wiki/ASCII) string "`Wikipedia`" would be calculated as follows:

| Character | ASCII code |  | A |  |  |  | B |  |  |  |  | 
|---|---|---|---|---|---|---|---|---|---|---|---|
| (shown as base 10) |  |  |  |  |  |  |  |  |  |  |  | 
| W | 87 |  | 88 |  | 88 |  |  |  |  |  |  | 
| i | 105 |  | 193 |  | 281 |  |  |  |  |  |  | 
| k | 107 |  | 300 |  | 581 |  |  |  |  |  |  | 
| i | 105 |  | 405 |  | 986 |  |  |  |  |  |  | 
| p | 112 |  | 517 |  | 1503 |  |  |  |  |  |  | 
| e | 101 |  | 618 |  | 2121 |  |  |  |  |  |  | 
| d | 100 |  | 718 |  | 2839 |  |  |  |  |  |  | 
| i | 105 |  | 823 |  | 3662 |  |  |  |  |  |  | 
| a | 97 |  | 920 |  | 4582 |  |  |  |  |  |  | 

A =  920 =  0x398  (base 16)
B = 4582 = 0x11E6
Output = (0x11E6 \<\< 16) + 0x398 = 0x11E60398 = 300286872

The modulo operation had no effect in this example, since none of the values reached 65521.

## Comparison with the Fletcher checksum

\[
[edit](http://en.wikipedia.org/w/index.php?title=Adler-32&action=edit&section=4)\]

The first difference between the two algorithms is that Adler-32 sums are calculated modulo a prime number, whereas Fletcher sums are calculated modulo 2<sup>4</sup>−1, 2<sup>8</sup>−1, or 2<sup>16</sup>−1 (depending on the number of bits used), which are all [composite numbers](https://en.wikipedia.org/wiki/Composite_number). Using a prime number makes it possible for Adler-32 to catch differences in certain combinations of bytes that Fletcher is unable to detect.

The second difference, which has the largest effect on the speed of the algorithm, is that the Adler sums are computed over 8-bit [bytes](https://en.wikipedia.org/wiki/Byte) rather than 16-bit [words](<https://en.wikipedia.org/wiki/Word_(data_type)>), resulting in twice the number of loop iterations.  This results in the Adler-32 checksum taking between one-and-a-half to two times as long as Fletcher's checksum for 16-bit word aligned data. For byte-aligned data, Adler-32 is faster than a properly implemented Fletcher's checksum (e.g., one found in the [Hierarchical Data Format](https://en.wikipedia.org/wiki/Hierarchical_Data_Format)).<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>

## Example implementation

\[
[edit](http://en.wikipedia.org/w/index.php?title=Adler-32&action=edit&section=5)\]

In [C](<https://en.wikipedia.org/wiki/C_(programming_language)>), an inefficient but straightforward implementation is :

```
const uint32_t MOD_ADLER = 65521;
uint32_t adler32(unsigned char *data, const size_t len) 
/* 
    where data is the location of the data in physical memory and 
    len is the length of the data in bytes 
*/
{
    uint32_t a = 1, b = 0;
    size_t index;
    
    // Process each byte of the data in order
    for (index = 0; index < len; ++index)
    {
        a = (a + data[index]) % MOD_ADLER;
        b = (b + a) % MOD_ADLER;
    }
    
    return (b << 16) | a;
}
```
See the [zlib](https://en.wikipedia.org/wiki/Zlib) source code for a more efficient implementation that requires a fetch and two additions per byte, with the modulo operations deferred with two remainders computed every several thousand bytes, a technique first discovered for Fletcher checksums in 1988. `js-adler32` provides a similar optimization, with the addition of a trick that delays computing the "15" in 65536 - 65521 so that modulos become faster: it can be shown that `((a >> 16) * 15 + (a & 65535)) % 65521` is equivalent to the naive accumulation.[\[3\]](http://en.wikipedia.org/wiki/Adler-32#cite_note-3)

## Advantages and disadvantages

\[
[edit](http://en.wikipedia.org/w/index.php?title=Adler-32&action=edit&section=6)\]

- Like the standard [CRC-32](https://en.wikipedia.org/wiki/CRC-32), the Adler-32 checksum can be forged easily and is therefore unsafe for protecting against *intentional* modification.
- It's faster than CRC-32 on many platforms.<sup>[\[4\]](http://en.wikipedia.org/wiki/Adler-32#cite_note-4)</sup>
- Adler-32 has a weakness for short messages with a few hundred bytes, because the checksums for these messages have a poor coverage of the 32 available bits.

## Weakness

\[
[edit](http://en.wikipedia.org/w/index.php?title=Adler-32&action=edit&section=7)\]

Adler-32 is weak for short messages because the sum *A* does not wrap. The maximum sum of a 128-byte message is 32640, which is below the value 65521 used by the modulo operation, meaning that roughly half of the output space is unused, and the distribution within the used part is nonuniform. An extended explanation can be found in [RFC](<https://en.wikipedia.org/wiki/RFC_(identifier)>) [3309](https://www.rfc-editor.org/rfc/rfc3309), which mandates the use of [CRC-32C](https://en.wikipedia.org/wiki/CRC-32C) instead of Adler-32 for [SCTP](https://en.wikipedia.org/wiki/Stream_Control_Transmission_Protocol), the Stream Control Transmission Protocol.<sup>[\[5\]](http://en.wikipedia.org/wiki/Adler-32#cite_note-5)</sup> Adler-32 has also been shown to be weak for small incremental changes,<sup>[\[6\]](http://en.wikipedia.org/wiki/Adler-32#cite_note-6)</sup> and also weak for strings generated from a common prefix and consecutive numbers (like auto-generated label names by typical code generators).[\[7\]](http://en.wikipedia.org/wiki/Adler-32#cite_note-7)

## See also

\[
[edit](http://en.wikipedia.org/w/index.php?title=Adler-32&action=edit&section=8)\]

## Notes

\[
[edit](http://en.wikipedia.org/w/index.php?title=Adler-32&action=edit&section=9)\]

1. [↑](http://en.wikipedia.org/wiki/Adler-32#cite_ref-1) ["First appearance of Adler-32 (see ChangeLog and adler32.c)"](http://zlib.net/fossils/zlib-0.71.tar.gz).
2. [↑](http://en.wikipedia.org/wiki/Adler-32#cite_ref-2) ["Revisiting Fletcher and Adler Checksums"](http://www.zlib.net/maxino06_fletcher-adler.pdf) (PDF).
3. [↑](http://en.wikipedia.org/wiki/Adler-32#cite_ref-3) ["adler32.js"](https://github.com/SheetJS/js-adler32/blob/master/adler32.js). Sheet JS. 3 July 2019.
4. [↑](http://en.wikipedia.org/wiki/Adler-32#cite_ref-4) Theresa C. Maxino, Philip J. Koopman (January 2009). ["The Effectiveness of Checksums for Embedded Control Networks"](http://www.ece.cmu.edu/~koopman/pubs/maxino09_checksums.pdf) (PDF). *IEEE Transactions on Dependable and Secure Computing*.
5. [↑](http://en.wikipedia.org/wiki/Adler-32#cite_ref-5) [RFC](<https://en.wikipedia.org/wiki/RFC_(identifier)>) [3309](https://www.rfc-editor.org/rfc/rfc3309)
6. [↑](http://en.wikipedia.org/wiki/Adler-32#cite_ref-6) ["Cbloom rants: 08-21-10 - Adler32"](https://cbloomrants.blogspot.com/2010/08/08-21-10-adler32.html). 21 August 2010.
7. [↑](http://en.wikipedia.org/wiki/Adler-32#cite_ref-7) ["Hash functions: An empirical comparison - strchr.com"](https://www.strchr.com/hash_functions). *www.strchr.com*.

## External links

\[
[edit](http://en.wikipedia.org/w/index.php?title=Adler-32&action=edit&section=10)\]
