---
source_url: http://en.wikipedia.org/wiki/Rolling_hash
ingested: 2026-12-28
kind: web-capture
title: "Rolling hash"
sha256: 69342a2510debd1be4bfd5d4158a9e75b83bbfb050be267e2ecea1b02066ec1c
---
# Rolling hash

A **rolling hash** (also known as recursive hashing or rolling checksum) is a [hash function](https://en.wikipedia.org/wiki/Hash_function) where the input is hashed in a window that moves through the input.

A few hash functions allow a rolling hash to be computed very quickly—the new hash value is rapidly calculated given only the old hash value, the old value removed from the window, and the new value added to the window—similar to the way a [moving average](https://en.wikipedia.org/wiki/Moving_average) function can be computed much more quickly than other low-pass filters; and similar to the way a [Zobrist hash](https://en.wikipedia.org/wiki/Zobrist_hashing) can be [rapidly updated](https://en.wikipedia.org/wiki/Zobrist_hashing#Updating_the_hash_value) from the old hash value.

One of the main applications is the [Rabin–Karp string search algorithm](https://en.wikipedia.org/wiki/Rabin–Karp_string_search_algorithm),<sup>[\[1\]](http://en.wikipedia.org/wiki/Rolling_hash#cite_note-1)</sup> which uses the rolling hash described below. Another popular application is the [rsync](https://en.wikipedia.org/wiki/Rsync) program, which uses a checksum based on [Mark Adler](https://en.wikipedia.org/wiki/Mark_Adler)'s [adler-32](https://en.wikipedia.org/wiki/Adler-32) as its rolling hash. Low Bandwidth Network Filesystem (LBFS) uses a [Rabin fingerprint](https://en.wikipedia.org/wiki/Rabin_fingerprint) as its rolling hash. FastCDC (Fast Content-Defined Chunking) uses a compute-efficient Gear fingerprint as its rolling hash.

At best, rolling hash values are [pairwise independent](https://en.wikipedia.org/wiki/Pairwise_independent)<sup>[\[2\]](http://en.wikipedia.org/wiki/Rolling_hash#cite_note-lemirekaser-2)</sup> or strongly [universal](https://en.wikipedia.org/wiki/Universal_hashing). They cannot be [3-wise independent](https://en.wikipedia.org/wiki/K-independent_hashing), for example.

## Polynomial rolling hash

\[
[edit](http://en.wikipedia.org/w/index.php?title=Rolling_hash&action=edit&section=1)\]

The [Rabin–Karp string search algorithm](https://en.wikipedia.org/wiki/Rabin–Karp_string_search_algorithm) is often explained using a rolling hash function that only uses multiplications and additions:

  ,

where  is a constant, and  are the input characters (but this function is not a [Rabin fingerprint](https://en.wikipedia.org/wiki/Rabin_fingerprint), see below).

In order to avoid manipulating huge  values, all math is done [modulo](https://en.wikipedia.org/wiki/Modular_arithmetic) . The choice of  and  is critical to get good hashing; in particular, the modulus  is typically a [prime number](https://en.wikipedia.org/wiki/Prime_number).  See [linear congruential generator](https://en.wikipedia.org/wiki/Linear_congruential_generator) for more discussion.

Removing and adding characters simply involves adding or subtracting the first or last term. Shifting all characters by one position to the left requires multiplying the entire sum  by . Shifting all characters by one position to the right requires dividing the entire sum  by . Note that in modulo arithmetic,  can be chosen to have a [multiplicative inverse](https://en.wikipedia.org/wiki/Modular_multiplicative_inverse)  by which  can be multiplied to get the result of the division without actually performing a division.

## Rabin fingerprint

\[
[edit](http://en.wikipedia.org/w/index.php?title=Rolling_hash&action=edit&section=2)\]

The [Rabin fingerprint](https://en.wikipedia.org/wiki/Rabin_fingerprint) is another hash, which also interprets the input as a polynomial, but over the [Galois field](https://en.wikipedia.org/wiki/Finite_field) [GF(2)](<https://en.wikipedia.org/wiki/GF(2)>). Instead of seeing the input as a polynomial of bytes, it is seen as a polynomial of bits, and all arithmetic is done in GF(2) (similarly to [CRC-32](https://en.wikipedia.org/wiki/CRC-32)). The hash is the remainder after the division of that polynomial by an [irreducible polynomial](https://en.wikipedia.org/wiki/Irreducible_polynomial) over GF(2). It is possible to update a Rabin fingerprint using only the entering and the leaving byte, making it effectively a rolling hash.[\[3\]](http://en.wikipedia.org/wiki/Rolling_hash#cite_note-3)

Because it shares the same author as the Rabin–Karp string search algorithm, which is often explained with another, simpler rolling hash, and because this simpler rolling hash is also a polynomial, both rolling hashes are often mistaken for each other.[\[4\]](http://en.wikipedia.org/wiki/Rolling_hash#cite_note-4)

## Cyclic polynomial

\[
[edit](http://en.wikipedia.org/w/index.php?title=Rolling_hash&action=edit&section=3)\]

Hashing by cyclic polynomial<sup>[\[5\]](http://en.wikipedia.org/wiki/Rolling_hash#cite_note-Cohen97-5)</sup>—sometimes called Buzhash<sup>[\[6\]](http://en.wikipedia.org/wiki/Rolling_hash#cite_note-BUZ-6)</sup>—is also simple and it has the benefit of avoiding multiplications, using [circular shift](https://en.wikipedia.org/wiki/Circular_shift) instead. It is a form of [tabulation hashing](https://en.wikipedia.org/wiki/Tabulation_hashing): it presumes that there is some [substitution function](https://en.wikipedia.org/wiki/S-box)  from characters to integers in the interval , essentially a [lookup table](https://en.wikipedia.org/wiki/Lookup_table) (each of the 32 bit-positions of the values of *s* should be balanced, i.e. have as many 1s as there are 0s). Let the function  be [bitwise rotation](https://en.wikipedia.org/wiki/Bitwise_rotation). E.g., . Let  be the bitwise [exclusive or](https://en.wikipedia.org/wiki/Exclusive_or). Let  be the i-th byte in a stream, and  be the window size in use.

We precalculate  for removing the contribution of a byte that is out of the window:[\[5\]](http://en.wikipedia.org/wiki/Rolling_hash#cite_note-Cohen97-5)<sup>: Table III</sup> 

The hash values is defined as the following recurrence relation:[\[5\]](http://en.wikipedia.org/wiki/Rolling_hash#cite_note-Cohen97-5)<sup>: Table III</sup> 

All values of *H* are within the interval . This recurrence relation describes the way to compute the hash in a rolling fashion:[\[5\]](http://en.wikipedia.org/wiki/Rolling_hash#cite_note-Cohen97-5)<sup>: Table III</sup> 

- Hash is initialized at 0.
- When the window is being filled, adding a character involves left-rotating the old hash by one position and XORing the new .
- When the window is full, the same procedure is used to add a character, followed by removal of the contribution of the out-of-window character by XORing .

The value of *H* is neither formally uniform nor 2-universal, despite its empirical uniformity. However, it can be made formally uniform and pairwise independent if only a consecutive  bits are taken from the hash. In practice, this can be a bitwise AND (masking) operation: , where  is a bitwise AND and  is a left-shift.[\[2\]](http://en.wikipedia.org/wiki/Rolling_hash#cite_note-lemirekaser-2)

In addition, the authors of borg note that *w* should not be a multiple of 2 *L* if a *seed* is used to modify *s\[\]* by XORing each value with the seed.[\[7\]](http://en.wikipedia.org/wiki/Rolling_hash#cite_note-7)

## Gear hashing

\[
[edit](http://en.wikipedia.org/w/index.php?title=Rolling_hash&action=edit&section=4)\]

Gear chunking is another type of tabulation hashing. Let *s* be an unchanging table of 256 random unsigned 32-bit integers, *H* be the hash accumulator (unsigned integer, at least 32 bits), and *f* be the file represented as an array of bytes (8-bit integers, 1-based subscript). Let  be the left-shift operator. The recurrence relation is:[\[8\]](http://en.wikipedia.org/wiki/Rolling_hash#cite_note-Xia14-8)

Compared to the cyclic polynomial hash, the left-rotate operation is replaced by left-shift, which removes the need to remove the contribution of an out-of-window byte. Xor is also replaced by addition. Chunking is done based on the top bits of *H*. This type of chunking generates results comparable with the Rabin fingerprint in one-third of the time.<sup>[\[8\]](http://en.wikipedia.org/wiki/Rolling_hash#cite_note-Xia14-8)</sup> However, in practice the distribution of split-sizes were wider than Rabin, making deduplication results about 1% poorer for the typical cases and 6% poor for the worst case.[\[9\]](http://en.wikipedia.org/wiki/Rolling_hash#cite_note-XiaUSENIX20-9)

Using the bottom bits is also acceptable but reduces the effective sliding-window size. The largest effective size appears when the mask samples a number of non-consecutive bits from a relatively wide "span" of *H*.[\[9\]](http://en.wikipedia.org/wiki/Rolling_hash#cite_note-XiaUSENIX20-9)

## Content-based slicing using a rolling hash

\[
[edit](http://en.wikipedia.org/w/index.php?title=Rolling_hash&action=edit&section=5)\]

One of the interesting use cases of the rolling hash function is that it can create dynamic, content-based chunks of a stream or file. This is especially useful when it is required to send only the changed chunks of a large file over a network: a simple byte addition at the front of the file would normally cause all fixed size windows to become updated, while in reality, only the first "chunk" has been modified.[\[10\]](http://en.wikipedia.org/wiki/Rolling_hash#cite_note-restic_cdc-10)

A simple approach to making dynamic chunks is to calculate a rolling hash, and if the hash value matches an arbitrary pattern (e.g. all zeroes) in the lower *N* bits (with a probability of , given the hash has a uniform probability distribution) then it’s chosen to be a chunk boundary.  Each chunk will thus have an average size of  bytes. This approach ensures that unmodified data (more than a window size away from the changes) will have the same boundaries. Once the boundaries are known, the chunks need to be compared by [cryptographic hash](https://en.wikipedia.org/wiki/Cryptographic_hash) value to detect changes.[\[11\]](http://en.wikipedia.org/wiki/Rolling_hash#cite_note-Horvath12-11)

Such content-defined chunking (CDC) or content-based chunking (CBC) is often used for [data deduplication](https://en.wikipedia.org/wiki/Data_deduplication).[\[10\]](http://en.wikipedia.org/wiki/Rolling_hash#cite_note-restic_cdc-10)<sup>[\[12\]](http://en.wikipedia.org/wiki/Rolling_hash#cite_note-borg_dedup-12)</sup> The hash function used can be any rolling-hash algorithm. Some examples are:

- Chunking on the least-significant bits
- Rabin fingerprint, as used in the [backup software](https://en.wikipedia.org/wiki/Backup_software) [restic](https://en.wikipedia.org/wiki/Restic) (with blob size varying between 512KiB and 8MiB and 64-byte window).<sup>[\[10\]](http://en.wikipedia.org/wiki/Rolling_hash#cite_note-restic_cdc-10)</sup>
- Chunking on any consecutive bits
- Chunking on any collection of bits

Content-based chunking has the advantage that in *most* cases, local changes to a file only affects the chunk it is in and possibly the next chunk, but no other chunk. Different choices of algorithms and hashes offer different strengths of this guarantee.

### Content-based slicing using moving sum

\[
[edit](http://en.wikipedia.org/w/index.php?title=Rolling_hash&action=edit&section=6)\]

Several programs, including [gzip](https://en.wikipedia.org/wiki/Gzip) (with the `--rsyncable` option) and rsyncrypto, do content-based slicing based on this specific (unweighted) moving sum:[\[13\]](http://en.wikipedia.org/wiki/Rolling_hash#cite_note-rsyncrypto-13)

where

- is byte of the file,
- is a "hash value" consisting of the bottom 12 bits of the sum of 8196 consecutive bytes ending with byte .

Shifting the window by one byte simply involves adding the new character to the sum and subtracting the oldest character (no longer in the window) from the sum. Because of the properties of modulo arithmetic, the storage required is only 12 bits.

For every where , these programs cut the file between and .

### FastCDC

\[
[edit](http://en.wikipedia.org/w/index.php?title=Rolling_hash&action=edit&section=7)\]

FastCDC optimizes Gear-based CDC<sup>[\[8\]](http://en.wikipedia.org/wiki/Rolling_hash#cite_note-Xia14-8)</sup> mainly by adding a "kickstart" loop for bytes before the desired minimal size. By skipping the check for cutting, performance is improved while also adding a feature that allows for controlling the minimum size.<sup>[\[9\]](http://en.wikipedia.org/wiki/Rolling_hash#cite_note-XiaUSENIX20-9)</sup> The new scheme approximately doubles the speed over the olg Gear-based algorithm and is 10× as fast as the Rabin-based CDC approach.[\[16\]](http://en.wikipedia.org/wiki/Rolling_hash#cite_note-IEEE_Journals_&_Magazine_2020-16)

The basic version [pseudocode](https://en.wikipedia.org/wiki/Pseudocode) is provided as follows:

**algorithm** FastCDC
    **input:** data buffer *src*, 
           data length *n*, 
    **output:** cut point *i
    
    MinSize* ← 2KB     // split minimum chunk size is 2 KB
    *MaxSize* ← 64KB    // split maximum chunk size is 64 KB
    *Mask* ← *0x0000d93003530000* // 13 bits set -> desired average size is 2^13 bytes = 8 KB
    *fp* ← *0*        // uint64
    *i* ← *0*
    
    // buffer size is less than minimum chunk size
    **if** *n* ≤ *MinSize* **then
        return** *n*
    **if** *n* ≥ *MaxSize* **then**
        *n* ← *MaxSize*
    
    // Skip the first *MinSize* bytes, and kickstart the hash
    **while** *i* \< *MinSize* **do**
        *fp* ← (*fp* \<\< 1 ) + *Gear*\[*src*\[*i*\]\]
        *i* ← *i* + 1
     
    **while** *i* \< *n* **do**
        *fp* ← (*fp* \<\< 1 ) + *Gear*\[*src*\[*i*\]\]
        **if** !(*fp* & *Mask*) **then
            return** *i
        i* ← *i* + 1
   
    **return** *i*

Where the *Gear* array is equivalent to the *s* table above.

An advanced version uses two different masks derived from the above *Mask*, one with 15 set bits and the other with 11 set bits. The former is used when *i* \< 8 KB; afterwards the latter takes over. This tightens the chunk-size distribution around the desired average and improves deduplication.[\[9\]](http://en.wikipedia.org/wiki/Rolling_hash#cite_note-XiaUSENIX20-9)

## Computational complexity

\[
[edit](http://en.wikipedia.org/w/index.php?title=Rolling_hash&action=edit&section=8)\]

All rolling hash functions can be computed in [linear time](https://en.wikipedia.org/wiki/Linear_time) for the number of characters and updated in constant time when characters are shifted by one position.  In particular, computing the Rabin–Karp rolling hash of a string of length  requires  modular arithmetic operations, and hashing by cyclic polynomials requires  bitwise [exclusive ors](https://en.wikipedia.org/wiki/Exclusive_or) and [circular shifts](https://en.wikipedia.org/wiki/Circular_shift).[\[2\]](http://en.wikipedia.org/wiki/Rolling_hash#cite_note-lemirekaser-2)

## See also

\[
[edit](http://en.wikipedia.org/w/index.php?title=Rolling_hash&action=edit&section=9)\]

- [MinHash](https://en.wikipedia.org/wiki/MinHash) – Data mining technique
- [*w*-shingling](https://en.wikipedia.org/wiki/W-shingling)

## References

\[
[edit](http://en.wikipedia.org/w/index.php?title=Rolling_hash&action=edit&section=10)\]

1. [↑](http://en.wikipedia.org/wiki/Rolling_hash#cite_ref-1) Skiena, Steven S. (2009-04-05). [*The Algorithm Design Manual*](https://www.google.com/books/edition/The_Algorithm_Design_Manual/7XUSn0IKQEgC?hl=en&gbpv=1&pg=PA91&printsec=frontcover). Springer Science & Business Media. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-1-84800-070-4](https://en.wikipedia.org/wiki/Special:BookSources/978-1-84800-070-4).
2. [1](http://en.wikipedia.org/wiki/Rolling_hash#cite_ref-lemirekaser_2-0) [2](http://en.wikipedia.org/wiki/Rolling_hash#cite_ref-lemirekaser_2-1) [3](http://en.wikipedia.org/wiki/Rolling_hash#cite_ref-lemirekaser_2-2) Daniel Lemire, Owen Kaser: Recursive *n*-gram hashing is pairwise independent, at best, Computer Speech & Language 24 (4), pages 698–710, 2010. [arXiv:0705.4676](https://arxiv.org/abs/0705.4676).
3. [↑](http://en.wikipedia.org/wiki/Rolling_hash#cite_ref-3) Fingerprinting by Random Polynomials. Rabin, M. (1981)
4. [↑](http://en.wikipedia.org/wiki/Rolling_hash#cite_ref-4) ["References — restic 0.9.0 documentation"](https://restic.readthedocs.io/en/stable/100_references.html#backups-and-deduplication). *restic.readthedocs.io*. Retrieved 2018-05-24.
5. [1](http://en.wikipedia.org/wiki/Rolling_hash#cite_ref-Cohen97_5-0) [2](http://en.wikipedia.org/wiki/Rolling_hash#cite_ref-Cohen97_5-1) [3](http://en.wikipedia.org/wiki/Rolling_hash#cite_ref-Cohen97_5-2) [4](http://en.wikipedia.org/wiki/Rolling_hash#cite_ref-Cohen97_5-3) Cohen, Jonathan D. (July 1997). "Recursive hashing functions for n -grams". *ACM Transactions on Information Systems*. **15** (3): 291–320. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/256163.256168](https://doi.org/10.1145%2F256163.256168).
6. [↑](http://en.wikipedia.org/wiki/Rolling_hash#cite_ref-BUZ_6-0) [Uzgalis, Robert](https://en.wikipedia.org/wiki/Robert_Uzgalis) (1995). ["BUZ Hash"](http://www.serve.net/buz/Notes.1st.year/HTML/C6/rand.012.html).
7. [↑](http://en.wikipedia.org/wiki/Rolling_hash#cite_ref-7) ["docs: added some insights by "Voltara", fixes #903 · ThomasWaldmann/borg@ec93073"](https://github.com/ThomasWaldmann/borg/commit/ec930738bfba30ca9f305340699ccbcaebd3105d). *GitHub*.
8. [1](http://en.wikipedia.org/wiki/Rolling_hash#cite_ref-Xia14_8-0) [2](http://en.wikipedia.org/wiki/Rolling_hash#cite_ref-Xia14_8-1) [3](http://en.wikipedia.org/wiki/Rolling_hash#cite_ref-Xia14_8-2) [4](http://en.wikipedia.org/wiki/Rolling_hash#cite_ref-Xia14_8-3) Xia, Wen; Jiang, Hong; Feng, Dan; Tian, Lei; Fu, Min; Zhou, Yukun (September 2014). "Ddelta: A deduplication-inspired fast delta compression approach". *Performance Evaluation*. **79**: 258–272. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/j.peva.2014.07.016](https://doi.org/10.1016%2Fj.peva.2014.07.016).
9. [1](http://en.wikipedia.org/wiki/Rolling_hash#cite_ref-XiaUSENIX20_9-0) [2](http://en.wikipedia.org/wiki/Rolling_hash#cite_ref-XiaUSENIX20_9-1) [3](http://en.wikipedia.org/wiki/Rolling_hash#cite_ref-XiaUSENIX20_9-2) [4](http://en.wikipedia.org/wiki/Rolling_hash#cite_ref-XiaUSENIX20_9-3) Xia, Wen; Zhou, Yukun; Jiang, Hong; Feng, Dan; Hua, Yu; Hu, Yuchong; Liu, Qing; Zhang, Yucheng (2016). [*FastCDC: A Fast and Efficient Content-Defined Chunking Approach for Data Deduplication*](https://www.usenix.org/conference/atc16/technical-sessions/presentation/xia). 2016 USENIX Annual Technical Conference (ATC '16). Usenix Association. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [9781931971300](https://en.wikipedia.org/wiki/Special:BookSources/9781931971300). Retrieved 2020-07-24.
10. [1](http://en.wikipedia.org/wiki/Rolling_hash#cite_ref-restic_cdc_10-0) [2](http://en.wikipedia.org/wiki/Rolling_hash#cite_ref-restic_cdc_10-1) [3](http://en.wikipedia.org/wiki/Rolling_hash#cite_ref-restic_cdc_10-2) ["Foundation – Introducing Content Defined Chunking (CDC)"](https://restic.net/blog/2015-09-12/restic-foundation1-cdc/).
2015.
11. [1](http://en.wikipedia.org/wiki/Rolling_hash#cite_ref-Horvath12_11-0) [2](http://en.wikipedia.org/wiki/Rolling_hash#cite_ref-Horvath12_11-1) Horvath, Adam (October 24, 2012). ["Rabin Karp rolling hash - dynamic sized chunks based on hashed content"](http://blog.teamleadnet.com/2012/10/rabin-karp-rolling-hash-dynamic-sized.html).
12. [1](http://en.wikipedia.org/wiki/Rolling_hash#cite_ref-borg_dedup_12-0) [2](http://en.wikipedia.org/wiki/Rolling_hash#cite_ref-borg_dedup_12-1) [3](http://en.wikipedia.org/wiki/Rolling_hash#cite_ref-borg_dedup_12-2) ["Data structures and file formats — Borg - Deduplicating Archiver 1.1.5 documentation"](https://borgbackup.readthedocs.io/en/stable/internals/data-structures.html#chunker-details). *borgbackup.readthedocs.io*. Retrieved 2018-05-24.
13. [1](http://en.wikipedia.org/wiki/Rolling_hash#cite_ref-rsyncrypto_13-0) [2](http://en.wikipedia.org/wiki/Rolling_hash#cite_ref-rsyncrypto_13-1) ["Rsyncrypto Algorithm"](https://rsyncrypto.lingnu.com/index.php?title=Algorithm).
14. [↑](http://en.wikipedia.org/wiki/Rolling_hash#cite_ref-14) Waldmann, Thomas. ["borg docs: buzhash insights / discussion"](https://github.com/borgbackup/borg/commit/ec930738bfba30ca9f305340699ccbcaebd3105d). *[GitHub](https://en.wikipedia.org/wiki/GitHub)*.
15. [↑](http://en.wikipedia.org/wiki/Rolling_hash#cite_ref-leebintro_15-0) Leeb-du Toit, J. ["Intro to Content-Defined Chunking"](https://joshleeb.com/posts/content-defined-chunking.html). *joshleeb.com*.
16. [↑](http://en.wikipedia.org/wiki/Rolling_hash#cite_ref-IEEE_Journals_&_Magazine_2020_16-0) Xia, Wen; Zou, Xiangyu; Jiang, Hong; Zhou, Yukun; Liu, Chuanyi; Feng, Dan; Hua, Yu; Hu, Yuchong; Zhang, Yucheng (2020-06-16). "The Design of Fast Content-Defined Chunking for Data Deduplication Based Storage Systems". *IEEE Transactions on Parallel and Distributed Systems*. **31** (9): 2017–2031. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2020ITPDS..31.2017X](https://scixplorer.org/abs/2020ITPDS..31.2017X). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/TPDS.2020.2984632](https://doi.org/10.1109%2FTPDS.2020.2984632). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [215817722](https://api.semanticscholar.org/CorpusID:215817722).

## External links

\[
[edit](http://en.wikipedia.org/w/index.php?title=Rolling_hash&action=edit&section=11)\]
