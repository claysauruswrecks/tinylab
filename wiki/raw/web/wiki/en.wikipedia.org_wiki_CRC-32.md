---
source_url: http://en.wikipedia.org/wiki/CRC-32
ingested: 2026-12-28
kind: web-capture
title: "Computation of cyclic redundancy checks"
sha256: b0e3e701a73061cbc31b46341c9f39468c8a0396df9ae687176180294ba5766f
---
# Computation of cyclic redundancy checks

[CRC-32](http://en.wikipedia.org/w/index.php?title=CRC-32&redirect=no))


Computation of a [cyclic redundancy check](https://en.wikipedia.org/wiki/Cyclic_redundancy_check) is derived from the [mathematics](https://en.wikipedia.org/wiki/Mathematics) of [polynomial division, modulo two](https://en.wikipedia.org/wiki/Mathematics_of_cyclic_redundancy_checks). In practice, it resembles [long division](https://en.wikipedia.org/wiki/Long_division) of the [binary](https://en.wikipedia.org/wiki/Binary_code) message string, with a fixed number of zeroes appended, by the "generator polynomial" string except that [exclusive or](https://en.wikipedia.org/wiki/Exclusive_or) operations replace subtractions.  Division of this type is efficiently realised in hardware by a modified [shift register](https://en.wikipedia.org/wiki/Shift_register),<sup>[\[1\]](http://en.wikipedia.org/wiki/CRC-32#cite_note-1)</sup> and in software by a series of equivalent [algorithms](https://en.wikipedia.org/wiki/Algorithm), starting with simple code close to the mathematics and becoming faster (and arguably more [obfuscated](https://en.wikipedia.org/wiki/Obfuscated_code)<sup>[\[2\]](http://en.wikipedia.org/wiki/CRC-32#cite_note-williams96-2)</sup>) through [byte](https://en.wikipedia.org/wiki/Byte)-wise [parallelism](<https://en.wikipedia.org/wiki/Parallelism_(computing)>) and [space–time tradeoffs](https://en.wikipedia.org/wiki/Space–time_tradeoff).

Various CRC standards extend the polynomial division algorithm by specifying an initial shift register value, a final Exclusive-Or step and, most critically, a bit ordering ([endianness](https://en.wikipedia.org/wiki/Endianness)).  As a result, the code seen in practice deviates confusingly from "pure" division,<sup>[\[2\]](http://en.wikipedia.org/wiki/CRC-32#cite_note-williams96-2)</sup> and the register may shift left or right.

## Example

\[
[edit](http://en.wikipedia.org/w/index.php?title=Computation_of_cyclic_redundancy_checks&action=edit&section=1)\]

As an example of implementing polynomial division in hardware, suppose that we are trying to compute an 8-bit CRC of an 8-bit message made of the [ASCII](https://en.wikipedia.org/wiki/ASCII) character "W", which is binary 01010111<sub>2</sub>, decimal 87<sub>10</sub>, or [hexadecimal](https://en.wikipedia.org/wiki/Hexadecimal) 57<sub>16</sub>.  For illustration, we will use the CRC-8-ATM ([HEC](https://en.wikipedia.org/wiki/CRC-based_framing)) polynomial .  Writing the first bit transmitted (the coefficient of the highest power of x) on the left, this corresponds to the 9-bit string "100000111".

The byte value 57<sub>16</sub> can be transmitted in two different orders, depending on the bit ordering convention used.  Each one generates a different message polynomial .  Msbit-first, this is  = 01010111, while lsbit-first, it is  = 11101010.  These can then be multiplied by  to produce two 16-bit message polynomials .

Computing the remainder then consists of subtracting multiples of the generator polynomial .  This is just like decimal long division, but even simpler because the only possible multiples at each step are 0 and 1, and the subtractions [borrow](<https://en.wikipedia.org/wiki/Carry_(arithmetic)>) "from infinity" instead of reducing the upper digits. Because we do not care about the quotient, there is no need to record it.

| Most-significant bit first | Least-significant bit first | 
|---|---|
|  |  | 

|  | 0 | 1 | 0 | 1 | 0 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 
| − | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |  |  |  |  |  |  |  | 
| = | 0 | 1 | 0 | 1 | 0 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 
|  | − | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 1 |  |  |  |  |  |  | 
| = | 0 | 0 | 0 | 1 | 0 | 1 | 1 | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 
|  |  | − | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |  |  |  |  |  | 
| = | 0 | 0 | 0 | 1 | 0 | 1 | 1 | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 
|  |  |  | − | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 1 |  |  |  |  | 
| = | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 0 | 1 | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 
|  |  |  |  | − | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |  |  |  | 
| = | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 0 | 1 | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 
|  |  |  |  |  | − | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 1 |  |  | 
| = | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 0 | 1 | 0 | 1 | 1 | 0 | 0 | 
|  |  |  |  |  |  | − | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 1 |  | 
| = | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 
|  |  |  |  |  |  |  | − | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 
| = | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 

|  | 1 | 1 | 1 | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 
| − | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 1 |  |  |  |  |  |  |  | 
| = | 0 | 1 | 1 | 0 | 1 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 
|  | − | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 1 |  |  |  |  |  |  | 
| = | 0 | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 
|  |  | − | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 1 |  |  |  |  |  | 
| = | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 
|  |  |  | − | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |  |  |  |  | 
| = | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 
|  |  |  |  | − | 1 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 1 |  |  |  | 
| = | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 
|  |  |  |  |  | − | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |  |  | 
| = | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 
|  |  |  |  |  |  | − | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |  | 
| = | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 
|  |  |  |  |  |  |  | − | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 
| = | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 

Observe that after each subtraction, the bits are divided into three groups: at the beginning, a group which is all zero; at the end, a group which is unchanged from the original; and a blue shaded group in the middle which is "interesting". The "interesting" group is 8 bits long, matching the degree of the polynomial. Every step, the appropriate multiple of the polynomial is subtracted to make the zero group one bit longer, and the unchanged group becomes one bit shorter, until only the final remainder is left.

In the msbit-first example, the remainder polynomial is .  Converting to a hexadecimal number using the convention that the highest power of *x* is the msbit; this is A2<sub>16</sub>.  In the lsbit-first, the remainder is .  Converting to hexadecimal using the convention that the highest power of *x* is the lsbit, this is 19<sub>16</sub>.

## Implementation

\[
[edit](http://en.wikipedia.org/w/index.php?title=Computation_of_cyclic_redundancy_checks&action=edit&section=2)\]

Writing out the full message at each step, as done in the example above, is very tedious.  Efficient implementations
use an -bit [shift register](https://en.wikipedia.org/wiki/Shift_register) to hold only the interesting bits.  Multiplying the polynomial by  is equivalent to shifting the register by one place, as the coefficients do not change in value but only move up to the next term of the polynomial.

Here is a first draft of some [pseudocode](https://en.wikipedia.org/wiki/Pseudocode) for computing an *n*-bit CRC.  It uses a contrived [composite data type](https://en.wikipedia.org/wiki/Object_composition) for polynomials, where  is not an integer variable, but a *x*[constructor](<https://en.wikipedia.org/wiki/Constructor_(computer_science)>) generating a *Polynomial* [object](<https://en.wikipedia.org/wiki/Object_(computer_science)>) that can be added, multiplied and exponentiated.  To  two polynomials is to add them, modulo two; that is, to **xor**[exclusive OR](https://en.wikipedia.org/wiki/Exclusive_OR) the coefficients of each matching term from both polynomials.

| Code fragment 1: Simple polynomial division | 
|---|
| **function** crc(*bit array* bitString\[1..len\], *int* len) {     remainderPolynomial := **polynomialForm**(bitString\[1..n\]) *// First n bits of the message* *// A popular variant complements remainderPolynomial here; see [§ Preset to −1](http://en.wikipedia.org/wiki/CRC-32#Preset_to_−1) below* **for** i **from** 1 **to** len {         remainderPolynomial := remainderPolynomial \* *x* + bitString\[i+n\] \* *x*<sup>0</sup> *// Define bitString\[k\]=0 for k>len* **if** coefficient of *x*<sup>n</sup> of remainderPolynomial = 1 {             remainderPolynomial := remainderPolynomial **xor** generatorPolynomial         }     } *// A popular variant complements remainderPolynomial here; see [§ Post-invert](http://en.wikipedia.org/wiki/CRC-32#Post-invert) below* **return** remainderPolynomial } | 

Note that this example code avoids the need to specify a bit-ordering convention by not using bytes; the input `bitString` is already in the form of a [bit array](https://en.wikipedia.org/wiki/Bit_array), and the `remainderPolynomial` is manipulated in terms of polynomial operations; the multiplication by  could be a left or right shift, and the addition of `bitString[i+n]` is done to the  coefficient, which could be the right or left end of the register.

This code has two disadvantages.  First, it actually requires an *n*+1-bit register to hold the `remainderPolynomial` so that the  coefficient can be tested. More significantly, it requires the `bitString` to be padded with *n* zero bits.

The first problem can be solved by testing the  coefficient of the `remainderPolynomial` before it is multiplied by .

The second problem could be solved by doing the last *n* iterations differently, but there is a more subtle optimization which is used universally, in both hardware and software implementations.

Because the XOR operation used to subtract the generator polynomial from the message is [commutative](https://en.wikipedia.org/wiki/Commutative) and [associative](https://en.wikipedia.org/wiki/Associative), it does not matter in what order the various inputs are combined into the `remainderPolynomial`.  And specifically, a given bit of the `bitString` does not need to be added to the `remainderPolynomial` until the very last instant when it is tested to determine whether to `xor` with the `generatorPolynomial`.

This eliminates the need to preload the `remainderPolynomial` with the first *n* bits of the message, as well:

| Code fragment 2: Polynomial division with deferred message XORing | 
|---|
| **function** crc(*bit array* bitString\[1..len\], *int* len) {     remainderPolynomial := 0 *// A popular variant complements remainderPolynomial here; see [§ Preset to −1](http://en.wikipedia.org/wiki/CRC-32#Preset_to_−1) below* **for** i **from** 1 **to** len {         remainderPolynomial := remainderPolynomial **xor** (bitstring\[i\] \* *x*<sup>n−1</sup>) **if** (coefficient of *x*<sup>n−1</sup> of remainderPolynomial) = 1 {             remainderPolynomial := (remainderPolynomial \* *x*) **xor** generatorPolynomial         } **else** {             remainderPolynomial := (remainderPolynomial \* *x*)         }     } *// A popular variant complements remainderPolynomial here; see [§ Post-invert](http://en.wikipedia.org/wiki/CRC-32#Post-invert) below* **return** remainderPolynomial } | 

This is the standard bit-at-a-time hardware CRC implementation, and is well worthy of study; once one understands why this computes exactly the same result as the first version, the remaining optimizations are quite straightforward.  If `remainderPolynomial` is only *n* bits long, then the  coefficients of it and of `generatorPolynomial` are simply discarded.  This is why CRC polynomials written in binary usually omit the leading coefficient.

In software, it is convenient to note that while one *may* delay the `xor` of each bit until the very last moment, it is also possible to do it earlier.  It is usually convenient to perform the `xor` a [byte](https://en.wikipedia.org/wiki/Byte) at a time, even in a bit-at-a-time implementation.  Here, we take the input in 8-bit bytes:

| Code fragment 3: Polynomial division with bytewise message XORing | 
|---|
| **function** crc(*byte array* string\[1..len\], *int* len) {     remainderPolynomial := 0 *// A popular variant complements remainderPolynomial here; see [§ Preset to −1](http://en.wikipedia.org/wiki/CRC-32#Preset_to_−1) below* **for** i **from** 1 **to** len {         remainderPolynomial := remainderPolynomial **xor polynomialForm**(string\[i\]) \* x<sup>n−8</sup> **for** j **from** 1 **to** 8 { *// Assuming 8 bits per byte* **if** coefficient of *x*<sup>n−1</sup> of remainderPolynomial = 1 {                 remainderPolynomial := (remainderPolynomial \* *x*) **xor** generatorPolynomial             } **else** {                 remainderPolynomial := (remainderPolynomial \* *x*)             }         }     } *// A popular variant complements remainderPolynomial here; see [§ Post-invert](http://en.wikipedia.org/wiki/CRC-32#Post-invert) below* **return** remainderPolynomial } | 

This is usually the most compact software implementation, used in [microcontrollers](https://en.wikipedia.org/wiki/Microcontrollers) when space is at a premium over speed.

## Bit ordering (endianness)

\[
[edit](http://en.wikipedia.org/w/index.php?title=Computation_of_cyclic_redundancy_checks&action=edit&section=3)\]

When implemented in [bit serial](https://en.wikipedia.org/wiki/Bit-serial_architecture) [hardware](<https://en.wikipedia.org/wiki/Hardware_(computer)>), the generator polynomial uniquely describes the bit assignment; the first bit transmitted is always the coefficient of the highest power of , and the last  bits transmitted are the CRC remainder , starting with the coefficient of  and ending with the coefficient of , a.k.a. the coefficient of 1.

However, when bits are processed a [byte](https://en.wikipedia.org/wiki/Byte) at a time, such as when using [parallel transmission](https://en.wikipedia.org/wiki/Parallel_transmission), byte framing as in [8B/10B encoding](https://en.wikipedia.org/wiki/8B/10B_encoding) or [RS-232](https://en.wikipedia.org/wiki/RS-232)-style [asynchronous serial communication](https://en.wikipedia.org/wiki/Asynchronous_serial_communication), or when implementing a CRC in [software](https://en.wikipedia.org/wiki/Software), it is necessary to specify the bit ordering (endianness) of the data; which bit in each byte is considered "first" and will be the coefficient of the higher power of .

If the data is destined for [serial communication](https://en.wikipedia.org/wiki/Serial_communication), it is best to use the bit ordering the data will ultimately be sent in.  This is because a CRC's ability to detect [burst errors](https://en.wikipedia.org/wiki/Burst_error) is based on proximity in the message polynomial ; if adjacent polynomial terms are not transmitted sequentially, a physical error burst of one length may be seen as a longer burst due to the rearrangement of bits.

For example, both [IEEE 802](https://en.wikipedia.org/wiki/IEEE_802) ([ethernet](https://en.wikipedia.org/wiki/Ethernet)) and [RS-232](https://en.wikipedia.org/wiki/RS-232) ([serial port](https://en.wikipedia.org/wiki/Serial_port)) standards specify least-significant bit first (little-endian) transmission, so a software CRC implementation to protect data sent across such a link should map the least significant bits in each byte to coefficients of the highest powers of .  On the other hand, [floppy disks](https://en.wikipedia.org/wiki/Floppy_disk) and most [hard drives](https://en.wikipedia.org/wiki/Hard_drive) write the most significant bit of each byte first.

The lsbit-first CRC is slightly simpler to implement in software, so is somewhat more commonly seen, but many programmers find the msbit-first bit ordering easier to follow.  Thus, for example, the [XMODEM](https://en.wikipedia.org/wiki/XMODEM)-CRC extension, an early use of CRCs in software, uses an msbit-first CRC.

So far, the pseudocode has avoided specifying the ordering of bits within bytes by describing shifts in the pseudocode as multiplications by  and writing explicit conversions from binary to polynomial form.  In practice, the CRC is held in a standard binary register using a particular bit-ordering convention.  In msbit-first form, the most significant binary bits will be sent first and so contain the higher-order polynomial coefficients, while in lsbit-first form, the least-significant binary bits contain the higher-order coefficients.  The above pseudocode can be written in both forms.  For concreteness, this uses the 16-bit  CRC-16-[CCITT](https://en.wikipedia.org/wiki/CCITT) polynomial :

|  |  | 

| Code fragment 4: Shift register based division, MSB first | 
|---|
| *// Most significant bit first (big-endian)* *// (x<sup>16</sup>)+x<sup>12</sup>+x<sup>5</sup>+1 = (1) 0001 0000 0010 0001 = 0x1021* **function** crc(*byte array* string\[1..len\], *int* len) {     rem := 0 *// A popular variant complements rem here* **for** i **from** 1 **to** len {         rem  := rem **xor** (string\[i\] **leftShift** (n-8)) *// n = 16 in this example* **for** j **from** 1 **to** 8 { *// Assuming 8 bits per byte* **if** rem **and** 0x8000 { *// Test x<sup>15</sup> coefficient* rem  := (rem **leftShift** 1) **xor** 0x1021             } **else** {                 rem  := rem **leftShift** 1             }             rem  := rem **and** 0xffff      // Trim remainder to 16 bits         }     } *// A popular variant complements rem here* **return** rem } | 

| Code fragment 5: Shift register based division, LSB first | 
|---|
| *// Least significant bit first (little-endian)* *// 1+x<sup>5</sup>+x<sup>12</sup>+(x<sup>16</sup>) = 1000 0100 0000 1000 (1) = 0x8408* **function** crc(*byte array* string\[1..len\], *int* len) {     rem  := 0 *// A popular variant complements rem here* **for** i **from** 1 **to** len {         rem  := rem **xor** string\[i\] **for** j **from** 1 **to** 8 { *// Assuming 8 bits per byte* **if** rem **and** 0x0001 { *// Test x<sup>15</sup> coefficient* rem  := (rem **rightShift** 1) **xor** 0x8408             } **else** {                 rem  := rem **rightShift** 1             }         }     } *// A popular variant complements rem here* **return** rem } | 

Note that the lsbit-first form avoids the need to shift `string[i]` before the `xor`.  In either case, be sure to transmit the bytes of the CRC in the order that matches your chosen bit-ordering convention.

## Multi-bit computation using lookup tables

\[
[edit](http://en.wikipedia.org/w/index.php?title=Computation_of_cyclic_redundancy_checks&action=edit&section=4)\]

Faster software implementations process more than one bit of dividend per iteration using [lookup tables](https://en.wikipedia.org/wiki/Lookup_table), indexed by highest order coefficients of `rem`, to [memoize](https://en.wikipedia.org/wiki/Memoize) the per-bit division steps.

### Sarwate algorithm (single lookup table)

\[
[edit](http://en.wikipedia.org/w/index.php?title=Computation_of_cyclic_redundancy_checks&action=edit&section=5)\]

The most common technique uses a 256-entry lookup table, to process 8 bits of input per iteration.<sup>[\[3\]](http://en.wikipedia.org/wiki/CRC-32#cite_note-3)</sup>  This replaces the body of the outer loop (over `i`) with:

| Code fragment 6: Cores of table based division | 
|---|
| // Msbit-first rem = (rem **leftShift** 8) **xor** big\_endian\_table\[string\[i\] **xor** ((leftmost 8 bits of rem) **rightShift** (n-8))\] // Lsbit-first rem = (rem **rightShift** 8) **xor** little\_endian\_table\[string\[i\] **xor** (rightmost 8 bits of rem)\] | 

Using a 256-entry table is usually most convenient, but other sizes can be used. In small microcontrollers, using a 16-entry table to process four bits at a time gives a useful speed improvement while keeping the table small. On computers with ample storage, a 65536-entry table can be used to process 16 bits at a time.

#### Generating the lookup table

\[
[edit](http://en.wikipedia.org/w/index.php?title=Computation_of_cyclic_redundancy_checks&action=edit&section=6)\]

The software to generate the lookup table is so small and fast that it is usually faster to compute them on program startup than to load precomputed tables from storage.  One popular technique is to use the bit-at-a-time code 256 times to generate the CRCs of the 256 possible 8-bit bytes.<sup>[\[4\]](http://en.wikipedia.org/wiki/CRC-32#cite_note-PNGspec-4)</sup>  However, this can be optimized significantly by taking advantage of the property that `table[i` .  Only the table entries corresponding to powers of two need to be computed directly.**xor** j\] == table\[i\] **xor** table\[j\]

In the following example code, `crc` holds the value of `table[i]`:

|  |  | 

| Code fragment 7: Byte-at-a-time CRC table generation, msbit-first | 
|---|
| big\_endian\_table\[0\] := 0 crc := 0x8000 // *Assuming a 16-bit polynomial* i := 1 **do** { **if** crc **and** 0x8000 {         crc := (crc **leftShift** 1) **xor** 0x1021 // *The CRC polynomial* } **else** {         crc := crc **leftShift** 1     }     // crc *is the value of* big\_endian\_table\[i\];     // *let* j *iterate over the already-initialized entries* **for** j **from** 0 **to** i−1 {         big\_endian\_table\[i + j\] := crc **xor** big\_endian\_table\[j\];     }     i := i **leftshift** 1 } **while** i \< 256 | 

| Code fragment 8: Byte-at-a-time CRC table generation, lsbit-first | 
|---|
| little\_endian\_table\[0\] := 0 crc := 1; i := 128 **do** { **if** crc **and** 1 {         crc := (crc **rightShift** 1) **xor** 0x8408 // *The CRC polynomial* } **else** {         crc := crc **rightShift** 1     }     // crc *is the value of* little\_endian\_table\[i\];     // *let* j *iterate over the already-initialized entries* **for** j **from** 0 **to** 255 **by** 2 × i {         little\_endian\_table\[i + j\] := crc **xor** little\_endian\_table\[j\];     }     i := i **rightshift** 1 } **while** i > 0 | 

In these code samples, the table index `i + j` is equivalent to `i` ; you may use whichever form is more convenient.**xor** j

#### CRC-32 example

\[
[edit](http://en.wikipedia.org/w/index.php?title=Computation_of_cyclic_redundancy_checks&action=edit&section=7)\]

One of the most commonly encountered CRC polynomials is known as **CRC-32**, used by (among others) [Ethernet](https://en.wikipedia.org/wiki/Ethernet), [FDDI](https://en.wikipedia.org/wiki/FDDI), [ZIP](<https://en.wikipedia.org/wiki/ZIP_(file_format)>) and other [archive formats](https://en.wikipedia.org/wiki/Archive_formats), and [PNG](https://en.wikipedia.org/wiki/Portable_Network_Graphics) [image format](https://en.wikipedia.org/wiki/Image_format).  Its polynomial can be written msbit-first as 0x04C11DB7, or lsbit-first as 0xEDB88320.

This is a practical example for the CRC-32 variant of CRC.[\[5\]](http://en.wikipedia.org/wiki/CRC-32#cite_note-5)

An alternate source is the W3C webpage on PNG, which includes an appendix with a short and simple table-driven implementation in C of CRC-32.<sup>[\[4\]](http://en.wikipedia.org/wiki/CRC-32#cite_note-PNGspec-4)</sup> You will note that the code corresponds to the lsbit-first byte-at-a-time algorithm presented here, and the table is generated using the bit-at-a-time code.

**Function** CRC32
   **Input:**
      data:  Bytes     **// Array of bytes
   Output:**
      crc32: UInt32    **// 32-bit unsigned CRC-32 value**

**// Initialize CRC-32 to starting value**
crc32 ← 0xFFFFFFFF

**for each** byte **in** data **do**
   nLookupIndex ← (crc32 xor byte) and 0xFF
   crc32 ← (crc32 shr 8) xor CRCTable\[nLookupIndex\]  **// CRCTable is an array of 256 32-bit constants**

**// Finalize the CRC-32 value by inverting all the bits**
crc32 ← crc32 xor 0xFFFFFFFF
**return** crc32

In C, the algorithm looks like:

```
#include <stdint.h> // uint32_t, uint8_t
#include <stddef.h> // size_t
static uint32_t CRCTable[256];
// Initialization by multiple threads is redundant, but safe.
static void CRC32_init(void)
{
	uint32_t crc32 = 1;
    // C guarantees CRCTable[0] = 0 already.
	for (unsigned int i = 128; i; i >>= 1) {
		crc32 = (crc32 >> 1) ^ (crc32 & 1 ? 0xedb88320 : 0);
		for (unsigned int j = 0; j < 256; j += 2*i)
        	CRCTable[i + j] = crc32 ^ CRCTable[j];
	}
}
uint32_t CRC32(const uint8_t data[], size_t data_length)
{
	uint32_t crc32 = 0xFFFFFFFFu;
	if (CRCTable[255] == 0)
		CRC32_init();
	
	for (size_t i = 0; i < data_length; i++) {
		crc32 ^= data[i];
		crc32 = (crc32 >> 8) ^ CRCTable[crc32 & 0xFF];
	}
	
	// Finalize the CRC-32 value by inverting all the bits
	crc32 ^= 0xFFFFFFFFu;
	return crc32;
}
```
### Byte-slicing using multiple tables

\[
[edit](http://en.wikipedia.org/w/index.php?title=Computation_of_cyclic_redundancy_checks&action=edit&section=8)\]

There exists a slice-by-*n* (typically slice-by-8 for CRC32) algorithm that usually doubles or triples the performance compared to the Sarwate algorithm. Instead of reading 8 bits at a time, the algorithm reads 8*n* bits at a time. Doing so maximizes performance on [superscalar](https://en.wikipedia.org/wiki/Superscalar) processors.[\[6\]](http://en.wikipedia.org/wiki/CRC-32#cite_note-6)[\[7\]](http://en.wikipedia.org/wiki/CRC-32#cite_note-7)[\[8\]](http://en.wikipedia.org/wiki/CRC-32#cite_note-8)[\[9\]](http://en.wikipedia.org/wiki/CRC-32#cite_note-9)

To understand the advantages, start with the slice-by-2 case.  We wish to compute a CRC two bytes (16 bits) at a time, but the standard table-based approach would require an inconveniently large 65536-entry table.  As mentioned in [§ Generating the lookup table](http://en.wikipedia.org/wiki/CRC-32#Generating_the_lookup_table), CRC tables have the property that `table[i` .  We can use this identity to replace the large table by two 256-entry tables: **xor** j\] = table\[i\] **xor** table\[j\]`table[i + 256 × j] = table_low[i]` .**xor** table\_high\[j\]

So the large table is not stored explicitly, but each iteration computes the CRC value that would be there by combining the values in two smaller tables.  That is, the 16-bit index is "sliced" into two 8-bit indexes.  At first glance, this seems pointless; why do two lookups in separate tables, when the standard byte-at-a-time algorithm would do two lookups in the *same* table?

The difference is [instruction-level parallelism](https://en.wikipedia.org/wiki/Instruction-level_parallelism).  In the standard algorithm, the index for each lookup depends on the value fetched in the previous one.  Thus, the second lookup cannot begin until the first lookup is complete.

When sliced tables are used, both lookups can begin at the same time. If the processor can perform two loads in parallel (2020s microprocessors can keep track of over 100 loads in progress), then this has the potential to double the speed of the inner loop.

This technique can obviously be extended to as many slices as the processor can benefit from.

When the slicing width *equals* the CRC size, there is a minor speedup.  In the part of the basic Sarwate algorithm where the previous CRC value is shifted by the size of the table lookup, the previous CRC value is shifted away entirely (what remains is all zero), so the XOR can be eliminated from the critical path.

The resultant slice-by-*n* inner loop consists of:

1. XOR the current CRC with the next *n* bytes of the message,
2. look up each byte of the resultant value in the *n* slice tables, then
3. XOR the *n* results to get the next CRC.

This still has the property that all of the loads in the second step must be completed before the next iteration can commence, resulting in regular pauses during which the processor's memory subsystem (in particular, the data cache) is unused.  However, when the slicing width *exceeds* the CRC size, a significant second speedup appears.

This is because a portion of the results of the first step *no longer depend* on any previous iteration.  When XORing a 32-bit CRC with 64 bits of message, half of the result is simply a copy of the message.  If coded carefully (to avoid creating a false [data dependency](https://en.wikipedia.org/wiki/Data_dependency)), half of the slice table loads can begin *before* the previous loop iteration has completed.  The result is enough work to keep the processor's memory subsystem *continuously* busy, which achieves maximum performance.  As mentioned, on post-2000 microprocessors, slice-by-8 is generally sufficient to reach this level.

There is no particular need for the slices to be 8 bits wide. For example, it would be entirely possible to compute a CRC 64 bits at a time using a slice-by-9 algorithm, using 9 128-entry lookup tables to handle 63 bits, and the 64th bit handled by the bit-at-a-time algorithm (which is effectively a 1-bit, 2-entry lookup table). This would almost halve the table size (going from 8×256 = 2048 entries to 9×128 = 1152) at the expense of one more data-dependent load per iteration.

## Multi-bit computation without lookup tables

\[
[edit](http://en.wikipedia.org/w/index.php?title=Computation_of_cyclic_redundancy_checks&action=edit&section=9)\]

Parallel update for a byte or a word at a time can also be done explicitly, without a table.<sup>[\[10\]](http://en.wikipedia.org/wiki/CRC-32#cite_note-10)</sup> For each bit an equation is solved after 8 bits have been shifted in.

Multiple reduction steps are normally expressed as a matrix operation.  One shift and reduction modulo a degree- generator polynomial  is equivalent to multiplication by the  [companion matrix](https://en.wikipedia.org/wiki/Companion_matrix) .   steps are written as the matrix .

This technique is normally used in high-speed hardware implementations, but is practical in software for small or sparse CRC polynomials.<sup>[\[11\]](http://en.wikipedia.org/wiki/CRC-32#cite_note-11)</sup>  For large, dense CRC polynomials, the code becomes impractically long.

### Examples for sparse polynomials

\[
[edit](http://en.wikipedia.org/w/index.php?title=Computation_of_cyclic_redundancy_checks&action=edit&section=10)\]

The following tables list the equations processing 8 bits at a time modulo some commonly used polynomials, using the following symbols:

| c <sub>i</sub> | CRC bit 7…0 (or 15…0) before update | 
| r <sub>i</sub> | CRC bit 7…0 (or 15…0) after update | 
| d <sub>i</sub> | input data bit 7…0 | 
| e <sub>i</sub> = d<sub>i</sub> + c<sub>i</sub> | e <sub>p</sub> = e<sub>7</sub> + e<sub>6</sub> + … + e<sub>1</sub> + e<sub>0</sub> *(parity bit)* | 
| s <sub>i</sub> = d<sub>i</sub> + c<sub>i+8</sub> | s <sub>p</sub> = s<sub>7</sub> + s<sub>6</sub> + … + s<sub>1</sub> + s<sub>0</sub> *(parity bit)* | 

| Bit-wise update equations for some CRC-8 polynomials after 8 bits have been shifted in |  |  | 
|---|---|---|
| Polynomial: | *x*(*x*<sup>7</sup> + *x*<sup>3</sup> + 1) *(left-shifted CRC-7-CCITT)* | *x*<sup>8</sup> + *x*<sup>5</sup> + *x*<sup>4</sup> + 1 *(CRC-8-Dallas/Maxim)* | 
|---|---|---|
| Coefficients: | 0x12 = (0x09 \<\< 1) *([msbit](https://en.wikipedia.org/wiki/Most_significant_bit)-first)* | 0x8c *([lsbit](https://en.wikipedia.org/wiki/Least_significant_bit)-first)* | 
| r<sub>0</sub> ← r<sub>1</sub> ← r<sub>2</sub> ← r<sub>3</sub> ← r<sub>4</sub> ← r<sub>5</sub> ← r<sub>6</sub> ← r<sub>7</sub> ← | 0 e<sub>0</sub> + e<sub>4</sub> + e<sub>7</sub> e<sub>1</sub> + e<sub>5</sub> e<sub>2</sub> + e<sub>6</sub> e<sub>3</sub> + e<sub>7</sub> + e<sub>0</sub> + e<sub>4</sub> + e<sub>7</sub> e<sub>4</sub> + e<sub>1</sub> + e<sub>5</sub> e<sub>5</sub> + e<sub>2</sub> + e<sub>6</sub> e<sub>6</sub> + e<sub>3</sub> + e<sub>7</sub> | e<sub>0</sub> + e<sub>4</sub> + e<sub>1</sub> + e<sub>0</sub> + e<sub>5</sub> + e<sub>2</sub> + e<sub>1</sub> e<sub>1</sub> + e<sub>5</sub> + e<sub>2</sub> + e<sub>1</sub> + e<sub>6</sub> + e<sub>3</sub> + e<sub>2</sub> + e<sub>0</sub> e<sub>2</sub> + e<sub>6</sub> + e<sub>3</sub> + e<sub>2</sub> + e<sub>0</sub> + e<sub>7</sub> + e<sub>4</sub> + e<sub>3</sub> + e<sub>1</sub> e<sub>3</sub> + e<sub>0</sub> + e<sub>7</sub> + e<sub>4</sub> + e<sub>3</sub> + e<sub>1</sub> e<sub>4</sub> + e<sub>1</sub> + e<sub>0</sub> e<sub>5</sub> + e<sub>2</sub> + e<sub>1</sub> e<sub>6</sub> + e<sub>3</sub> + e<sub>2</sub> + e<sub>0</sub> e<sub>7</sub> + e<sub>4</sub> + e<sub>3</sub> + e<sub>1</sub> | 
| C code fragments: | ```  uint8_t c, d, e, f, r;  …  e = c ^ d;  f = e ^ (e >> 4) ^ (e >> 7);  r =     (f << 1) ^ (f << 4);  ```  | ```  uint8_t c, d, e, f, r;  …  e = c ^ d;  f = e ^ (e << 3) ^ (e << 4) ^ (e << 6);  r = f ^ (f >> 4) ^ (f >> 5);  ```  | 

| Bit-wise update equations for some CRC-16 polynomials after 8 bits have been shifted in |  |  | 
|---|---|---|
| Polynomial: | *x*<sup>16</sup> + *x*<sup>12</sup> + *x*<sup>5</sup> + 1 *(CRC-16-CCITT)* |  | 
|---|---|---|
| Coefficients: | 0x1021 *(msbit-first)* | 0x8408 *(lsbit-first)* | 
| r<sub>0</sub> ← r<sub>1</sub> ← r<sub>2</sub> ← r<sub>3</sub> ← r<sub>4</sub> ← r<sub>5</sub> ← r<sub>6</sub> ← r<sub>7</sub> ← r<sub>8</sub> ← r<sub>9</sub> ← r<sub>10</sub> ← r<sub>11</sub> ← r<sub>12</sub> ← r<sub>13</sub> ← r<sub>14</sub> ← r<sub>15</sub> ← | s<sub>4</sub> + s<sub>0</sub> s<sub>5</sub> + s<sub>1</sub> s<sub>6</sub> + s<sub>2</sub> s<sub>7</sub> + s<sub>3</sub> s<sub>4</sub> s<sub>5</sub> + s<sub>4</sub> + s<sub>0</sub> s<sub>6</sub> + s<sub>5</sub> + s<sub>1</sub> s<sub>7</sub> + s<sub>6</sub> + s<sub>2</sub> c<sub>0</sub> + s<sub>7</sub> + s<sub>3</sub> c<sub>1</sub> + s<sub>4</sub> c<sub>2</sub> + s<sub>5</sub> c<sub>3</sub> + s<sub>6</sub> c<sub>4</sub> + s<sub>7</sub> + s<sub>4</sub> + s<sub>0</sub> c<sub>5</sub> + s<sub>5</sub> + s<sub>1</sub> c<sub>6</sub> + s<sub>6</sub> + s<sub>2</sub> c<sub>7</sub> + s<sub>7</sub> + s<sub>3</sub> | c<sub>8</sub> + e<sub>4</sub> + e<sub>0</sub> c<sub>9</sub> + e<sub>5</sub> + e<sub>1</sub> c<sub>10</sub> + e<sub>6</sub> + e<sub>2</sub> c<sub>11</sub> + e<sub>0</sub> + e<sub>7</sub> + e<sub>3</sub> c<sub>12</sub> + e<sub>1</sub> c<sub>13</sub> + e<sub>2</sub> c<sub>14</sub> + e<sub>3</sub> c<sub>15</sub> + e<sub>4</sub> + e<sub>0</sub> e<sub>0</sub> + e<sub>5</sub> + e<sub>1</sub> e<sub>1</sub> + e<sub>6</sub> + e<sub>2</sub> e<sub>2</sub> + e<sub>7</sub> + e<sub>3</sub> e<sub>3</sub> e<sub>4</sub> + e<sub>0</sub> e<sub>5</sub> + e<sub>1</sub> e<sub>6</sub> + e<sub>2</sub> e<sub>7</sub> + e<sub>3</sub> | 
| C code fragments: | ```  uint8_t  d, s, t;  uint16_t c, r;  …  s = d ^ (c >> 8);  t = s ^ (s >> 4);  r = (c << 8) ^       t       ^      (t << 5) ^      (t << 12);  ```  | ```  uint8_t  d, e, f;  uint16_t c, r;  …  e = c ^ d;  f = e ^ (e << 4);  r = (c >> 8) ^      (f << 8) ^      (f << 3) ^      (f >> 4);  ```  | 

| Polynomial: | *x*<sup>16</sup> + *x*<sup>15</sup> + *x*<sup>2</sup> + 1 *(CRC-16-ANSI)* |  | 
|---|---|---|
| Coefficients: | 0x8005 *(MSBF/normal)* | 0xa001 *(LSBF/reverse)* | 
| r<sub>0</sub> ← r<sub>1</sub> ← r<sub>2</sub> ← r<sub>3</sub> ← r<sub>4</sub> ← r<sub>5</sub> ← r<sub>6</sub> ← r<sub>7</sub> ← r<sub>8</sub> ← r<sub>9</sub> ← r<sub>10</sub> ← r<sub>11</sub> ← r<sub>12</sub> ← r<sub>13</sub> ← r<sub>14</sub> ← r<sub>15</sub> ← | s<sub>p</sub> s<sub>0</sub> + s<sub>p</sub> s<sub>1</sub> + s<sub>0</sub> s<sub>2</sub> + s<sub>1</sub> s<sub>3</sub> + s<sub>2</sub> s<sub>4</sub> + s<sub>3</sub> s<sub>5</sub> + s<sub>4</sub> s<sub>6</sub> + s<sub>5</sub> c<sub>0</sub> + s<sub>7</sub> + s<sub>6</sub> c<sub>1</sub> + s<sub>7</sub> c<sub>2</sub> c<sub>3</sub> c<sub>4</sub> c<sub>5</sub> c<sub>6</sub> c<sub>7</sub> + s<sub>p</sub> | c<sub>8</sub> + e<sub>p</sub> c<sub>9</sub> c<sub>10</sub> c<sub>11</sub> c<sub>12</sub> c<sub>13</sub> c<sub>14</sub> + e<sub>0</sub> c<sub>15</sub> + e<sub>1</sub> + e<sub>0</sub> e<sub>2</sub> + e<sub>1</sub> e<sub>3</sub> + e<sub>2</sub> e<sub>4</sub> + e<sub>3</sub> e<sub>5</sub> + e<sub>4</sub> e<sub>6</sub> + e<sub>5</sub> e<sub>7</sub> + e<sub>6</sub> e<sub>p</sub> + e<sub>7</sub> e<sub>p</sub> | 
| C code fragments: | ```  uint8_t  d, s, p;  uint16_t c, r, t;  …  s = d ^ (c >> 8);  p = s ^ (s >> 4);  p = p ^ (p >> 2);  p = p ^ (p >> 1);  p = p & 1;  t = p \| (s << 1);  r = (c << 8)  ^      (t << 15) ^       t        ^      (t << 1);  ```  | ```  uint8_t  d, e, p;  uint16_t c, r, f;  …  e = c ^ d;  p = e ^ (e >> 4);  p = p ^ (p >> 2);  p = p ^ (p >> 1);  p = p & 1;  f = e \| (p << 8);  r = (c >> 8) ^      (f << 6) ^      (f << 7) ^      (f >> 8);  ```  | 

### Two-step computation

\[
[edit](http://en.wikipedia.org/w/index.php?title=Computation_of_cyclic_redundancy_checks&action=edit&section=11)\]

For dense polynomials, such as the CRC-32 polynomial, computing the remainder a byte at a time produces equations where each bit depends on up to 8 bits of the previous iteration.  In byte-parallel hardware implementations this calls for either 8-input or cascaded XOR gates which have substantial [gate delay](https://en.wikipedia.org/wiki/Gate_delay).

To maximise computation speed, an *intermediate remainder* can be calculated by first computing the CRC of the message modulo a sparse polynomial which is a multiple of the CRC polynomial.  For CRC-32, the polynomial *x*<sup>123</sup> + *x*<sup>111</sup> + *x*<sup>92</sup> + *x*<sup>84</sup> + *x*<sup>64</sup> + *x*<sup>46</sup> + *x*<sup>23</sup> + 1 has the property that its terms (feedback taps) are at least 8 positions apart.  Thus, a 123-bit shift register can be advanced 8 bits per iteration using only two-input XOR gates, the fastest possible.  Finally the intermediate remainder can be reduced modulo the standard polynomial in a second slower shift register (once per CRC, rather than once per input byte) to yield the CRC-32 remainder.[\[12\]](http://en.wikipedia.org/wiki/CRC-32#cite_note-glaise-12)

If 3- or 4-input XOR gates are permitted, shorter intermediate polynomials of degree 71 or 53, respectively, can be used.

### State-space transformation

\[
[edit](http://en.wikipedia.org/w/index.php?title=Computation_of_cyclic_redundancy_checks&action=edit&section=12)\]

The preceding technique works, but requires a large intermediate shift register.  A more hardware-efficient technique which has been used for high-speed networking since c. 2000 is *state-space transformation*.  The inner loop of a -bit-at-a-time CRC engine is to repeatedly update the intermediate remainder  to reflect an -bit portion of the message  using:

The implementation challenge is that the [matrix multiplication](https://en.wikipedia.org/wiki/Matrix_multiplication) by  must be performed in  bit times.  In general, as  increases, the so does the complexity of this multiplication, resulting in a maximum speedup of about <sup>[\[13\]](http://en.wikipedia.org/wiki/CRC-32#cite_note-13)</sup>  To improve on this, first break this up the equation using [distributivity](https://en.wikipedia.org/wiki/Distributivity) into:

Then, we find an [invertible matrix](https://en.wikipedia.org/wiki/Invertible_matrix)  and perform a [change of basis](https://en.wikipedia.org/wiki/Change_of_basis), multipling the intermediate state by .  So the iteration becomes:

The final CRC is recovered as 
It's important to note that the input multiplication by  and the output multiplication by  are not time-critical, as they can be [pipelined](<https://en.wikipedia.org/wiki/Pipeline_(computing)>) to whatever depth is required to meet the performance target.  Only the central multiplication by  must be completed within  bit times.  It is possible to find a transformation matrix  which gives that the form of a companion matrix.  In other words, it can be implemented using the same (fast) 2-input XOR gates as the bit-at-a-time algorithm.[\[14\]](http://en.wikipedia.org/wiki/CRC-32#cite_note-14)<sup>[\[15\]](http://en.wikipedia.org/wiki/CRC-32#cite_note-Kennedy2009-15)</sup>  This allows an -bit parallel CRC to operate  times as fast as a 1-bit serial implementation.

There are many possible  transformation matrices with this property, so it is possible to choose one which also minimizes the complexity of the input and output matrices  and .[\[15\]](http://en.wikipedia.org/wiki/CRC-32#cite_note-Kennedy2009-15)

### Block-wise computation

\[
[edit](http://en.wikipedia.org/w/index.php?title=Computation_of_cyclic_redundancy_checks&action=edit&section=13)\]

Block-wise computation of the remainder can be performed in hardware for any CRC polynomial by factorizing the state space [transformation matrix](https://en.wikipedia.org/wiki/Transformation_matrix) needed to compute the remainder into two simpler [Toeplitz matrices](https://en.wikipedia.org/wiki/Toeplitz_matrices).[\[16\]](http://en.wikipedia.org/wiki/CRC-32#cite_note-16)

## One-pass checking

\[
[edit](http://en.wikipedia.org/w/index.php?title=Computation_of_cyclic_redundancy_checks&action=edit&section=14)\]

When appending a CRC to a message, it is possible to detach the transmitted CRC, recompute it, and verify the recomputed value against the transmitted one. However, a simpler technique is commonly used in hardware.

When the CRC is transmitted with the correct byte order (matching the chosen bit-ordering convention), a receiver can compute an overall CRC, over the message *and* the CRC, and if they are correct, the result will be zero.<sup>[\[17\]](http://en.wikipedia.org/wiki/CRC-32#cite_note-Kadatch2010-17)</sup>
This possibility is the reason that most network protocols which include a CRC do so *before* the ending [delimiter](https://en.wikipedia.org/wiki/Delimiter); it is not necessary to know whether the end of the packet is imminent to check the CRC.

In fact, a few protocols use the CRC *as* the message delimiter, a technique called [CRC-based framing](https://en.wikipedia.org/wiki/CRC-based_framing).  (This requires multiple frames to detect acquisition or loss of framing, so is limited to applications where the frames are a known length, and the frame contents are sufficiently random that valid CRCs in misaligned data are rare.)

## CRC variants

\[
[edit](http://en.wikipedia.org/w/index.php?title=Computation_of_cyclic_redundancy_checks&action=edit&section=15)\]

In practice, most standards specify presetting the register to all-ones and inverting the CRC before transmission. This has no effect on the ability of a CRC to detect changed bits, but gives it the ability to notice bits that are added to the message.

### Preset to −1

\[
[edit](http://en.wikipedia.org/w/index.php?title=Computation_of_cyclic_redundancy_checks&action=edit&section=16)\]

The basic mathematics of a CRC accepts (considers as correctly transmitted) messages which, when interpreted as a polynomial, are a multiple of the CRC polynomial. If some leading 0 bits are prepended to such a message, they will not change its interpretation as a polynomial. This is equivalent to the fact that 0001 and 1 are the same number.

But if the message being transmitted does care about leading 0 bits, the inability of the basic CRC algorithm to detect such a change is undesirable.  If it is possible that a transmission error could add such bits, a simple solution is to start with the `rem` shift register set to some non-zero value; for convenience, the all-ones value is typically used.  This is mathematically equivalent to complementing (binary NOT) the first *n* bits of the message, where *n* is the number of bits in the CRC register.

This does not affect CRC generation and checking in any way, as long as both generator and checker use the same initial value.  Any non-zero initial value will do, and a few standards specify unusual values,<sup>[\[18\]](http://en.wikipedia.org/wiki/CRC-32#cite_note-18)</sup> but the all-ones value (−1 in twos complement binary) is by far the most common.  Note that a one-pass CRC generate/check will still produce a result of zero when the message is correct, regardless of the preset value.

### Post-invert

\[
[edit](http://en.wikipedia.org/w/index.php?title=Computation_of_cyclic_redundancy_checks&action=edit&section=17)\]

The same sort of error can occur at the end of a message, albeit with a more limited set of messages.  Appending 0 bits to a message is equivalent to multiplying its polynomial by *x*, and if it was previously a multiple of the CRC polynomial, the result of that multiplication will be, as well.  This is equivalent to the fact that, since 726 is a multiple of 11, so is 7260.

A similar solution can be applied at the end of the message, inverting the CRC register before it is appended to the message. Again, any non-zero change will do; inverting all the bits (XORing with an all-ones pattern) is simply the most common.

This has an effect on one-pass CRC checking: instead of producing a result of zero when the message is correct, it produces a fixed non-zero result. (To be precise, the result is the CRC, with zero preset but with post-invert, of the inversion pattern.) Once this constant has been obtained (e.g. by performing a one-pass CRC generate/check on an arbitrary message), it can be used directly to verify the correctness of any other message checked using the same CRC algorithm.

## See also

\[
[edit](http://en.wikipedia.org/w/index.php?title=Computation_of_cyclic_redundancy_checks&action=edit&section=18)\]

General category

- [Error correction code](https://en.wikipedia.org/wiki/Error_correction_code)
- [List of hash functions](https://en.wikipedia.org/wiki/List_of_hash_functions)
- [Parity](<https://en.wikipedia.org/wiki/Parity_(telecommunication)>) is equivalent to a 1-bit CRC with polynomial *x*+1.

Non-CRC checksums

## References

\[
[edit](http://en.wikipedia.org/w/index.php?title=Computation_of_cyclic_redundancy_checks&action=edit&section=19)\]

1. [↑](http://en.wikipedia.org/wiki/CRC-32#cite_ref-1) Dubrova, Elena; Mansouri, Shohreh Sharif (May 2012). ["A BDD-Based Approach to Constructing LFSRS for Parallel CRC Encoding"](http://doi.ieeecomputersociety.org/10.1109/ISMVL.2012.20). *2012 IEEE 42nd International Symposium on Multiple-Valued Logic*. pp. 128–133. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/ISMVL.2012.20](https://doi.org/10.1109%2FISMVL.2012.20). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-7695-4673-5](https://en.wikipedia.org/wiki/Special:BookSources/978-0-7695-4673-5). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [27306826](https://api.semanticscholar.org/CorpusID:27306826).
2. [1](http://en.wikipedia.org/wiki/CRC-32#cite_ref-williams96_2-0) [2](http://en.wikipedia.org/wiki/CRC-32#cite_ref-williams96_2-1) Williams, Ross N. (1996-09-24). ["A Painless Guide to CRC Error Detection Algorithms V3.00"](https://web.archive.org/web/20060927004051/http://www.repairfaq.org/filipg/LINK/F_crc_v3.html). Archived from [the original](http://www.repairfaq.org/filipg/LINK/F_crc_v3.html) on 2006-09-27. Retrieved 2016-02-16.
3. [↑](http://en.wikipedia.org/wiki/CRC-32#cite_ref-3) Sarwate, Dilip V. (August 1998). ["Computation of Cyclic Redundancy Checks via Table Look-Up"](https://doi.org/10.1145%2F63030.63037). *[Communications of the ACM](https://en.wikipedia.org/wiki/Communications_of_the_ACM)*. **31** (8): 1008–1013. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/63030.63037](https://doi.org/10.1145%2F63030.63037). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [5363350](https://api.semanticscholar.org/CorpusID:5363350).
4. [1](http://en.wikipedia.org/wiki/CRC-32#cite_ref-PNGspec_4-0) [2](http://en.wikipedia.org/wiki/CRC-32#cite_ref-PNGspec_4-1) ["Portable Network Graphics (PNG) Specification (Second Edition): Annex D, Sample Cyclic Redundancy Code implementation"](https://www.w3.org/TR/PNG/#D-CRCAppendix). [W3C](https://en.wikipedia.org/wiki/W3C). 2003-11-10. Retrieved 2016-02-16.
5. [↑](http://en.wikipedia.org/wiki/CRC-32#cite_ref-5) ["\[MS-ABS\]: 32-Bit CRC Algorithm"](https://msdn.microsoft.com/en-us/library/dd905031.aspx). *msdn.microsoft.com*. [Archived](https://web.archive.org/web/20171107004846/https://msdn.microsoft.com/en-us/library/dd905031.aspx) from the original on 7 November 2017. Retrieved 4 November 2017.
6. [↑](http://en.wikipedia.org/wiki/CRC-32#cite_ref-6) Kounavis, M.E.; Berry, F.L. (2005). "A Systematic Approach to Building High Performance Software-Based CRC Generators". [*10th IEEE Symposium on Computers and Communications (ISCC'05)*](https://static.aminer.org/pdf/PDF/000/432/446/a_systematic_approach_to_building_high_performance_software_based_crc.pdf) (PDF). pp. 855–862. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/ISCC.2005.18](https://doi.org/10.1109%2FISCC.2005.18). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-7695-2373-0](https://en.wikipedia.org/wiki/Special:BookSources/0-7695-2373-0). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [10308354](https://api.semanticscholar.org/CorpusID:10308354).
7. [↑](http://en.wikipedia.org/wiki/CRC-32#cite_ref-7) Berry, Frank L.; Kounavis, Michael E. (November 2008). "Novel Table Lookup-Based Algorithms for High-Performance CRC Generation". *IEEE Transactions on Computers*. **57** (11): 1550–1560. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2008ITCmp..57.1550K](https://scixplorer.org/abs/2008ITCmp..57.1550K). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/TC.2008.85](https://doi.org/10.1109%2FTC.2008.85). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [206624854](https://api.semanticscholar.org/CorpusID:206624854).
8. [↑](http://en.wikipedia.org/wiki/CRC-32#cite_ref-8) [*High Octane CRC Generation with the Intel Slicing-by-8 Algorithm*](https://web.archive.org/web/20120722193753/http://download.intel.com/technology/comms/perfnet/download/slicing-by-8.pdf) (PDF) (Technical report). [Intel](https://en.wikipedia.org/wiki/Intel). Archived from [the original](http://download.intel.com:80/technology/comms/perfnet/download/slicing-by-8.pdf) (PDF) on 2012-07-22.
9. [↑](http://en.wikipedia.org/wiki/CRC-32#cite_ref-9) ["Brief tutorial on CRC computation"](https://www.kernel.org/doc/Documentation/crc32.txt). *The Linux Kernel Archives*.
10. [↑](http://en.wikipedia.org/wiki/CRC-32#cite_ref-10) Jon Buller (1996-03-15). ["Re: 8051 and CRC-CCITT"](https://groups.google.com/d/msg/comp.arch.embedded/fvQ7yM5F6ys/3xcgqF3Kqc4J). [Newsgroup](https://en.wikipedia.org/wiki/Usenet_newsgroup): [comp.arch.embedded](news:comp.arch.embedded). [Usenet:](<https://en.wikipedia.org/wiki/Usenet_(identifier)>) [31498ED0.7C0A@nortel.com](news:31498ED0.7C0A@nortel.com). Retrieved 2016-02-16.
11. [↑](http://en.wikipedia.org/wiki/CRC-32#cite_ref-11) AVR-LibC project (15 March 2024). ["AVR-LibC \<util/crc16.h>"](https://avrdudes.github.io/avr-libc/avr-libc-user-manual/crc16_8h_source.html).
12. [↑](http://en.wikipedia.org/wiki/CRC-32#cite_ref-glaise_12-0) Glaise, René J. (1997-01-20). ["A two-step computation of cyclic redundancy code CRC-32 for ATM networks"](https://web.archive.org/web/20090130044254/http://www.research.ibm.com/journal/rd/416/glaise.html). *[IBM Journal of Research and Development](https://en.wikipedia.org/wiki/IBM_Journal_of_Research_and_Development)*. **41** (6). [Armonk, NY](https://en.wikipedia.org/wiki/Armonk,_NY): [IBM](https://en.wikipedia.org/wiki/IBM): 705. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1147/rd.416.0705](https://doi.org/10.1147%2Frd.416.0705). Archived from [the original](http://www.research.ibm.com/journal/rd/416/glaise.html) on 2009-01-30. Retrieved 2016-02-16.
13. [↑](http://en.wikipedia.org/wiki/CRC-32#cite_ref-13) Pei, Tong-Bi; Zukowsk, Charles (April 1992). "High-speed Parallel CRC Circuits in VLSI". *IEEE Transactions on Communications*. **40** (4): 653–657. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[1992ITCom..40..653P](https://scixplorer.org/abs/1992ITCom..40..653P). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/26.141415](https://doi.org/10.1109%2F26.141415). While significant speedup can be achieved using parallel computation, simple multiplication by k is not quite achieved when *k* > 2. In fact, *k*/2 (or more precisely \[0.4*k*, 0.6*k*l) appears to be a reasonable model over a wide range of situations. With *k* = 8, we estimate that the prototype polynomial achieved a speedup of about 4.9.
14. [↑](http://en.wikipedia.org/wiki/CRC-32#cite_ref-14) Derby, Jeff H. (25–29 November 2001). *High-speed CRC computation using state-space transformations*. Global Telecommunications Conference. San Antonio, TX, USA. pp. 166–170. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/GLOCOM.2001.965100](https://doi.org/10.1109%2FGLOCOM.2001.965100).
15. [1](http://en.wikipedia.org/wiki/CRC-32#cite_ref-Kennedy2009_15-0) [2](http://en.wikipedia.org/wiki/CRC-32#cite_ref-Kennedy2009_15-1) Kennedy, Christopher; Reyhani-Masoleh, Arash (7 June 2009). *High-speed CRC computations using improved state-space transformations*. IEEE International Conference on Electro/Information Technology. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/EIT.2009.5189575](https://doi.org/10.1109%2FEIT.2009.5189575).
16. [↑](http://en.wikipedia.org/wiki/CRC-32#cite_ref-16) Das, Arindam (April 2023). "Block-wise computation of Cyclic Redundancy Code using factored Toeplitz matrices in lieu of Look-Up Table". *IEEE Transactions on Computers*. **72** (4): 1110–1121. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2023ITCmp..72.1110D](https://scixplorer.org/abs/2023ITCmp..72.1110D). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/TC.2022.3189574](https://doi.org/10.1109%2FTC.2022.3189574). [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [0018-9340](https://search.worldcat.org/issn/0018-9340). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [250472783](https://api.semanticscholar.org/CorpusID:250472783).
17. [↑](http://en.wikipedia.org/wiki/CRC-32#cite_ref-Kadatch2010_17-0) Kadatch, Andrew; Jenkins, Bob (3 September 2010). [*Everything we know about CRC but afraid to forget*](https://github.com/rurban/crcutil/raw/master/doc/crc.pdf#page=4) (PDF) (Technical report). p. 4. The fact that the CRC of a message followed by its CRC is a constant value which does not depend on the message... is well known and has been widely used in the telecommunication industry for long time.  A good source for even more
18. [↑](http://en.wikipedia.org/wiki/CRC-32#cite_ref-18) E.g. low-frequency RFID [*TMS37157 data sheet - Passive Low Frequency Interface Device With EEPROM and 134.2 kHz Transponder Interface*](http://www.ti.com/lit/ds/symlink/tms37157.pdf) (PDF), [Texas Instruments](https://en.wikipedia.org/wiki/Texas_Instruments), November 2009, p. 39, retrieved 2016-02-16, The CRC Generator is initialized with the value 0x3791 as shown in Figure 50.

## External links

\[
[edit](http://en.wikipedia.org/w/index.php?title=Computation_of_cyclic_redundancy_checks&action=edit&section=20)\]

- JohnPaul Adamovsky. ["64 Bit Cyclic Redundant Code – XOR Long Division To Bytewise Table Lookup"](http://pages.pathcom.com/~vadco/crc.html).

- Andrew Kadarch, Bob Jenkins. ["Efficient (\~1 CPU cycle per byte) CRC implementation"](https://github.com/lizardfs/lizardfs/tree/master/external/crcutil-1.0). *[GitHub](https://en.wikipedia.org/wiki/GitHub)*.
