---
source_url: http://en.wikipedia.org/wiki/Huffman_coding
ingested: 2026-12-28
kind: web-capture
title: "Huffman coding"
sha256: a11b362d08bf6ce5faddb06686a271c426eb7fa34eced810fd90a4baeef2508e
---
# Huffman coding


| Char | Freq | Code | 
|---|---|---|
| space | 7 | 111 | 
| a | 4 | 010 | 
| e | 4 | 000 | 
| f | 3 | 1101 | 
| h | 2 | 1010 | 
| i | 2 | 1000 | 
| m | 2 | 0111 | 
| n | 2 | 0010 | 
| s | 2 | 1011 | 
| t | 2 | 0110 | 
| l | 1 | 11001 | 
| o | 1 | 00110 | 
| p | 1 | 10011 | 
| r | 1 | 11000 | 
| u | 1 | 00111 | 
| x | 1 | 10010 | 

In [computer science](https://en.wikipedia.org/wiki/Computer_science) and [information theory](https://en.wikipedia.org/wiki/Information_theory), a **Huffman code** is a particular type of optimal [prefix code](https://en.wikipedia.org/wiki/Prefix_code) that is commonly used for [lossless data compression](https://en.wikipedia.org/wiki/Lossless_compression). The process of finding or using such a code is **Huffman coding**, an algorithm developed by [David A. Huffman](https://en.wikipedia.org/wiki/David_A._Huffman) while he was a [Sc.D.](https://en.wikipedia.org/wiki/Doctor_of_Science) student at [MIT](https://en.wikipedia.org/wiki/Massachusetts_Institute_of_Technology), and published in the 1952 paper "A Method for the Construction of Minimum-Redundancy Codes".[\[1\]](http://en.wikipedia.org/wiki/Huffman_coding#cite_note-:0-1)

The output from Huffman's algorithm can be viewed as a [variable-length code](https://en.wikipedia.org/wiki/Variable-length_code) table for encoding a source symbol (such as a character in a file).  The algorithm derives this table from the estimated probability or frequency of occurrence (*weight*) for each possible value of the source symbol.  As in other [entropy encoding](https://en.wikipedia.org/wiki/Entropy_encoding) methods, more common symbols are generally represented using fewer bits than less common symbols.  Huffman's method can be efficiently implemented, finding a code in time [linear](https://en.wikipedia.org/wiki/Linear_time) to the number of input weights if these weights are sorted.<sup>[\[2\]](http://en.wikipedia.org/wiki/Huffman_coding#cite_note-vlw-2)</sup>  However, although optimal among methods encoding symbols separately, Huffman coding [is not always optimal](http://en.wikipedia.org/wiki/Huffman_coding#Optimality) among all compression methods – it is replaced with [arithmetic coding](https://en.wikipedia.org/wiki/Arithmetic_coding)<sup>[\[3\]](http://en.wikipedia.org/wiki/Huffman_coding#cite_note-LiDrew2014-3)</sup> if a better compression ratio is required.

## History

\[
[edit](http://en.wikipedia.org/w/index.php?title=Huffman_coding&action=edit&section=1)\]

In 1951, [David A. Huffman](https://en.wikipedia.org/wiki/David_A._Huffman) and his [MIT](https://en.wikipedia.org/wiki/MIT) [information theory](https://en.wikipedia.org/wiki/Information_theory) classmates were given the choice of a term paper or a final [exam](https://en.wikipedia.org/wiki/Exam). The professor, [Robert M. Fano](https://en.wikipedia.org/wiki/Robert_M._Fano), assigned a [term paper](https://en.wikipedia.org/wiki/Term_paper) on the problem of finding the most efficient binary code. Huffman, unable to prove any codes were the most efficient, was about to give up and start studying for the final when he hit upon the idea of using a frequency-sorted [binary tree](https://en.wikipedia.org/wiki/Binary_tree) and quickly proved this method the most efficient.[\[4\]](http://en.wikipedia.org/wiki/Huffman_coding#cite_note-4)

In doing so, Huffman outdid Fano, who had worked with [Claude Shannon](https://en.wikipedia.org/wiki/Claude_Shannon) to develop a similar code.  Building the tree from the bottom up guaranteed optimality, unlike the top-down approach of [Shannon–Fano coding](https://en.wikipedia.org/wiki/Shannon–Fano_coding).

## Terminology

\[
[edit](http://en.wikipedia.org/w/index.php?title=Huffman_coding&action=edit&section=2)\]

Huffman coding uses a specific method for choosing the representation for each symbol, resulting in a [prefix code](https://en.wikipedia.org/wiki/Prefix_code) (sometimes called "prefix-free codes", that is, the bit string representing some particular symbol is never a prefix of the bit string representing any other symbol).  Huffman coding is such a widespread method for creating prefix codes that the term "Huffman code" is widely used as a synonym for "prefix code" even when such a code is not produced by Huffman's algorithm.

## Problem definition

\[
[edit](http://en.wikipedia.org/w/index.php?title=Huffman_coding&action=edit&section=3)\]

### Informal description

\[
[edit](http://en.wikipedia.org/w/index.php?title=Huffman_coding&action=edit&section=4)\]

- Given
  A set of symbols  and for each symbol , the frequency  representing the fraction of symbols in the text that are equal to .<sup>[\[5\]](http://en.wikipedia.org/wiki/Huffman_coding#cite_note-kleinberg&Tardos-5)</sup>
- Find
  A [prefix-free binary code](https://en.wikipedia.org/wiki/Prefix_code) (a set of codewords) with minimum [expected](https://en.wikipedia.org/wiki/Expected_value) codeword length (equivalently, a tree with minimum [weighted path length from the root](https://en.wikipedia.org/wiki/Glossary_of_graph_theory#W)).

### Formalized description

\[
[edit](http://en.wikipedia.org/w/index.php?title=Huffman_coding&action=edit&section=5)\]

**Input**.

Alphabet , which is the symbol alphabet of size . 

Tuple , which is the tuple of the (positive) symbol weights (usually proportional to probabilities), i.e. . 


**Output**.

Code , which is the tuple of (binary) codewords, where  is the codeword for .


**Goal**.

Let  be the weighted path length of code . Condition:  for any code .

### Example

\[
[edit](http://en.wikipedia.org/w/index.php?title=Huffman_coding&action=edit&section=6)\]

We give an example of the result of Huffman coding for a code with five characters and given weights. We will not verify that it minimizes *L* over all codes, but we will compute *L* and compare it to the [Shannon entropy](https://en.wikipedia.org/wiki/Shannon_entropy) *H* of the given set of weights; the result is nearly optimal.

| Input ( *A*, *W*) | Symbol ( *a*<sub>*i*</sub>) | a | b | c | d | e | Sum | 
|---|---|---|---|---|---|---|---|
|  | Weights ( *w*<sub>*i*</sub>) | 0.10 | 0.15 | 0.30 | 0.16 | 0.29 | = 1 | 
| Output *C* | Codewords ( *c*<sub>*i*</sub>) | `010` | `011` | `11` | `00` | `10` |  | 
|  | Codeword length (in bits) ( *ℓ*<sub>*i*</sub>) | 3 | 3 | 2 | 2 | 2 |  | 
|  | Contribution to weighted path length ( *ℓ*<sub>*i*</sub> *w*<sub>*i*</sub> ) | 0.30 | 0.45 | 0.60 | 0.32 | 0.58 | *L*(*C*) = 2.25 | 
| Optimality | Probability budget (2 <sup>−*ℓ*<sub>*i*</sub></sup>) | 1/8 | 1/8 | 1/4 | 1/4 | 1/4 | = 1.00 | 
|  | Information content (in bits) (−log <sub>2</sub> *w*<sub>*i*</sub>) ≈ | 3.32 | 2.74 | 1.74 | 2.64 | 1.79 |  | 
|  | Contribution to entropy (− *w*<sub>*i*</sub> log<sub>2</sub> *w*<sub>*i*</sub>) | 0.332 | 0.411 | 0.521 | 0.423 | 0.518 | *H*(*A*) = 2.205 | 

For any code that is *biunique*, meaning that the code is [*uniquely decodeable*](https://en.wikipedia.org/wiki/Variable-length_code#Uniquely_decodable_codes), the sum of the probability budgets across all symbols is always less than or equal to one. In this example, the sum is strictly equal to one; as a result, the code is termed a *complete* code. If this is not the case, one can always derive an equivalent code by adding extra symbols (with associated null probabilities), to make the code complete while keeping it *biunique*.

As defined by [Shannon (1948)](https://en.wikipedia.org/wiki/A_Mathematical_Theory_of_Communication), the information content *h* (in bits) of each symbol *a*<sub>i</sub> with non-null probability is

The [entropy](https://en.wikipedia.org/wiki/Information_entropy) *H* (in bits) is the weighted sum, across all symbols *a*<sub>*i*</sub> with non-zero probability *w*<sub>*i*</sub>, of the information content of each symbol:

(Note: A symbol with zero probability has zero contribution to the entropy, since . So for simplicity, symbols with zero probability can be left out of the formula above.)

As a consequence of [Shannon's source coding theorem](https://en.wikipedia.org/wiki/Shannon's_source_coding_theorem), the entropy is a measure of the smallest codeword length that is theoretically possible for the given alphabet with associated weights. In this example, the weighted average codeword length is 2.25 bits per symbol, only slightly larger than the calculated entropy of 2.205 bits per symbol. So not only is this code optimal in the sense that no other feasible code performs better, but it is very close to the theoretical limit established by Shannon.

In general, a Huffman code need not be unique. Thus the set of Huffman codes for a given probability distribution is a non-empty subset of the codes minimizing for that probability distribution. (However, for each minimizing codeword length assignment, there exists at least one Huffman code with those lengths.)

## Basic technique

\[
[edit](http://en.wikipedia.org/w/index.php?title=Huffman_coding&action=edit&section=7)\]

### Compression

\[
[edit](http://en.wikipedia.org/w/index.php?title=Huffman_coding&action=edit&section=8)\]

| Symbol | Code | 
|---|---|
| a1 | 0 | 
| a2 | 10 | 
| a3 | 110 | 
| a4 | 111 | 

The standard way to represent a signal made of 4 symbols is by using 2 bits/symbol, but the

[entropy](https://en.wikipedia.org/wiki/Information_entropy)of the source is 1.74 bits/symbol. If this Huffman code is used to represent the signal, then the average length is lowered to 1.85 bits/symbol; it is still far from the theoretical limit because the probabilities of the symbols are different from negative powers of two.

The technique works by creating a [binary tree](https://en.wikipedia.org/wiki/Binary_tree) of nodes. These can be stored in a regular [array](https://en.wikipedia.org/wiki/Array_data_type), the size of which depends on the number of symbols, . A node can be either a [leaf node](https://en.wikipedia.org/wiki/Leaf_node) or an [internal node](https://en.wikipedia.org/wiki/Internal_node). Initially, all nodes are leaf nodes, which contain the **symbol** itself, the **weight** (frequency of appearance) of the symbol and optionally, a link to a **parent** node which makes it easy to read the code (in reverse) starting from a leaf node. Internal nodes contain a **weight**, links to **two child nodes** and an optional link to a **parent** node. As a common convention, bit '0' represents following the left child and bit '1' represents following the right child. A finished tree has up to  leaf nodes and  internal nodes. A Huffman tree that omits unused symbols produces the most optimal code lengths.

The process begins with the leaf nodes containing the probabilities of the symbol they represent. Then, the process takes the two nodes with smallest probability, and creates a new internal node having these two nodes as children. The weight of the new node is set to the sum of the weight of the children. We then apply the process again, on the new internal node and on the remaining nodes (i.e., we exclude the two leaf nodes), we repeat this process until only one node remains, which is the root of the Huffman tree.

The simplest construction algorithm uses a [priority queue](https://en.wikipedia.org/wiki/Priority_queue) where the node with lowest probability is given highest priority:

1. Create a leaf node for each symbol and add it to the priority queue.
2. While there is more than one node in the queue:
   1. Remove the two nodes of highest priority (lowest probability) from the queue
   2. Create a new internal node with these two nodes as children and with probability equal to the sum of the two nodes' probabilities.
   3. Add the new node to the queue.
3. The remaining node is the root node and the tree is complete.

Since efficient priority queue data structures require O(log *n*) time per insertion, and a tree with *n* leaves has 2*n*−1 nodes, this algorithm operates in O(*n* log *n*) time, where *n* is the number of symbols.

If the symbols are sorted by probability, there is a [linear-time](https://en.wikipedia.org/wiki/Linear-time) (O(*n*)) method to create a Huffman tree using two [queues](<https://en.wikipedia.org/wiki/Queue_(data_structure)>), the first one containing the initial weights (along with pointers to the associated leaves), and combined weights (along with pointers to the trees) being put in the back of the second queue. This assures that the lowest weight is always kept at the front of one of the two queues:[\[2\]](http://en.wikipedia.org/wiki/Huffman_coding#cite_note-vlw-2)

1. Start with as many leaves as there are symbols.
2. Enqueue all leaf nodes into the first queue (by probability in increasing order so that the least likely item is in the head of the queue).
3. While there is more than one node in the queues:
   1. Dequeue the two nodes with the lowest weight by examining the fronts of both queues.
   2. Create a new internal node, with the two just-removed nodes as children (either node can be either child) and the sum of their weights as the new weight.
   3. Enqueue the new node into the rear of the second queue.
4. The remaining node is the root node; the tree has now been generated.

Once the Huffman tree has been generated, it is traversed to generate a dictionary which maps the symbols to binary codes as follows:

1. Start with current node set to the root.
2. If node is not a leaf node, label the edge to the left child as 0 and the edge to the right child as 1. Repeat the process at both the left child and the right child.

The final encoding of any symbol is then read by a concatenation of the labels on the edges along the path from the root node to the symbol.

In many cases, time complexity is not very important in the choice of algorithm here, since *n* here is the number of symbols in the alphabet, which is typically a very small number (compared to the length of the message to be encoded); whereas complexity analysis concerns the behavior when *n* grows to be very large.

It is generally beneficial to minimize the variance of codeword length. For example, a communication buffer receiving Huffman-encoded data may need to be larger to deal with especially long symbols if the tree is especially unbalanced. To minimize variance, simply break ties between queues by choosing the item in the first queue. This modification will retain the mathematical optimality of the Huffman coding while both minimizing variance and minimizing the length of the longest character code.

### Decompression

\[
[edit](http://en.wikipedia.org/w/index.php?title=Huffman_coding&action=edit&section=9)\]

Generally speaking, the process of decompression is simply a matter of translating the stream of prefix codes to individual byte values, usually by traversing the Huffman tree node by node as each bit is read from the input stream (reaching a leaf node necessarily terminates the search for that particular byte value). Before this can take place, however, the Huffman tree must be somehow reconstructed. In the simplest case, where character frequencies are fairly predictable, the tree can be preconstructed (and even statistically adjusted on each compression cycle) and thus reused every time, at the expense of at least some measure of compression efficiency. Otherwise, the information to reconstruct the tree must be sent a priori. A naive approach might be to prepend the frequency count of each character to the compression stream. Unfortunately, the overhead in such a case could amount to several kilobytes, so this method has little practical use. If the data is compressed using [canonical encoding](https://en.wikipedia.org/wiki/Canonical_Huffman_code), the compression model can be precisely reconstructed with just  bits of information (where B is the number of bits per symbol). Another method is to simply prepend the Huffman tree, bit by bit, to the output stream. For example, assuming that the value of 0 represents a parent node and 1 a leaf node, whenever the latter is encountered the tree building routine simply reads the next 8 bits to determine the character value of that particular leaf. The process continues recursively until the last leaf node is reached; at that point, the Huffman tree will thus be faithfully reconstructed. The overhead using such a method ranges from roughly 2 to 320 bytes (assuming an 8-bit alphabet). Many other techniques are possible as well. In any case, since the compressed data can include unused "trailing bits" the decompressor must be able to determine when to stop producing output. This can be accomplished by either transmitting the length of the compressed data along with the compression model or by defining a special code symbol to signify the end of input (the latter method can adversely affect code length optimality, however).

## Main properties

\[
[edit](http://en.wikipedia.org/w/index.php?title=Huffman_coding&action=edit&section=10)\]

The probabilities used can be generic ones for the application domain that are based on average experience, or they can be the actual frequencies found in the text being compressed.
This requires that a [frequency table](https://en.wikipedia.org/wiki/Frequency_table) must be stored with the compressed text. See the Decompression section above for more information about the various techniques employed for this purpose.

### Optimality

\[
[edit](http://en.wikipedia.org/w/index.php?title=Huffman_coding&action=edit&section=11)\]

Huffman's original algorithm is optimal for a symbol-by-symbol coding with a known input probability distribution, i.e., separately encoding unrelated symbols in such a data stream.  However, it is not optimal when the symbol-by-symbol restriction is dropped, or when the [probability mass functions](https://en.wikipedia.org/wiki/Probability_mass_function) are unknown.  Also, if symbols are not [independent and identically distributed](https://en.wikipedia.org/wiki/Independent_and_identically_distributed), a single code may be insufficient for optimality.  Other methods such as [arithmetic coding](https://en.wikipedia.org/wiki/Arithmetic_coding) often have better compression capability.

Although both aforementioned methods can combine an arbitrary number of symbols for more efficient coding and generally adapt to the actual input statistics, arithmetic coding does so without significantly increasing its computational or algorithmic complexities (though the simplest version is slower and more complex than Huffman coding).  Such flexibility is especially useful when input probabilities are not precisely known or vary significantly within the stream.  However, Huffman coding is usually faster and arithmetic coding was historically a subject of some concern over [patent](https://en.wikipedia.org/wiki/Patent) issues.  Thus many technologies have historically avoided arithmetic coding in favor of Huffman and other prefix coding techniques.  As of mid-2010, the most commonly used techniques for this alternative to Huffman coding have passed into the public domain as the early patents have expired.

For a set of symbols with a uniform probability distribution and a number of members which is a [power of two](https://en.wikipedia.org/wiki/Power_of_two), Huffman coding is equivalent to simple binary [block encoding](https://en.wikipedia.org/wiki/Block_code), e.g., [ASCII](https://en.wikipedia.org/wiki/ASCII) coding.  This reflects the fact that compression is not possible with such an input, no matter what the compression method, i.e., doing nothing to the data is the optimal thing to do.

Huffman coding is optimal among all methods in any case where each position in the input stream is a known independent and identically distributed random variable having a probability that is [dyadic](https://en.wikipedia.org/wiki/Dyadic_distribution). Prefix codes, and thus Huffman coding in particular, tend to have inefficiency on small alphabets, where probabilities often fall between these optimal (dyadic) points. The worst case for Huffman coding can happen when the probability of the most likely symbol far exceeds 2<sup>−1</sup> = 0.5, making the upper limit of inefficiency unbounded.

There are two related approaches for getting around this particular inefficiency while still using Huffman coding.  Combining a fixed number of symbols together ("blocking") often increases (and never decreases) compression.  As the size of the block approaches infinity,  Huffman coding theoretically approaches the entropy limit, i.e., optimal compression.<sup>[\[6\]](http://en.wikipedia.org/wiki/Huffman_coding#cite_note-6)</sup>  However, blocking arbitrarily large groups of symbols is impractical, as the complexity of a Huffman code is linear in the number of possibilities to be encoded, a number that is exponential in the size of a block.  This limits the amount of blocking that is done in practice.

A practical alternative, in widespread use, is [run-length encoding](https://en.wikipedia.org/wiki/Run-length_encoding).  This technique adds one step in advance of entropy coding, specifically counting (runs) of repeated symbols, which are then encoded.  For the simple case of [Bernoulli processes](https://en.wikipedia.org/wiki/Bernoulli_process), [Golomb coding](https://en.wikipedia.org/wiki/Golomb_coding) is optimal among prefix codes for coding run length, a fact proved via the techniques of Huffman coding.<sup>[\[7\]](http://en.wikipedia.org/wiki/Huffman_coding#cite_note-7)</sup>  A similar approach is taken by fax machines using [modified Huffman coding](https://en.wikipedia.org/wiki/Modified_Huffman_coding).  However, run-length coding is not as adaptable to as many input types as other compression technologies.

## Variations

\[
[edit](http://en.wikipedia.org/w/index.php?title=Huffman_coding&action=edit&section=12)\]

Many variations of Huffman coding exist,<sup>[\[8\]](http://en.wikipedia.org/wiki/Huffman_coding#cite_note-8)</sup> some of which use a Huffman-like algorithm, and others of which find optimal prefix codes (while, for example, putting different restrictions on the output). Note that, in the latter case, the method need not be Huffman-like, and, indeed, need not even be [polynomial time](https://en.wikipedia.org/wiki/Polynomial_time).

### *n*-ary Huffman coding

\[
[edit](http://en.wikipedia.org/w/index.php?title=Huffman_coding&action=edit&section=13)\]

The ***n*-ary Huffman** algorithm uses an alphabet of size *n*, typically {0, 1, ..., n-1}, to encode messages and build an *n*-ary tree. This approach was considered by Huffman in his original paper. The same algorithm applies as for binary () codes, but instead of combining the two least likely symbols, the *n* least likely symbols are grouped together.

Note that for *n* > 2, not all sets of source words can properly form a complete *n*-ary tree for Huffman coding. In these cases, additional placeholder symbols with 0 probability may need to be added. This is because the structure of the tree needs to repeatedly join *n* branches into one - also known as an "*n* to 1" combination. For binary coding, this is a "2 to 1" combination, which works with any number of symbols. For *n*-ary coding, a complete tree is only possible when the total number of symbols (real + placeholders) leaves a remainder of 1 when divided by (n-1).[\[1\]](http://en.wikipedia.org/wiki/Huffman_coding#cite_note-:0-1)

### Adaptive Huffman coding

\[
[edit](http://en.wikipedia.org/w/index.php?title=Huffman_coding&action=edit&section=14)\]

A variation called **[adaptive Huffman coding](https://en.wikipedia.org/wiki/Adaptive_Huffman_coding)** involves calculating the probabilities dynamically based on recent actual frequencies in the sequence of source symbols, and changing the coding tree structure to match the updated probability estimates. It is used rarely in practice, since the cost of updating the tree makes it slower than optimized [adaptive arithmetic coding](https://en.wikipedia.org/wiki/Arithmetic_coding#Adaptive_arithmetic_coding), which is more flexible and has better compression.<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>

### Huffman template algorithm

\[
[edit](http://en.wikipedia.org/w/index.php?title=Huffman_coding&action=edit&section=15)\]

Most often, the weights used in implementations of Huffman coding represent numeric probabilities, but the algorithm given above does not require this; it requires only that the weights form a [totally ordered](https://en.wikipedia.org/wiki/Total_order) [commutative monoid](https://en.wikipedia.org/wiki/Monoid#Commutative_monoid), meaning a way to order weights and to add them. The **Huffman template algorithm** enables one to use any kind of weights (costs, frequencies, pairs of weights, non-numerical weights) and one of many combining methods (not just addition). Such algorithms can solve other minimization problems, such as minimizing , a problem first applied to circuit design.

### Length-limited Huffman coding/minimum variance Huffman coding

\[
[edit](http://en.wikipedia.org/w/index.php?title=Huffman_coding&action=edit&section=16)\]

**Length-limited Huffman coding** is a variant where the goal is still to achieve a minimum weighted path length, but there is an additional restriction that the length of each codeword must be less than a given constant. The [package-merge algorithm](https://en.wikipedia.org/wiki/Package-merge_algorithm) solves this problem with a simple [greedy](https://en.wikipedia.org/wiki/Greedy_algorithm) approach very similar to that used by Huffman's algorithm. Its time complexity is , where  is the maximum length of a codeword. No algorithm is known to solve this problem in  [or](https://en.wikipedia.org/wiki/Big_O_notation#Orders_of_common_functions)  time, unlike the presorted and unsorted conventional Huffman problems, respectively.

### Huffman coding with unequal letter costs

\[
[edit](http://en.wikipedia.org/w/index.php?title=Huffman_coding&action=edit&section=17)\]

In the standard Huffman coding problem, it is assumed that each symbol in the set that the code words are constructed from has an equal cost to transmit: a code word whose length is *N* digits will always have a cost of *N*, no matter how many of those digits are 0s, how many are 1s, etc. When working under this assumption, minimizing the total cost of the message and minimizing the total number of digits are the same thing.

*Huffman coding with unequal letter costs* is the generalization without this assumption: the letters of the encoding alphabet may have non-uniform lengths, due to characteristics of the transmission medium. An example is the encoding alphabet of [Morse code](https://en.wikipedia.org/wiki/Morse_code), where a 'dash' takes longer to send than a 'dot', and therefore the cost of a dash in transmission time is higher. The goal is still to minimize the weighted average codeword length, but it is no longer sufficient just to minimize the number of symbols used by the message. No algorithm is known to solve this in the same manner or with the same efficiency as conventional Huffman coding. [Richard M. Karp](https://en.wikipedia.org/wiki/Richard_M._Karp) formulated the problem as an [integer program](https://en.wikipedia.org/wiki/Integer_programming) and solved it using cutting-plane methods, without a polynomial-time guarantee.[\[9\]](http://en.wikipedia.org/wiki/Huffman_coding#cite_note-9)<sup>[\[10\]](http://en.wikipedia.org/wiki/Huffman_coding#cite_note-GolinRote1998-10)</sup> For integer letter costs, Mordecai J. Golin and Günter Rote gave a [dynamic programming](https://en.wikipedia.org/wiki/Dynamic_programming) algorithm whose running time is  for n symbols and largest letter cost C. This bound is polynomial when the costs are fixed constants, but not when they are part of the input.<sup>[\[10\]](http://en.wikipedia.org/wiki/Huffman_coding#cite_note-GolinRote1998-10)</sup> For arbitrary letter costs there is a [polynomial-time approximation scheme](https://en.wikipedia.org/wiki/Polynomial-time_approximation_scheme). In 2012, its authors noted that it was unknown whether the problem can be solved exactly in polynomial time or is [NP-hard](https://en.wikipedia.org/wiki/NP-hardness).[\[11\]](http://en.wikipedia.org/wiki/Huffman_coding#cite_note-GMY2012-11)

### Optimal alphabetic binary trees (Hu–Tucker coding)

\[
[edit](http://en.wikipedia.org/w/index.php?title=Huffman_coding&action=edit&section=18)\]

In the standard Huffman coding problem, it is assumed that any codeword can correspond to any input symbol. In the alphabetic version, the alphabetic order of inputs and outputs must be identical. Thus, for example,  could not be assigned code , but instead should be assigned either  or . This is also known as the **Hu–Tucker** problem, after [T. C. Hu](https://en.wikipedia.org/wiki/T._C._Hu) and [Alan Tucker](https://en.wikipedia.org/wiki/Alan_Tucker), the authors of the paper presenting the first [-time](https://en.wikipedia.org/wiki/Time_complexity#Quasilinear_time) solution to this optimal binary alphabetic problem,<sup>[\[12\]](http://en.wikipedia.org/wiki/Huffman_coding#cite_note-12)</sup> which has some similarities to Huffman algorithm, but is not a variation of this algorithm. A later method, the [Garsia–Wachs algorithm](https://en.wikipedia.org/wiki/Garsia–Wachs_algorithm) of [Adriano Garsia](https://en.wikipedia.org/wiki/Adriano_Garsia) and [Michelle L. Wachs](https://en.wikipedia.org/wiki/Michelle_L._Wachs) (1977), uses simpler logic to perform the same comparisons in the same total time bound. These optimal alphabetic binary trees are often used as [binary search trees](https://en.wikipedia.org/wiki/Binary_search_tree).[\[13\]](http://en.wikipedia.org/wiki/Huffman_coding#cite_note-13)

### The canonical Huffman code

\[
[edit](http://en.wikipedia.org/w/index.php?title=Huffman_coding&action=edit&section=19)\]

If weights corresponding to the alphabetically ordered inputs are in numerical order, the Huffman code has the same lengths as the optimal alphabetic code, which can be found from calculating these lengths, rendering Hu–Tucker coding unnecessary. The code resulting from numerically (re-)ordered input is sometimes called the *canonical Huffman code* and is often the code used in practice, due to ease of encoding/decoding. The technique for finding this code is sometimes called **Huffman–Shannon–Fano coding**, since it is optimal like Huffman coding, but alphabetic in weight probability, like [Shannon–Fano coding](https://en.wikipedia.org/wiki/Shannon–Fano_coding). The Huffman–Shannon–Fano code corresponding to the example is , which, having the same codeword lengths as the original solution, is also optimal. But in *canonical Huffman code*, the result is .

## Applications

\[
[edit](http://en.wikipedia.org/w/index.php?title=Huffman_coding&action=edit&section=20)\]

[Arithmetic coding](https://en.wikipedia.org/wiki/Arithmetic_coding) and Huffman coding produce equivalent results — achieving entropy — when every symbol has a probability of the form 1/2<sup>*k*</sup>.  In other circumstances, arithmetic coding can offer better compression than Huffman coding because — intuitively — its "code words" can have effectively non-integer bit lengths, whereas code words in prefix codes such as Huffman codes can only have an integer number of bits. Therefore, a code word of length *k* only optimally matches a symbol of probability 1/2<sup>*k*</sup> and other probabilities are not represented optimally; whereas the code word length in arithmetic coding can be made to exactly match the true probability of the symbol.  This difference is especially striking for small alphabet sizes.<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>

Prefix codes nevertheless remain in wide use because of their simplicity, high speed, and [lack of patent coverage](https://en.wikipedia.org/wiki/Arithmetic_coding#History_and_patents).  They are often used as a "back-end" to other compression methods.  [Deflate](https://en.wikipedia.org/wiki/Deflate) ([PKZIP](https://en.wikipedia.org/wiki/PKZIP)'s algorithm) and multimedia [codecs](https://en.wikipedia.org/wiki/Codec) such as [JPEG](https://en.wikipedia.org/wiki/JPEG) and [MP3](https://en.wikipedia.org/wiki/MP3) have a front-end model and [quantization](<https://en.wikipedia.org/wiki/Quantization_(signal_processing)>) followed by the use of prefix codes; these are often called "Huffman codes" even though most applications use pre-defined variable-length codes rather than codes designed using Huffman's algorithm.

## References

\[
[edit](http://en.wikipedia.org/w/index.php?title=Huffman_coding&action=edit&section=21)\]

[Huffman coding](https://commons.wikimedia.org/wiki/Category:Huffman%20coding).

1. [1](http://en.wikipedia.org/wiki/Huffman_coding#cite_ref-:0_1-0) [2](http://en.wikipedia.org/wiki/Huffman_coding#cite_ref-:0_1-1) [Huffman, D.](https://en.wikipedia.org/wiki/David_A._Huffman) (1952). ["A Method for the Construction of Minimum-Redundancy Codes"](http://compression.ru/download/articles/huff/huffman_1952_minimum-redundancy-codes.pdf) (PDF). *[Proceedings of the IRE](https://en.wikipedia.org/wiki/Proceedings_of_the_IRE)*. **40** (9): 1098–1101. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/JRPROC.1952.273898](https://doi.org/10.1109%2FJRPROC.1952.273898).
2. [1](http://en.wikipedia.org/wiki/Huffman_coding#cite_ref-vlw_2-0) [2](http://en.wikipedia.org/wiki/Huffman_coding#cite_ref-vlw_2-1) [Van Leeuwen, Jan](<https://en.wikipedia.org/wiki/Jan_van_Leeuwen_(computer_scientist)>) (1976). ["On the construction of Huffman trees"](http://www.staff.science.uu.nl/~leeuw112/huffman.pdf) (PDF). *ICALP*: 382–410. Retrieved 2014-02-20.
3. [↑](http://en.wikipedia.org/wiki/Huffman_coding#cite_ref-LiDrew2014_3-0) Ze-Nian Li; Mark S. Drew; Jiangchuan Liu (2014-04-09). [*Fundamentals of Multimedia*](https://books.google.com/books?id=R6vBBAAAQBAJ). Springer Science & Business Media. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-3-319-05290-8](https://en.wikipedia.org/wiki/Special:BookSources/978-3-319-05290-8).
4. [↑](http://en.wikipedia.org/wiki/Huffman_coding#cite_ref-4) Huffman, Ken (1991). ["Profile: David A. Huffman: Encoding the "Neatness" of Ones and Zeroes"](http://www.huffmancoding.com/my-uncle/scientific-american). *[Scientific American](https://en.wikipedia.org/wiki/Scientific_American)*: 54–58.
5. [↑](http://en.wikipedia.org/wiki/Huffman_coding#cite_ref-kleinberg&Tardos_5-0) Kleinberg, Jon; Tardos, Éva (2005-03-16). [*Algorithm Design*](https://www.pearson.com/en-us/subject-catalog/p/algorithm-design/P200000003259/9780137546350) (1 ed.). [Pearson Education](https://en.wikipedia.org/wiki/Pearson_Education). p. 165. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-321-29535-4](https://en.wikipedia.org/wiki/Special:BookSources/978-0-321-29535-4). Retrieved 2025-01-26.
6. [↑](http://en.wikipedia.org/wiki/Huffman_coding#cite_ref-6) Gribov, Alexander (2017-04-10). "Optimal Compression of a Polyline with Segments and Arcs". [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1604.07476](https://arxiv.org/abs/1604.07476) \[[cs.CG](https://arxiv.org/archive/cs.CG)\].
7. [↑](http://en.wikipedia.org/wiki/Huffman_coding#cite_ref-7) Gallager, R.G.; van Voorhis, D.C. (1975). "Optimal source codes for geometrically distributed integer alphabets". *[IEEE Transactions on Information Theory](https://en.wikipedia.org/wiki/IEEE_Transactions_on_Information_Theory)*. **21** (2): 228–230. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/TIT.1975.1055357](https://doi.org/10.1109%2FTIT.1975.1055357).
8. [↑](http://en.wikipedia.org/wiki/Huffman_coding#cite_ref-8) Abrahams, J. (1997-06-11). "Code and parse trees for lossless source encoding". *Proceedings. Compression and Complexity of SEQUENCES 1997 (Cat. No.97TB100171)*. Division of Mathematics, Computer & Information Sciences, [Office of Naval Research](https://en.wikipedia.org/wiki/Office_of_Naval_Research) (ONR). Salerno: [IEEE](https://en.wikipedia.org/wiki/IEEE). pp. 145–171. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/SEQUEN.1997.666911](https://doi.org/10.1109%2FSEQUEN.1997.666911). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-8186-8132-2](https://en.wikipedia.org/wiki/Special:BookSources/0-8186-8132-2). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [124587565](https://api.semanticscholar.org/CorpusID:124587565). `{{`[cite book](https://en.wikipedia.org/wiki/Template:Cite_book)}}
: More than one of `|location=` and `|publication-place=` specified ([help](https://en.wikipedia.org/wiki/Help:CS1_errors#redundant_parameters))
9. [↑](http://en.wikipedia.org/wiki/Huffman_coding#cite_ref-9) [Karp, Richard M.](https://en.wikipedia.org/wiki/Richard_M._Karp) (January 1961). "Minimum-redundancy coding for the discrete noiseless channel". *IRE Transactions on Information Theory*. **7** (1): 27–38. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/TIT.1961.1057615](https://doi.org/10.1109%2FTIT.1961.1057615).
10. [1](http://en.wikipedia.org/wiki/Huffman_coding#cite_ref-GolinRote1998_10-0) [2](http://en.wikipedia.org/wiki/Huffman_coding#cite_ref-GolinRote1998_10-1) Golin, Mordecai J.; Rote, Günter (September 1998). ["A dynamic programming algorithm for constructing optimal prefix-free codes with unequal letter costs"](https://cse.hkust.edu.hk/~golin/pubs/Huffman2.pdf) (PDF). *IEEE Transactions on Information Theory*. **44** (5): 1770–1781. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/18.705558](https://doi.org/10.1109%2F18.705558).
11. [↑](http://en.wikipedia.org/wiki/Huffman_coding#cite_ref-GMY2012_11-0) Golin, Mordecai J.; [Mathieu, Claire](https://en.wikipedia.org/wiki/Claire_Mathieu); Young, Neal E. (2012). ["Huffman coding with letter costs: a linear-time approximation scheme"](https://www.cs.ucr.edu/~neal/publication/Golin12Huffman.pdf) (PDF). *SIAM Journal on Computing*. **41** (3): 684–713. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1137/100794092](https://doi.org/10.1137%2F100794092).
12. [↑](http://en.wikipedia.org/wiki/Huffman_coding#cite_ref-12) [Hu, T. C.](https://en.wikipedia.org/wiki/T._C._Hu); [Tucker, A. C.](https://en.wikipedia.org/wiki/Alan_Tucker) (1971). "Optimal Computer Search Trees and Variable-Length Alphabetical Codes". *SIAM Journal on Applied Mathematics*. **21** (4): 514. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1137/0121057](https://doi.org/10.1137%2F0121057). [JSTOR](<https://en.wikipedia.org/wiki/JSTOR_(identifier)>) [2099603](https://www.jstor.org/stable/2099603).
13. [↑](http://en.wikipedia.org/wiki/Huffman_coding#cite_ref-13) [Knuth, Donald E.](https://en.wikipedia.org/wiki/Donald_Knuth) (1998), "Algorithm G (Garsia–Wachs algorithm for optimum binary trees)", *The Art of Computer Programming, Vol. 3: Sorting and Searching* (2nd ed.), Addison–Wesley, pp. 451–453. See also History and bibliography, pp. 453–454.

## Bibliography

\[
[edit](http://en.wikipedia.org/w/index.php?title=Huffman_coding&action=edit&section=22)\]

- [Thomas H. Cormen](https://en.wikipedia.org/wiki/Thomas_H._Cormen), [Charles E. Leiserson](https://en.wikipedia.org/wiki/Charles_E._Leiserson), [Ronald L. Rivest](https://en.wikipedia.org/wiki/Ronald_L._Rivest), and [Clifford Stein](https://en.wikipedia.org/wiki/Clifford_Stein). *[Introduction to Algorithms](https://en.wikipedia.org/wiki/Introduction_to_Algorithms)*, Second Edition. MIT Press and McGraw-Hill, 2001. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-262-03293-7](https://en.wikipedia.org/wiki/Special:BookSources/0-262-03293-7). Section 16.3, pp. 385–392.

## External links

\[
[edit](http://en.wikipedia.org/w/index.php?title=Huffman_coding&action=edit&section=23)\]
