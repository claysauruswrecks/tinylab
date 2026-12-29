---
source_url: http://en.wikipedia.org/wiki/Arithmetic_coding#US_patents_on_arithmetic_coding
ingested: 2026-12-28
kind: web-capture
title: "Arithmetic coding"
sha256: 5518cbfa72e92da955b0db7ff99abe3ee5fde9b82651364b633ff5993b751292
---
# Arithmetic coding

**Arithmetic coding** (**AC**) is a form of [entropy coding](https://en.wikipedia.org/wiki/Entropy_coding) used in [lossless data compression](https://en.wikipedia.org/wiki/Lossless_data_compression). Normally, a [string of characters](<https://en.wikipedia.org/wiki/String_(computer_science)>) is represented using a fixed number of [bits](https://en.wikipedia.org/wiki/Bit) per character, as in the [ASCII](https://en.wikipedia.org/wiki/American_Standard_Code_for_Information_Interchange) code. When a string is converted to arithmetic encoding, frequently used characters will be stored with fewer bits and less-frequently occurring characters will be stored with more bits, resulting in fewer bits used in total. Arithmetic coding differs from other forms of entropy encoding, such as [Huffman coding](https://en.wikipedia.org/wiki/Huffman_coding), in that rather than separating the input into component symbols and replacing each with a code, arithmetic coding encodes the entire message into a single number, an [arbitrary-precision](https://en.wikipedia.org/wiki/Arbitrary-precision_arithmetic) fraction *q*, where 0.0 ≤ *q* \< 1.0.[\[1\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-Witten1987-1)

## Relationship to entropy

\[
[edit](http://en.wikipedia.org/w/index.php?title=Arithmetic_coding&action=edit&section=1)\]

Arithmetic coding achieves compression by subdividing the interval \[0, 1) into sub-intervals proportional to symbol probabilities. When symbol probabilities are unequal, more probable symbols receive larger sub-intervals, which require fewer bits to specify a point within. The theoretical limit on this compression is given by the [entropy](<https://en.wikipedia.org/wiki/Entropy_(information_theory)>) of the source, which Shannon's [source coding theorem](https://en.wikipedia.org/wiki/Source_coding_theorem) establishes as the minimum average number of bits per symbol that any lossless method can achieve.[\[2\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-Shannon1948-2)<sup>[\[3\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-CoverThomas-3)</sup> Arithmetic coding approaches this limit closely, especially for long messages.[\[1\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-Witten1987-1)[\[4\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-Rissanen1979-4)

When all symbols are equally likely, each sub-interval has the same size, and no symbol can be represented with fewer bits than any other. In this case the entropy reaches its maximum of  bits per symbol (where  is the alphabet size), and no compression is possible. For example, a stream of independent fair coin flips has entropy of exactly 1 bit per symbol – the full cost of storage – so arithmetic coding provides no benefit. Similarly, independent ternary symbols with equal probabilities have entropy of about 1.585 bits per symbol, the maximum for a three-symbol alphabet, and are likewise incompressible.[\[3\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-CoverThomas-3)[\[2\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-Shannon1948-2)

Compression becomes possible when probabilities are unequal, because the sub-intervals become unequal in size. For instance, a binary source with probabilities 0.9 and 0.1 has entropy of approximately 0.469 bits per symbol. The symbol with probability 0.9 receives 90% of each interval, so most encoding steps barely shrink the interval, and fewer bits are needed to identify the final value. This allows arithmetic coding to achieve a compression ratio of roughly 2.1:1.[\[3\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-CoverThomas-3)[\[1\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-Witten1987-1)

## Implementation details and examples

\[
[edit](http://en.wikipedia.org/w/index.php?title=Arithmetic_coding&action=edit&section=2)\]

| 1. | The letter frequencies are found. | 
|---|---|
| 2. | The interval \[0, 1) is partitioned in the ratio of the frequencies. | 
| 3–5. | The corresponding interval is iteratively partitioned for each letter in the message. | 
| 6. | Any value in the final interval is chosen to represent the message. | 
| 2\*–6\*. | The partitioning and value if the message were "KIWI" instead. | 

### Equal probabilities

\[
[edit](http://en.wikipedia.org/w/index.php?title=Arithmetic_coding&action=edit&section=3)\]

In the simplest case, the probability of each symbol occurring is equal. For example, consider a set of three symbols, A, B, and C, each equally likely to occur. Encoding the symbols one by one would require 2 bits per symbol, which is wasteful: one of the bit variations is never used. That is to say, symbols A, B and C might be encoded respectively as 00, 01 and 10, with 11 unused.[\[1\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-Witten1987-1)

A more efficient solution is to represent a sequence of these three symbols as a [rational number](https://en.wikipedia.org/wiki/Rational_number) in base 3 where each digit represents a symbol. For example, the sequence "ABBCAB" could become 0.011201<sub>3</sub>, in arithmetic coding as a value in the interval \[0, 1). The next step is to encode this [ternary](https://en.wikipedia.org/wiki/Ternary_numeral_system) number using a fixed-point binary number of sufficient precision to recover it, such as 0.0010110001<sub>2</sub> – this is only 10 bits; 2 bits are saved in comparison with naïve block encoding. This is feasible for long sequences because there are efficient, in-place algorithms for converting the base of arbitrarily precise numbers.[\[5\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-Rissanen1976-5)

To decode the value, knowing the original string had length 6, one can simply convert back to base 3, round to 6 digits, and recover the string.

### Defining a model

\[
[edit](http://en.wikipedia.org/w/index.php?title=Arithmetic_coding&action=edit&section=4)\]

In general, arithmetic coders can produce near-optimal output for any given set of symbols and probabilities. (The optimal value is −log<sub>2</sub>*P* bits for each symbol of probability *P*; see *[Source coding theorem](https://en.wikipedia.org/wiki/Source_coding_theorem)*.)<sup>[\[2\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-Shannon1948-2)</sup> Compression algorithms that use arithmetic coding start by determining a [model](<https://en.wikipedia.org/wiki/Model_(abstract)>) of the data – basically a prediction of what patterns will be found in the symbols of the message. The more accurate this prediction is, the closer to optimal the output will be.[\[1\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-Witten1987-1)

**Example**: a simple, static model for describing the output of a particular monitoring instrument over time might be:

- 60% chance of symbol NEUTRAL
- 20% chance of symbol POSITIVE
- 10% chance of symbol NEGATIVE
- 10% chance of symbol END-OF-DATA. *(The presence of this symbol means that the stream will be 'internally terminated', as is fairly common in data compression; when this symbol appears in the data stream, the decoder will know that the entire stream has been decoded.)*

Models can also handle alphabets other than the simple four-symbol set chosen for this example. More sophisticated models are also possible: *higher-order* modelling changes its estimation of the current probability of a symbol based on the symbols that precede it (the *context*), so that in a model for English text, for example, the percentage chance of "u" would be much higher when it follows a "Q" or a "q". Models can even be *[adaptive](https://en.wikipedia.org/wiki/Adaptive_coding)*, so that they continually change their prediction of the data based on what the stream actually contains. The decoder must have the same model as the encoder.[\[1\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-Witten1987-1)[\[6\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-Sayood2017-6)

### Encoding and decoding: overview

\[
[edit](http://en.wikipedia.org/w/index.php?title=Arithmetic_coding&action=edit&section=5)\]

In general, each step of the encoding process, except for the last, is the same; the encoder has basically just three pieces of data to consider:[\[1\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-Witten1987-1)

- The next symbol that needs to be encoded
- The current [interval](<https://en.wikipedia.org/wiki/Interval_(mathematics)>) (at the very start of the encoding process, the interval is set to \[0,1\], but that will change)
- The probabilities the model assigns to each of the various symbols that are possible at this stage (as mentioned earlier, higher-order or adaptive models mean that these probabilities are not necessarily the same in each step.)

The encoder divides the current interval into sub-intervals, each representing a fraction of the current interval proportional to the probability of that symbol in the current context. Whichever interval corresponds to the actual symbol that is next to be encoded becomes the interval used in the next step.[\[1\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-Witten1987-1)

**Example**: for the four-symbol model above:

- the interval for NEUTRAL would be \[0, 0.6)
- the interval for POSITIVE would be \[0.6, 0.8)
- the interval for NEGATIVE would be \[0.8, 0.9)
- the interval for END-OF-DATA would be \[0.9, 1).

When all symbols have been encoded, the resulting interval unambiguously identifies the sequence of symbols that produced it. Anyone who has the same final interval and model that is being used can reconstruct the symbol sequence that must have entered the encoder to result in that final interval.[\[1\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-Witten1987-1)

It is not necessary to transmit the final interval, however; it is only necessary to transmit *one fraction* that lies within that interval. In particular, it is only necessary to transmit enough digits (in whatever base) of the fraction so that all fractions that begin with those digits fall into the final interval; this will guarantee that the resulting code is a [prefix code](https://en.wikipedia.org/wiki/Prefix_code).[\[7\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-Howard1994-7)

### Encoding and decoding: example

\[
[edit](http://en.wikipedia.org/w/index.php?title=Arithmetic_coding&action=edit&section=6)\]

Consider the process for decoding a message encoded with the given four-symbol model. The message is encoded in the fraction 0.538 (using decimal for clarity, instead of binary; also assuming that there are only as many digits as needed to decode the message.)[\[1\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-Witten1987-1)

The process starts with the same interval used by the encoder: \[0,1), and using the same model, dividing it into the same four sub-intervals that the encoder must have. The fraction 0.538 falls into the sub-interval for NEUTRAL, \[0, 0.6); this indicates that the first symbol the encoder read must have been NEUTRAL, so this is the first symbol of the message.

Next divide the interval \[0, 0.6) into sub-intervals:

- the interval for NEUTRAL would be \[0, 0.36), *60% of \[0, 0.6)*.
- the interval for POSITIVE would be \[0.36, 0.48), *20% of \[0, 0.6)*.
- the interval for NEGATIVE would be \[0.48, 0.54), *10% of \[0, 0.6)*.
- the interval for END-OF-DATA would be \[0.54, 0.6), *10% of \[0, 0.6)*.

Since 0.538 is within the interval \[0.48, 0.54), the second symbol of the message must have been NEGATIVE.

Again divide our current interval into sub-intervals:

- the interval for NEUTRAL would be \[0.48, 0.516).
- the interval for POSITIVE would be \[0.516, 0.528).
- the interval for NEGATIVE would be \[0.528, 0.534).
- the interval for END-OF-DATA would be \[0.534, 0.540).

Now 0.538 falls within the interval of the END-OF-DATA symbol; therefore, this must be the next symbol. Since it is also the internal termination symbol, it means the decoding is complete. If the stream is not internally terminated, there needs to be some other way to indicate where the stream stops. Otherwise, the decoding process could continue forever, mistakenly reading more symbols from the fraction than were in fact encoded into it.[\[1\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-Witten1987-1)

### Sources of inefficiency

\[
[edit](http://en.wikipedia.org/w/index.php?title=Arithmetic_coding&action=edit&section=7)\]

The message 0.538 in the previous example could have been encoded by the equally short fractions 0.534, 0.535, 0.536, 0.537 or 0.539. This suggests that the use of decimal instead of binary introduced some inefficiency. This is correct; the information content of a three-digit decimal is  [bits](https://en.wikipedia.org/wiki/Bit); the same message could have been encoded in the binary fraction 0.10001001 (equivalent to 0.53515625 decimal) at a cost of only 8 bits.[\[7\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-Howard1994-7)

This 8 bit output is larger than the information content, or [entropy](https://en.wikipedia.org/wiki/Information_entropy), of the message, which is

But an integer number of bits must be used in the binary encoding, so an encoder for this message would use at least 8 bits, resulting in a message 8.4% larger than the entropy contents. This inefficiency of at most 1 bit results in relatively less overhead as the message size grows.[\[7\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-Howard1994-7)

Moreover, the claimed symbol probabilities were \[0.6, 0.2, 0.1, 0.1), but the actual frequencies in this example are \[0.33, 0, 0.33, 0.33). If the intervals are readjusted for these frequencies, the entropy of the message would be 4.755 bits and the same NEUTRAL NEGATIVE END-OF-DATA message could be encoded as intervals \[0, 1/3); \[1/9, 2/9); \[5/27, 6/27); and a binary interval of \[0.00101111011, 0.00111000111). This is also an example of how statistical coding methods like arithmetic encoding can produce an output message that is larger than the input message, especially if the probability model is off.[\[1\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-Witten1987-1)

## Adaptive arithmetic coding

\[
[edit](http://en.wikipedia.org/w/index.php?title=Arithmetic_coding&action=edit&section=8)\]

One advantage of arithmetic coding over other similar methods of data compression is the convenience of adaptation. *Adaptation* is the changing of the frequency (or probability) tables while processing the data. The decoded data matches the original data as long as the frequency table in decoding is replaced in the same way and in the same step as in encoding. The synchronization is, usually, based on a combination of symbols occurring during the encoding and decoding process.[\[1\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-Witten1987-1)[\[6\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-Sayood2017-6)

## Precision and renormalization

\[
[edit](http://en.wikipedia.org/w/index.php?title=Arithmetic_coding&action=edit&section=9)\]

The above explanations of arithmetic coding contain some simplification. In particular, they are written as if the encoder first calculated the fractions representing the endpoints of the interval in full, using infinite [precision](<https://en.wikipedia.org/wiki/Precision_(arithmetic)>), and only converted the fraction to its final form at the end of encoding. Rather than try to simulate infinite precision, most arithmetic coders instead operate at a fixed limit of precision which they know the decoder will be able to match, and round the calculated fractions to their nearest equivalents at that precision.<sup>[\[7\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-Howard1994-7)</sup> An example shows how this would work if the model called for the interval \[0,1) to be divided into thirds, and this was approximated with 8 bit precision. Note that since now the precision is known, so are the binary ranges we'll be able to use.

| Symbol | Probability | Interval reduced to eight-bit precision |  | Range | 
|---|---|---|---|---|
|  | (expressed as fraction) | (as fractions) | (in binary) | (in binary) | 
| A | 1/3 | \[0, 85/256) | \[0.00000000, 0.01010101) | 00000000 – 01010100 | 
| B | 1/3 | \[85/256, 171/256) | \[0.01010101, 0.10101011) | 01010101 – 10101010 | 
| C | 1/3 | \[171/256, 1) | \[0.10101011, 1.00000000) | 10101011 – 11111111 | 

A process called *renormalization* keeps the finite precision from becoming a limit on the total number of symbols that can be encoded. Whenever the range is reduced to the point where all values in the range share certain beginning digits, those digits are sent to the output. For however many digits of precision the computer *can* handle, it is now handling fewer than that, so the existing digits are shifted left, and at the right, new digits are added to expand the range as widely as possible. Note that this result occurs in two of the three cases from our previous example.[\[7\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-Howard1994-7)

| Symbol | Probability | Range | Digits that can be sent to output | Range after renormalization | 
|---|---|---|---|---|
| A | 1/3 | **0**0000000 – **0**1010100 | **0** | 0000000 **0** – 1010100**1** | 
| B | 1/3 | 01010101 – 10101010 | None | 01010101 – 10101010 | 
| C | 1/3 | **1**0101011 – **1**1111111 | **1** | 0101011 **0** – 1111111**1** | 

## Arithmetic coding as a generalized change of radix

\[
[edit](http://en.wikipedia.org/w/index.php?title=Arithmetic_coding&action=edit&section=10)\]

Recall that in the case where the symbols had equal probabilities, arithmetic coding could be implemented by a simple change of base, or radix. In general, arithmetic (and range) coding may be interpreted as a *generalized* change of [radix](https://en.wikipedia.org/wiki/Radix).<sup>[\[5\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-Rissanen1976-5)</sup> For example, we may look at any sequence of symbols:

as a number in a certain base presuming that the involved symbols form an ordered set and each symbol in the ordered set denotes a sequential integer A = 0, B = 1, C = 2, D = 3, and so on. This results in the following frequencies and cumulative frequencies:

| Symbol | Frequency of occurrence | Cumulative frequency | 
|---|---|---|
| A | 1 | 0 | 
| B | 2 | 1 | 
| D | 3 | 3 | 

The *cumulative frequency* for an item is the sum of all frequencies preceding the item. In other words, cumulative frequency is a running total of frequencies.

In a positional [numeral system](https://en.wikipedia.org/wiki/Numeral_system) the radix, or base, is numerically equal to a number of different symbols used to express the number. For example, in the decimal system the number of symbols is 10, namely 0, 1, 2, 3, 4, 5, 6, 7, 8, and 9. The radix is used to express any finite integer in a presumed multiplier in polynomial form. For example, the number 457 is actually 4×10<sup>2</sup> + 5×10<sup>1</sup> + 7×10<sup>0</sup>, where base 10 is presumed but not shown explicitly.

Initially, we will convert DABDDB into a base-6 numeral, because 6 is the length of the string. The string is first mapped into the digit string 301331, which then maps to an integer by the polynomial:

The result 23671 has a length of 15 bits, which is not very close to the theoretical limit (the [entropy](<https://en.wikipedia.org/wiki/Entropy_(information_theory)>) of the message), which is approximately 9 bits.[\[3\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-CoverThomas-3)

To encode a message with a length closer to the theoretical limit imposed by information theory we need to slightly generalize the classic formula for changing the radix. We will compute lower and upper bounds *L* and *U* and choose a number between them. For the computation of *L* we multiply each term in the above expression by the product of the frequencies of all previously occurred symbols:[\[5\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-Rissanen1976-5)

The difference between this polynomial and the polynomial above is that each term is multiplied by the product of the frequencies of all previously occurring symbols. More generally, *L* may be computed as:

where  are the cumulative frequencies and  are the frequencies of occurrences. Indexes denote the position of the symbol in a message. In the special case where all frequencies  are 1, this is the change-of-base formula.[\[5\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-Rissanen1976-5)

The upper bound *U* will be *L* plus the product of all frequencies; in this case *U* = *L* + (3 × 1 × 2 × 3 × 3 × 2) = 25002 + 108 = 25110. In general, *U* is given by:

Now we can choose any number from the interval \[*L*, *U*) to represent the message; one convenient choice is the value with the longest possible trail of zeroes, 25100, since it allows us to achieve compression by representing the result as 251×10<sup>2</sup>. The zeroes can also be truncated, giving 251, if the length of the message is stored separately. Longer messages will tend to have longer trails of zeroes.

To decode the integer 25100, the polynomial computation can be reversed as shown in the table below. At each stage the current symbol is identified, then the corresponding term is subtracted from the result.

| Remainder | Identification | Identified symbol | Corrected remainder | 
|---|---|---|---|
| 25100 | 25100 / 6 <sup>5</sup> = 3 | D | (25100 − 6 <sup>5</sup> × 3) / 3 = 590 | 
| 590 | 590 / 6 <sup>4</sup> = 0 | A | (590 − 6 <sup>4</sup> × 0) / 1 = 590 | 
| 590 | 590 / 6 <sup>3</sup> = 2 | B | (590 − 6 <sup>3</sup> × 1) / 2 = 187 | 
| 187 | 187 / 6 <sup>2</sup> = 5 | D | (187 − 6 <sup>2</sup> × 3) / 3 = 26 | 
| 26 | 26 / 6 <sup>1</sup> = 4 | D | (26 − 6 <sup>1</sup> × 3) / 3 = 2 | 
| 2 | 2 / 6 <sup>0</sup> = 2 | B | — | 

During decoding we take the floor after dividing by the corresponding power of 6. The result is then matched against the cumulative intervals and the appropriate symbol is selected from look up table. When the symbol is identified the result is corrected. The process is continued for the known length of the message or while the remaining result is positive. The only difference compared to the classical change-of-base is that there may be a range of values associated with each symbol. In this example, A is always 0, B is either 1 or 2, and D is any of 3, 4, 5. This is in exact accordance with our intervals that are determined by the frequencies. When all intervals are equal to 1 we have a special case of the classic base change.[\[5\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-Rissanen1976-5)

### Theoretical limit of compressed message

\[
[edit](http://en.wikipedia.org/w/index.php?title=Arithmetic_coding&action=edit&section=11)\]

The lower bound *L* never exceeds *n*<sup>*n*</sup>, where *n* is the size of the message, and so can be represented in  bits. After the computation of the upper bound *U* and the reduction of the message by selecting a number from the interval \[*L*, *U*) with the longest trail of zeros we can presume that this length can be reduced by  bits. Since each frequency in a product occurs exactly the same number of times as the value of this frequency, we can use the size of the alphabet *A* for the computation of the product

Applying log<sub>2</sub> for the estimated number of bits in the message, the final message (not counting a logarithmic overhead for the message length and frequency tables) will match the number of bits given by [entropy](<https://en.wikipedia.org/wiki/Entropy_(information_theory)>), which for long messages is very close to optimal:[\[3\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-CoverThomas-3)[\[2\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-Shannon1948-2)

In other words, the efficiency of arithmetic encoding approaches the theoretical limit of bits per symbol, as the message length approaches infinity.

#### Asymptotic equipartition

\[
[edit](http://en.wikipedia.org/w/index.php?title=Arithmetic_coding&action=edit&section=12)\]

We can understand this intuitively. Suppose the source is ergodic, then it has the [asymptotic equipartition property](https://en.wikipedia.org/wiki/Asymptotic_equipartition_property) (AEP). By the AEP, after a long stream of  symbols, the interval of  is almost partitioned into almost equally-sized intervals.[\[3\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-CoverThomas-3)

Technically, for any small , for all large enough , there exists strings , such that each string has almost equal probability , and their total probability is .

For any such string, it is arithmetically encoded by a binary string of length , where is the smallest such that there exists a fraction of form in the interval for . Since the interval for has size , we should expect it to contain one fraction of form when .

Thus, with high probability,  can be arithmetically encoded with a binary string of length .[\[3\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-CoverThomas-3)

## Connections with other compression methods

\[
[edit](http://en.wikipedia.org/w/index.php?title=Arithmetic_coding&action=edit&section=13)\]

### Huffman coding

\[
[edit](http://en.wikipedia.org/w/index.php?title=Arithmetic_coding&action=edit&section=14)\]

Because arithmetic coding doesn't compress one datum at a time, it can get arbitrarily close to entropy when compressing [IID](https://en.wikipedia.org/wiki/Independent_and_identically_distributed_random_variables) strings. By contrast, using the extension of [Huffman coding](https://en.wikipedia.org/wiki/Huffman_coding) (to strings) does not reach entropy unless all probabilities of alphabet symbols are powers of two, in which case both Huffman and arithmetic coding achieve entropy.[\[3\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-CoverThomas-3)[\[8\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-Huffman1952-8)

When naively Huffman coding binary strings, no compression is possible, even if entropy is low (e.g. ({0, 1}) has probabilities {0.95, 0.05}). Huffman encoding assigns 1 bit to each value, resulting in a code of the same length as the input. By contrast, arithmetic coding compresses bits well, approaching the optimal compression ratio of[\[7\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-Howard1994-7)

One simple way to address Huffman coding's suboptimality is to concatenate symbols ("blocking") to form a new alphabet in which each new symbol represents a sequence of original symbols – in this case bits – from the original alphabet. In the above example, grouping sequences of three symbols before encoding would produce new "super-symbols" with the following frequencies:[\[6\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-Sayood2017-6)

- `000`: 85.7%
- `001`, `010`, `100`: 4.5% each
- `011`, `101`, `110`: 0.24% each
- `111`: 0.0125%

With this grouping, Huffman coding averages 1.3 bits for every three symbols, or 0.433 bits per symbol, compared with one bit per symbol in the original encoding, i.e.,  compression. Allowing arbitrarily large sequences gets arbitrarily close to entropy – just like arithmetic coding – but requires huge codes to do so, so is not as practical as arithmetic coding for this purpose.[\[6\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-Sayood2017-6)

An alternative is [encoding run lengths](https://en.wikipedia.org/wiki/Run-length_encoding) via Huffman-based [Golomb-Rice codes](https://en.wikipedia.org/wiki/Golomb_coding). Such an approach allows simpler and faster encoding/decoding than arithmetic coding or even Huffman coding, since the latter requires a table lookups. In the {0.95, 0.05} example, a Golomb-Rice code with a four-bit remainder achieves a compression ratio of , far closer to optimum than using three-bit blocks. Golomb-Rice codes only apply to [Bernoulli](https://en.wikipedia.org/wiki/Bernoulli_process) inputs such as the one in this example, however, so it is not a substitute for blocking in all cases.[\[6\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-Sayood2017-6)

## History and patents

\[
[edit](http://en.wikipedia.org/w/index.php?title=Arithmetic_coding&action=edit&section=15)\]

Basic algorithms for arithmetic coding were developed independently by [Jorma J. Rissanen](https://en.wikipedia.org/wiki/Jorma_J._Rissanen), at [IBM Research](https://en.wikipedia.org/wiki/IBM_Research), and by Richard C. Pasco, a Ph.D. student at [Stanford University](https://en.wikipedia.org/wiki/Stanford_University); both were published in May 1976.[\[5\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-Rissanen1976-5)<sup>[\[9\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-Pasco1976-9)</sup> Pasco cites a pre-publication draft of Rissanen's article and comments on the relationship between their works:[\[9\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-Pasco1976-9)

> One algorithm of the family was developed independently by Rissanen \[1976\]. It shifts the code element to the most significant end of the accumulator, using a pointer obtained by addition and exponentiation. We shall now compare the alternatives in the three choices, and see that it is preferable to shift the code element rather than the accumulator, and to add code elements to the least significant end of the accumulator.

Less than a year after publication, IBM filed for a US [patent](https://en.wikipedia.org/wiki/Patent) on Rissanen's work. Pasco's work was not patented.

A variety of specific techniques for arithmetic coding have historically been covered by US patents, although various well-known methods have since passed into the public domain as the patents have expired. Techniques covered by patents may be essential for implementing the algorithms for arithmetic coding that are specified in some formal international standards. When this is the case, such patents are generally available for licensing under what is called "reasonable and non-discriminatory" ([RAND](https://en.wikipedia.org/wiki/Reasonable_and_non-discriminatory_licensing)) licensing terms (at least as a matter of standards-committee policy). In some well-known instances, (including some involving IBM patents that have since expired), such licenses were available for free, and in other instances, licensing fees have been required. The availability of licenses under RAND terms does not necessarily satisfy everyone who might want to use the technology, as what may seem "reasonable" for a company preparing a proprietary commercial software product may seem much less reasonable for a [free software](https://en.wikipedia.org/wiki/Free_software) or [open source](https://en.wikipedia.org/wiki/Open-source_software) project.

At least one significant compression software program, [bzip2](https://en.wikipedia.org/wiki/Bzip2), deliberately discontinued the use of arithmetic coding in favor of Huffman coding due to the perceived patent situation at the time. Also, encoders and decoders of the [JPEG](https://en.wikipedia.org/wiki/JPEG) file format, which has options for both Huffman encoding and arithmetic coding, typically only support the Huffman encoding option, which was originally because of patent concerns; the result is that nearly all JPEG images in use today use Huffman encoding<sup>[\[10\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-10)</sup> although JPEG's arithmetic coding patents<sup>[\[11\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-11)</sup> have expired due to the age of the JPEG standard (the design of which was approximately completed by 1990).[\[12\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-12)[JPEG XL](https://en.wikipedia.org/wiki/JPEG_XL), as well as archivers like PackJPG, Brunsli and Lepton, that can losslessly convert Huffman encoded files to ones with arithmetic coding (or [asymmetric numeral systems](https://en.wikipedia.org/wiki/Asymmetric_numeral_systems) in case of JPEG XL), show up to 25% size saving.

The JPEG [image compression](https://en.wikipedia.org/wiki/Image_compression) format's arithmetic coding algorithm is based on the following cited patents (since expired).[\[13\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-t81-13)

- [U.S. patent 4,652,856](https://patents.google.com/patent/US4652856) – ([IBM](https://en.wikipedia.org/wiki/IBM)) Filed 4 February 1986, granted 24 March 1987 – Kottappuram M. A. Mohiuddin, Jorma Johannes Rissanen – Multiplication-free multi-alphabet arithmetic code
- [U.S. patent 4,905,297](https://patents.google.com/patent/US4905297) – (IBM) Filed 18 November 1988, granted 27 February 1990 – Glen George Langdon, Joan L. Mitchell, William B. Pennebaker, Jorma Johannes Rissanen – Arithmetic coding encoder and decoder system
- [U.S. patent 4,935,882](https://patents.google.com/patent/US4935882) – (IBM) Filed 20 July 1988, granted 19 June 1990 – William B. Pennebaker, Joan L. Mitchell – Probability adaptation for arithmetic coders
- [JP Patent 1021672](https://patents.google.com/patent/JPH02202267A/en) – ([Mitsubishi](https://en.wikipedia.org/wiki/Mitsubishi_Electric)) Filed 21 January 1989, granted 10 August 1990 – Toshihiro Kimura, Shigenori Kino, Fumitaka Ono, Masayuki Yoshida – Coding system
- [JP Patent 2-46275](https://patents.google.com/patent/JPH0834434B2/en) – (Mitsubishi) Filed 26 February 1990, granted 5 November 1991 – Fumitaka Ono, Tomohiro Kimura, Masayuki Yoshida, Shigenori Kino – Coding apparatus and coding method

Other patents (mostly also expired) related to arithmetic coding include the following.

- [U.S. patent 4,122,440](https://patents.google.com/patent/US4122440) – (IBM) Filed 4 March 1977, granted 24 October 1978 – Glen George Langdon, Jorma Johannes Rissanen – Method and means for arithmetic string coding
- [U.S. patent 4,286,256](https://patents.google.com/patent/US4286256) – (IBM) Filed 28 November 1979, granted 25 August 1981 – Glen George Langdon, Jorma Johannes Rissanen – Method and means for arithmetic coding utilizing a reduced number of operations
- [U.S. patent 4,467,317](https://patents.google.com/patent/US4467317) – (IBM) Filed 30 March 1981, granted 21 August 1984 – Glen George Langdon, Jorma Johannes Rissanen – High-speed arithmetic compression coding using concurrent value updating
- [U.S. patent 4,891,643](https://patents.google.com/patent/US4891643) – (IBM) Filed 15 September 1986, granted 2 January 1990 – Joan L. Mitchell, William B. Pennebaker – Arithmetic coding data compression/de-compression by selectively employed, diverse arithmetic coding encoders and decoders
- [JP Patent 11782787](https://patents.google.com/patent/JPS63281524A/en) – ([NEC](https://en.wikipedia.org/wiki/NEC)) Filed 13 May 1987, granted 18 November 1988 – Michio Shimada – Data compressing arithmetic encoding device
- [JP Patent 15015487](https://patents.google.com/patent/JPS63314918A/en) – ([KDDI](https://en.wikipedia.org/wiki/KDDI)) Filed 18 June 1987, granted 22 December 1988 – Shuichi Matsumoto, Masahiro Saito – System for preventing carrying propagation in arithmetic coding
- [U.S. patent 4,933,883](https://patents.google.com/patent/US4933883) – (IBM) Filed 3 May 1988, granted 12 June 1990 – William B. Pennebaker, Joan L. Mitchell – Probability adaptation for arithmetic coders
- [U.S. patent 4,989,000](https://patents.google.com/patent/US4989000) – (IBM) Filed 19 June 1989, granted 29 January 1991 – Dan S. Chevion, Ehud D. Karnin, Eugeniusz Walach – Data string compression using arithmetic encoding with simplified probability subinterval estimation
- [U.S. patent 5,099,440](https://patents.google.com/patent/US5099440) – (IBM) Filed 5 January 1990, granted 24 March 1992 – William B. Pennebaker, Joan L. Mitchell – Probability adaptation for arithmetic coders
- [U.S. patent 5,272,478](https://patents.google.com/patent/US5272478) – ([Ricoh](https://en.wikipedia.org/wiki/Ricoh)) Filed 17 August 1992, granted 21 December 1993 – James D. Allen – Method and apparatus for entropy coding

Note: This list is not exhaustive. See the following links for a list of more US patents.<sup>[\[14\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-14)</sup> The [Dirac codec](<https://en.wikipedia.org/wiki/Dirac_(codec)>) uses arithmetic coding and is not patent pending.[\[15\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-15)

Patents on arithmetic coding may exist in other jurisdictions; see [software patents](https://en.wikipedia.org/wiki/Software_patent) for a discussion of the patentability of software around the world.

## Benchmarks and other technical characteristics

\[
[edit](http://en.wikipedia.org/w/index.php?title=Arithmetic_coding&action=edit&section=16)\]

Every programmatic implementation of arithmetic encoding has a different compression ratio and performance. While compression ratios vary only a little (usually under 1%),<sup>[\[7\]](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_note-Howard1994-7)</sup> the code execution time can vary by a factor of 10. Choosing the right encoder from a list of publicly available encoders is not a simple task because performance and compression ratio depend also on the type of data, particularly on the size of the alphabet (number of different symbols). One of two particular encoders may have better performance for small alphabets while the other may show better performance for large alphabets. Most encoders have limitations on the size of the alphabet and many of them are specialized for alphabets of exactly two symbols (0 and 1).

## Notes

\[
[edit](http://en.wikipedia.org/w/index.php?title=Arithmetic_coding&action=edit&section=17)\]

1. [1](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-Witten1987_1-0) [2](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-Witten1987_1-1) [3](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-Witten1987_1-2) [4](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-Witten1987_1-3) [5](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-Witten1987_1-4) [6](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-Witten1987_1-5) [7](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-Witten1987_1-6) [8](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-Witten1987_1-7) [9](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-Witten1987_1-8) [10](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-Witten1987_1-9) [11](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-Witten1987_1-10) [12](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-Witten1987_1-11) [13](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-Witten1987_1-12) Witten, Ian H.; Neal, Radford M.; Cleary, John G. (June 1987). "Arithmetic Coding for Data Compression". *[Communications of the ACM](https://en.wikipedia.org/wiki/Communications_of_the_ACM)*. **30** (6): 520–540. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/214762.214771](https://doi.org/10.1145%2F214762.214771). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [3343393](https://api.semanticscholar.org/CorpusID:3343393).
2. [1](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-Shannon1948_2-0) [2](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-Shannon1948_2-1) [3](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-Shannon1948_2-2) [4](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-Shannon1948_2-3) Shannon, Claude E. (1948). "A Mathematical Theory of Communication". *Bell System Technical Journal*. **27** (3): 379–423. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1002/j.1538-7305.1948.tb01338.x](https://doi.org/10.1002%2Fj.1538-7305.1948.tb01338.x).
3. [1](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-CoverThomas_3-0) [2](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-CoverThomas_3-1) [3](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-CoverThomas_3-2) [4](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-CoverThomas_3-3) [5](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-CoverThomas_3-4) [6](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-CoverThomas_3-5) [7](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-CoverThomas_3-6) [8](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-CoverThomas_3-7) Cover, Thomas M.; Thomas, Joy A. (2006). *Elements of Information Theory* (2nd ed.). John Wiley & Sons. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-471-24195-9](https://en.wikipedia.org/wiki/Special:BookSources/978-0-471-24195-9).
4. [↑](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-Rissanen1979_4-0) Rissanen, J.J.; Langdon, G.G., Jr (March 1979). "Arithmetic coding". *IBM Journal of Research and Development*. **23** (2): 149–162. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1147/rd.232.0149](https://doi.org/10.1147%2Frd.232.0149). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [39909636](https://api.semanticscholar.org/CorpusID:39909636).`{{`[cite journal](https://en.wikipedia.org/wiki/Template:Cite_journal)}}
:  CS1 maint: multiple names: authors list ([link](https://en.wikipedia.org/wiki/Category:CS1_maint:_multiple_names:_authors_list))
5. [1](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-Rissanen1976_5-0) [2](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-Rissanen1976_5-1) [3](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-Rissanen1976_5-2) [4](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-Rissanen1976_5-3) [5](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-Rissanen1976_5-4) [6](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-Rissanen1976_5-5) [Rissanen, Jorma](https://en.wikipedia.org/wiki/Jorma_Rissanen) (May 1976). "Generalized Kraft Inequality and Arithmetic Coding". *IBM Journal of Research and Development*. **20** (3): 198–203. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1147/rd.203.0198](https://doi.org/10.1147%2Frd.203.0198).
6. [1](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-Sayood2017_6-0) [2](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-Sayood2017_6-1) [3](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-Sayood2017_6-2) [4](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-Sayood2017_6-3) [5](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-Sayood2017_6-4) Sayood, Khalid (2017). *Introduction to Data Compression* (5th ed.). Morgan Kaufmann. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-12-809474-7](https://en.wikipedia.org/wiki/Special:BookSources/978-0-12-809474-7).
7. [1](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-Howard1994_7-0) [2](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-Howard1994_7-1) [3](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-Howard1994_7-2) [4](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-Howard1994_7-3) [5](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-Howard1994_7-4) [6](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-Howard1994_7-5) [7](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-Howard1994_7-6) Howard, Paul G.; Vitter, Jeffrey S. (1994), "Arithmetic coding for data compression", *Proceedings of the IEEE*, **82** (6): 857–865, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/5.286189](https://doi.org/10.1109%2F5.286189), [hdl](<https://en.wikipedia.org/wiki/Hdl_(identifier)>):[1808/7229](https://hdl.handle.net/1808%2F7229)
8. [↑](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-Huffman1952_8-0) Huffman, David (1952). "A Method for the Construction of Minimum-Redundancy Codes". *Proceedings of the IRE*. **40** (9). Institute of Electrical and Electronics Engineers (IEEE): 1098–1101. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/jrproc.1952.273898](https://doi.org/10.1109%2Fjrproc.1952.273898). [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [0096-8390](https://search.worldcat.org/issn/0096-8390).
9. [1](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-Pasco1976_9-0) [2](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-Pasco1976_9-1) Pasco, Richard Clark (May 1976). *Source coding algorithms for fast data compression* (PhD). Stanford Univ.
10. [↑](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-10) ["What is JPEG?"](http://www.faqs.org/faqs/compression-faq/part1/section-17.html). *comp.compression Frequently Asked Questions (part 1/3)*.
11. [↑](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-11) ["Recommendation T.81 (1992) Corrigendum 1 (01/04)"](http://www.itu.int/rec/T-REC-T.81-200401-I!Cor1/dologin.asp?lang=e&id=T-REC-T.81-200401-I!Cor1!PDF-E&type=items). *Recommendation T.81 (1992)*. International Telecommunication Union. 9 November 2004. Retrieved 3 February 2011.
12. [↑](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-12) Pennebaker, W. B.; Mitchell, J. L. (1992). *JPEG Still Image Data Compression Standard*. Kluwer Academic Press. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0442012721](https://en.wikipedia.org/wiki/Special:BookSources/0442012721).
13. [↑](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-t81_13-0) ["T.81 – DIGITAL COMPRESSION AND CODING OF CONTINUOUS-TONE STILL IMAGES – REQUIREMENTS AND GUIDELINES"](https://www.w3.org/Graphics/JPEG/itu-t81.pdf) (PDF). [CCITT](https://en.wikipedia.org/wiki/CCITT). September 1992. Retrieved 12 July 2019.
14. [↑](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-14) ["Frequently Asked Questions"](http://www.faqs.org/faqs/compression-faq/part1/). *comp.compression*.
15. [↑](http://en.wikipedia.org/wiki/Arithmetic_coding#cite_ref-15) ["Dirac video codec 1.0 released \[LWN.net\]"](https://lwn.net/Articles/272520/). *lwn.net*.

## References

\[
[edit](http://en.wikipedia.org/w/index.php?title=Arithmetic_coding&action=edit&section=18)\]

- [MacKay, David J.C.](<https://en.wikipedia.org/wiki/David_MacKay_(scientist)>) (September 2003). ["Chapter 6: Stream Codes"](https://web.archive.org/web/20071222053346/http://www.inference.phy.cam.ac.uk/mackay/itila/book.html). *Information Theory, Inference, and Learning Algorithms*. Cambridge University Press. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-521-64298-1](https://en.wikipedia.org/wiki/Special:BookSources/0-521-64298-1). Archived from [the original](http://www.inference.phy.cam.ac.uk/mackay/itila/book.html)PDF/[PostScript](https://en.wikipedia.org/wiki/PostScript)/[DjVu](https://en.wikipedia.org/wiki/DjVu)/[LaTeX](https://en.wikipedia.org/wiki/LaTeX) on 22 December 2007. Retrieved 30 December 2007.
- Press, WH; Teukolsky, SA; Vetterling, WT; Flannery, BP (2007). ["Section 22.6. Arithmetic Coding"](https://web.archive.org/web/20110811154417/http://apps.nrbook.com/empanel/index.html#pg=1181). *Numerical Recipes: The Art of Scientific Computing* (3rd ed.). New York: Cambridge University Press. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-521-88068-8](https://en.wikipedia.org/wiki/Special:BookSources/978-0-521-88068-8). Archived from [the original](http://apps.nrbook.com/empanel/index.html#pg=1181) on 11 August 2011. Retrieved 18 August 2011.
- [Rissanen, Jorma](https://en.wikipedia.org/wiki/Jorma_Rissanen) (May 1976). ["Generalized Kraft Inequality and Arithmetic Coding"](http://domino.watson.ibm.com/tchjr/journalindex.nsf/4ac37cf0bdc4dd6a85256547004d47e1/53fec2e5af172a3185256bfa0067f7a0?OpenDocument). *IBM Journal of Research and Development*. **20** (3): 198–203. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1147/rd.203.0198](https://doi.org/10.1147%2Frd.203.0198). Retrieved 21 September 2007.
- Rissanen, J.J.; Langdon G.G., Jr (March 1979). ["Arithmetic coding"](https://web.archive.org/web/20070928023306/http://researchweb.watson.ibm.com/journal/rd/232/ibmrd2302G.pdf) (PDF). *IBM Journal of Research and Development*. **23** (2): 149–162. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1147/rd.232.0149](https://doi.org/10.1147%2Frd.232.0149). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [39909636](https://api.semanticscholar.org/CorpusID:39909636). Archived from [the original](http://researchweb.watson.ibm.com/journal/rd/232/ibmrd2302G.pdf) (PDF) on 28 September 2007. Retrieved 22 September 2007.
- Witten, Ian H.; Neal, Radford M.; Cleary, John G. (June 1987). ["Arithmetic Coding for Data Compression"](http://www.stanford.edu/class/ee398a/handouts/papers/WittenACM87ArithmCoding.pdf) (PDF). *[Communications of the ACM](https://en.wikipedia.org/wiki/Communications_of_the_ACM)*. **30** (6): 520–540. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/214762.214771](https://doi.org/10.1145%2F214762.214771). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [3343393](https://api.semanticscholar.org/CorpusID:3343393). [Archived](https://web.archive.org/web/20070928023306/http://www.stanford.edu/class/ee398a/handouts/papers/WittenACM87ArithmCoding.pdf) (PDF) from the original on 28 September 2007. Retrieved 21 September 2007.

- Rodionov Anatoly, Volkov Sergey (2010) "p-adic arithmetic coding" Contemporary Mathematics Volume 508, 2010 Contemporary Mathematics
- Rodionov Anatoly, Volkov Sergey (2007) "p-adic arithmetic coding", [P-adic arithmetic coding](https://arxiv.org/abs//0704.0834v1)
- LANGUAGE MODELING IS COMPRESSION [https://arxiv.org/pdf/2309.10668](https://arxiv.org/pdf/2309.10668)

## External links

\[
[edit](http://en.wikipedia.org/w/index.php?title=Arithmetic_coding&action=edit&section=19)\]

-  This article incorporates [public domain material](https://en.wikipedia.org/wiki/Copyright_status_of_works_by_the_federal_government_of_the_United_States) from Paul E. Black. ["Arithmetic coding"](https://xlinux.nist.gov/dads/HTML/arithmeticCoding.html). *[Dictionary of Algorithms and Data Structures](https://en.wikipedia.org/wiki/Dictionary_of_Algorithms_and_Data_Structures?action=edit&redlink=1)*. [NIST](https://en.wikipedia.org/wiki/National_Institute_of_Standards_and_Technology).
- [Newsgroup posting](http://www.gtoal.com/wordgames/documents/arithmetic-encoding.mai) with a short worked example of arithmetic encoding (integer-only).
- [PlanetMath article on arithmetic coding](https://web.archive.org/web/20030228094950/http://planetmath.org/encyclopedia/ArithmeticEncoding.html)
- [Anatomy of Range Encoder](http://ezcodesample.com/reanatomy.html) The article explains both range and arithmetic coding. It has also code samples for 3 different arithmetic encoders along with performance comparison.
- [Introduction to Arithmetic Coding](http://hpl.hp.com/techreports/2004/HPL-2004-76.pdf) [Archived](https://web.archive.org/web/20201109031919/http://hpl.hp.com/techreports/2004/HPL-2004-76.pdf) 9 November 2020 at the [Wayback Machine](https://en.wikipedia.org/wiki/Wayback_Machine). 60 pages.
- [Eric Bodden](https://en.wikipedia.org/wiki/Eric_Bodden), Malte Clasen and Joachim Kneis: [Arithmetic Coding revealed](https://www.sable.mcgill.ca/publications/techreports/#report2007-5). Technical Report 2007-5, Sable Research Group, McGill University.
- [Arithmetic Coding + Statistical Modeling = Data Compression](https://web.archive.org/web/19990428180948/http://dogma.net/markn/articles/arith/part1.htm) by Mark Nelson.
- [Data Compression With Arithmetic Coding](https://marknelson.us/posts/2014/10/19/data-compression-with-arithmetic-coding.html) by Mark Nelson (2014)
- [Fast implementation of range coding and rANS](https://github.com/jkbonfield/rans_static) by James K. Bonfield
