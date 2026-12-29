---
source_url: http://en.wikipedia.org/wiki/SHA_hash_functions
ingested: 2026-12-28
kind: web-capture
title: "Secure Hash Algorithms"
sha256: 25c347bbba5e7e1ede8f1c13987a4450a9771fd1c72a7f86ca14748aa9ca4ce6
---
# Secure Hash Algorithms

[SHA hash functions](http://en.wikipedia.org/w/index.php?title=SHA_hash_functions&redirect=no))

The **Secure Hash Algorithms** are a family of [cryptographic hash functions](https://en.wikipedia.org/wiki/Cryptographic_hash_function) published by the [National Institute of Standards and Technology](https://en.wikipedia.org/wiki/National_Institute_of_Standards_and_Technology) (NIST) as a U.S. [Federal Information Processing Standard](https://en.wikipedia.org/wiki/Federal_Information_Processing_Standard) (FIPS), including:

- **[SHA-0](https://en.wikipedia.org/wiki/SHA-0)**: A [retronym](https://en.wikipedia.org/wiki/Retronym) applied to the original version of the 160-bit hash function published in 1993 under the name "SHA". It was withdrawn shortly after publication due to an undisclosed "significant flaw" and replaced by the slightly revised version SHA-1.
- **[SHA-1](https://en.wikipedia.org/wiki/SHA-1)**: A 160-bit hash function which resembles the earlier [MD5](https://en.wikipedia.org/wiki/MD5) algorithm. This was designed by the [National Security Agency](https://en.wikipedia.org/wiki/National_Security_Agency) (NSA) to be part of the [Digital Signature Algorithm](https://en.wikipedia.org/wiki/Digital_Signature_Algorithm). Cryptographic weaknesses were discovered in SHA-1, and the standard was no longer approved for most cryptographic uses after 2010.
- **[SHA-2](https://en.wikipedia.org/wiki/SHA-2)**: A family of two similar hash functions, with different block sizes, known as *SHA-256* and *SHA-512*. They differ in the word size; SHA-256 uses 32-bit words where SHA-512 uses 64-bit words. There are also truncated versions of each standard, known as *SHA-224*, *SHA-384*, *SHA-512/224* and *SHA-512/256*. These were also designed by the NSA.
- **[SHA-3](https://en.wikipedia.org/wiki/SHA-3)**: A hash function formerly called *[Keccak](https://en.wikipedia.org/wiki/SHA-3)*, chosen in 2012 after a public competition among non-NSA designers. It supports the same hash lengths as SHA-2, and its internal structure differs significantly from the rest of the SHA family.

The corresponding standards are [FIPS](https://en.wikipedia.org/wiki/Federal_Information_Processing_Standard) PUB 180 (original SHA), FIPS PUB 180-1 (SHA-1), FIPS PUB 180-2 (SHA-1, SHA-256, SHA-384, and SHA-512). NIST has updated Draft FIPS Publication 202, SHA-3 Standard separate from the Secure Hash Standard (SHS).

## Comparison of SHA functions

\[
[edit](http://en.wikipedia.org/w/index.php?title=Secure_Hash_Algorithms&action=edit&section=1)\]

In the table below, *internal state* means the "internal hash sum" after each compression of a data block.

| Comparison of SHA functions |  |  |  |  |  |  |  |  |  |  | 
|---|---|---|---|---|---|---|---|---|---|---|
| Algorithm and variant |  | Output size (bits) | Internal state size (bits) | Block size (bits) | Rounds | Operations | Security (bits) | Performance on [Skylake](<https://en.wikipedia.org/wiki/Skylake_(microarchitecture)>) (median [cpb](https://en.wikipedia.org/wiki/Cycles_per_byte))<sup>[\[1\]](http://en.wikipedia.org/wiki/SHA_hash_functions#cite_note-1)</sup> |  | First published | 
|---|---|---|---|---|---|---|---|---|---|---|
|  |  |  |  |  |  |  |  | Long messages | 8 bytes |  | 
| **[MD5](https://en.wikipedia.org/wiki/MD5)** (as reference) |  | 128 | 128 (4 × 32) | 512 | 4 (16 operations in each round) | And, Xor, Or, Rot, Add (mod 2 <sup>32</sup>) | ≤ 18 (collisions found) <sup>[\[2\]](http://en.wikipedia.org/wiki/SHA_hash_functions#cite_note-2)</sup> | 4.99 | 55.00 | 1992 | 
| **[SHA-0](https://en.wikipedia.org/wiki/SHA-0)** |  | 160 | 160 (5 × 32) | 512 | 80 | And, Xor, Or, Rot, Add (mod 2 <sup>32</sup>) | \< 34 (collisions found) | ≈ SHA-1 | ≈ SHA-1 | 1993 | 
| **[SHA-1](https://en.wikipedia.org/wiki/SHA-1)** |  |  |  |  |  |  | \< 63 (collisions found) <sup>[\[3\]](http://en.wikipedia.org/wiki/SHA_hash_functions#cite_note-3)</sup> | 3.47 | 52.00 | 1995 | 
| **[SHA-2](https://en.wikipedia.org/wiki/SHA-2)** | *SHA-224* *SHA-256* | 224 256 | 256 (8 × 32) | 512 | 64 | And, Xor, Or, Rot, Shr, Add (mod 2 <sup>32</sup>) | 112 128 | 7.62 7.63 | 84.50 85.25 | 2004 2001 | 
|  | *SHA-384* | 384 | 512 (8 × 64) | 1024 | 80 | And, Xor, Or, Rot, Shr, Add (mod 2 <sup>64</sup>) | 192 | 5.12 | 135.75 | 2001 | 
|  | *SHA-512* | 512 |  |  |  |  | 256 | 5.06 | 135.50 | 2001 | 
|  | *SHA-512/224* *SHA-512/256* | 224 256 |  |  |  |  | 112 128 | ≈ SHA-384 | ≈ SHA-384 | 2012 | 
| **[SHA-3](https://en.wikipedia.org/wiki/SHA-3)** | *SHA3-224* *SHA3-256* *SHA3-384* *SHA3-512* | 224 256 384 512 | 1600 (5 × 5 × 64) | 1152 1088 832 576 | 24 <sup>[\[4\]](http://en.wikipedia.org/wiki/SHA_hash_functions#cite_note-4)</sup> | And, Xor, Rot, Not | 112 128 192 256 | 8.12 8.59 11.06 15.88 | 154.25 155.50 164.00 164.00 | 2015 | 
|  | *SHAKE128* *SHAKE256* | *d* (arbitrary) *d* (arbitrary) |  | 1344 1088 |  |  | min( *d*/2, 128) min( *d*/2, 256) | 7.08 8.59 | 155.25 155.50 |  | 

## Validation

\[
[edit](http://en.wikipedia.org/w/index.php?title=Secure_Hash_Algorithms&action=edit&section=2)\]

All SHA-family  algorithms, as FIPS-approved security functions, are subject to official validation by the [CMVP](https://en.wikipedia.org/wiki/Cryptographic_Module_Validation_Program) (Cryptographic Module Validation Program), a joint program  run by the  American [National Institute of Standards and Technology](https://en.wikipedia.org/wiki/National_Institute_of_Standards_and_Technology) (NIST) and the Canadian [Communications Security Establishment](https://en.wikipedia.org/wiki/Communications_Security_Establishment) (CSE).

## References

\[
[edit](http://en.wikipedia.org/w/index.php?title=Secure_Hash_Algorithms&action=edit&section=3)\]

1. [↑](http://en.wikipedia.org/wiki/SHA_hash_functions#cite_ref-1) ["Measurements table"](http://bench.cr.yp.to/results-hash.html#amd64-skylake). *bench.cr.yp.to*.
2. [↑](http://en.wikipedia.org/wiki/SHA_hash_functions#cite_ref-2) Tao, Xie; Liu, Fanbao; Feng, Dengguo (2013). [*Fast Collision Attack on MD5*](https://eprint.iacr.org/2013/170.pdf) (PDF). *Cryptology ePrint Archive* (Technical report). [IACR](https://en.wikipedia.org/wiki/International_Association_for_Cryptologic_Research).
3. [↑](http://en.wikipedia.org/wiki/SHA_hash_functions#cite_ref-3) [Stevens, Marc](<https://en.wikipedia.org/wiki/Marc_Stevens_(cryptology)>); [Bursztein, Elie](https://en.wikipedia.org/wiki/Elie_Bursztein?action=edit&redlink=1); Karpman, Pierre; Albertini, Ange; Markov, Yarik. [*The first collision for full SHA-1*](https://web.archive.org/web/20260207153244/https://shattered.io/static/shattered.pdf) (PDF) (Technical report). [Google Research](https://en.wikipedia.org/wiki/Google). Archived from [the original](https://shattered.io/static/shattered.pdf) (PDF) on 7 February 2026.
   - Marc Stevens; Elie Bursztein; Pierre Karpman; Ange Albertini; Yarik Markov; Alex Petit Bianco; Clement Baisse (February 23, 2017). ["Announcing the first SHA1 collision"](https://security.googleblog.com/2017/02/announcing-first-sha1-collision.html). *Google Security Blog*.
4. [↑](http://en.wikipedia.org/wiki/SHA_hash_functions#cite_ref-4) ["The Keccak sponge function family"](http://keccak.noekeon.org/specs_summary.html). Retrieved 2016-01-27.
