---
source_url: http://en.wikipedia.org/wiki/Suffix_tree
ingested: 2026-12-28
kind: web-capture
title: "Suffix tree"
sha256: d63962217dd1ee04d7b98c1ecb84f8a37e7459074fc01a58a5e68da77854d573
---
# Suffix tree

In [computer science](https://en.wikipedia.org/wiki/Computer_science), a **suffix tree** (also called **PAT tree** or, in an earlier form, **position tree**) is a compressed [trie](https://en.wikipedia.org/wiki/Trie) containing all the [suffixes](<https://en.wikipedia.org/wiki/Suffix_(computer_science)>) of the given text as their keys and positions in the text as their values. Suffix trees allow particularly fast implementations of many important string operations.

The construction of such a tree for the string  takes time and space linear in the length of . Once constructed, several operations can be performed quickly, such as locating a [substring](https://en.wikipedia.org/wiki/Substring) in , locating a substring if a certain number of mistakes are allowed, and locating matches for a [regular expression](https://en.wikipedia.org/wiki/Regular_expression) pattern. Suffix trees also provided one of the first linear-time solutions for the [longest common substring problem](https://en.wikipedia.org/wiki/Longest_common_substring_problem).<sup>[\[2\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-2)</sup> These speedups come at a cost: storing a string's suffix tree typically requires significantly more space than storing the string itself.

## History

\[
[edit](http://en.wikipedia.org/w/index.php?title=Suffix_tree&action=edit&section=1)\]

The concept was first introduced by [Weiner (1973)](http://en.wikipedia.org/wiki/Suffix_tree#CITEREFWeiner1973).
Rather than the suffix , Weiner stored in his trie<sup>[\[3\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-3)</sup> the *prefix identifier* for each position, that is, the shortest string starting at  and occurring only once in . His *Algorithm D* takes an uncompressed<sup>[\[4\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-4)</sup> trie for  and extends it into a trie for . This way, starting from the trivial trie for , a trie for  can be built by  successive calls to Algorithm D; however, the overall run time is . Weiner's *Algorithm B* maintains several auxiliary data structures, to achieve an overall run time linear in the size of the constructed trie. The latter can still be  nodes, e.g. for  Weiner's *Algorithm C* finally uses compressed tries to achieve linear overall storage size and run time.[\[5\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-5)[Donald Knuth](https://en.wikipedia.org/wiki/Donald_Knuth) subsequently characterized the latter as "Algorithm of the Year 1973" according to his student [Vaughan Pratt](https://en.wikipedia.org/wiki/Vaughan_Pratt).<sup>\[*[original research?](https://en.wikipedia.org/wiki/Wikipedia:No_original_research)*\]</sup><sup>[\[6\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-FOOTNOTEGiegerichKurtz1997-6)</sup>
The text book [Aho, Hopcroft & Ullman (1974](http://en.wikipedia.org/wiki/Suffix_tree#CITEREFAhoHopcroftUllman1974), Sect.9.5) reproduced Weiner's results in a simplified and more elegant form, introducing the term *position tree*.

[McCreight (1976)](http://en.wikipedia.org/wiki/Suffix_tree#CITEREFMcCreight1976) was the first to build a (compressed) trie of all suffixes of . Although the suffix starting at  is usually longer than the prefix identifier, their path representations in a compressed trie do not differ in size. On the other hand, McCreight could dispense with most of Weiner's auxiliary data structures; only suffix links remained.

[Ukkonen (1995)](http://en.wikipedia.org/wiki/Suffix_tree#CITEREFUkkonen1995) further simplified the construction.<sup>[\[6\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-FOOTNOTEGiegerichKurtz1997-6)</sup> He provided the first online-construction of suffix trees, now known as [Ukkonen's algorithm](https://en.wikipedia.org/wiki/Ukkonen's_algorithm), with running time that matched the then fastest algorithms.
These algorithms are all linear-time for a constant-size alphabet, and have worst-case running time of  in general.

[Farach (1997)](http://en.wikipedia.org/wiki/Suffix_tree#CITEREFFarach1997) gave the first suffix tree construction algorithm that is optimal for all alphabets.  In particular, this is the first linear-time algorithm 
for strings drawn from an alphabet of integers in a polynomial range.  Farach's algorithm has become the basis for new algorithms for constructing both suffix trees and [suffix arrays](https://en.wikipedia.org/wiki/Suffix_array), for example, in external memory, compressed, succinct, etc.

## Definition

\[
[edit](http://en.wikipedia.org/w/index.php?title=Suffix_tree&action=edit&section=2)\]

The suffix tree for the string  of length  is defined as a tree such that:[\[7\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-7)

1. The tree has exactly n leaves numbered from to .
2. Except for the root, every [internal node](<https://en.wikipedia.org/wiki/Tree_(data_structure)#Terminology>) has at least two children.
3. Each edge is labelled with a non-empty substring of .
4. No two edges starting out of a node can have string-labels beginning with the same character.
5. The string obtained by concatenating all the string-labels found on the path from the root to leaf spells out suffix , for from to .

If a suffix of  is also the prefix of another suffix, such a tree does not exist for the string. For example, in the string *abcbc*, the suffix *bc* is also a prefix of the suffix *bcbc*. In such a case, the path spelling out *bc* will not end in a leaf, violating the fifth rule. To fix this problem,  is padded with a terminal symbol not seen in the string (usually denoted `$`). This ensures that no suffix is a prefix of another, and that there will be  leaf nodes, one for each of the  suffixes of .<sup>[\[8\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-8)</sup> Since all internal non-root nodes are branching, there can be at most  such nodes, and  nodes in total ( leaves,  internal non-root nodes, 1 root).

**Suffix links** are a key feature for older linear-time construction algorithms, although most newer algorithms, which are based on [Farach's algorithm](https://en.wikipedia.org/wiki/Farach's_algorithm?action=edit&redlink=1), dispense with suffix links. In a complete suffix tree, all internal non-root nodes have a suffix link to another internal node. If the path from the root to a node spells the string , where  is a single character and  is a string (possibly empty), it has a suffix link to the internal node representing . See for example the suffix link from the node for `ANA` to the node for `NA` in the figure above. Suffix links are also used in some algorithms running on the tree.

A [generalized suffix tree](https://en.wikipedia.org/wiki/Generalized_suffix_tree) is a suffix tree made for a set of strings instead of a single string. It represents all suffixes from this set of strings. Each string must be terminated by a different termination symbol.

## Functionality

\[
[edit](http://en.wikipedia.org/w/index.php?title=Suffix_tree&action=edit&section=3)\]

A suffix tree for a string  of length  can be built in  time, if the letters come from an alphabet of integers in a polynomial range (in particular, this is true for constant-sized alphabets).<sup>[\[9\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-FOOTNOTEFarach1997-9)</sup>
For larger alphabets, the running time is dominated by first [sorting](https://en.wikipedia.org/wiki/Sorting_algorithm) the letters to bring them into a range of size ; in general, this takes  time.
The costs below are given under the assumption that the alphabet is constant.

Assume that a suffix tree has been built for the string  of length , or that a [generalised suffix tree](https://en.wikipedia.org/wiki/Generalised_suffix_tree) has been built for the set of strings  of total length .
You can:

- Search for strings:
  - Check if a string  of length  is a substring in  time.<sup>[\[10\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-10)</sup>
  - Find the first occurrence of the patterns of total length as substrings in time.
  - Find all  occurrences of the patterns  of total length  as substrings in  time.<sup>[\[11\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-11)</sup>
  - Search for a [regular expression](https://en.wikipedia.org/wiki/Regular_expression) *P* in time expected [sublinear](https://en.wikipedia.org/wiki/Sublinear_time_algorithm) in .<sup>[\[12\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-FOOTNOTEBaeza-YatesGonnet1996-12)</sup>
  - Find for each suffix of a pattern , the length of the longest match between a prefix of  and a substring in  in  time.<sup>[\[13\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-13)</sup> This is termed the **matching statistics** for .
- Find properties of the strings:
  - Find the [longest common substrings](https://en.wikipedia.org/wiki/Longest_common_substring_problem) of the string  and  in  time.<sup>[\[14\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-14)</sup>
  - Find all [maximal pairs](https://en.wikipedia.org/wiki/Maximal_pair), maximal repeats or supermaximal repeats in  time.<sup>[\[15\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-15)</sup>
  - Find the [Lempel–Ziv](https://en.wikipedia.org/wiki/Lempel–Ziv) decomposition in  time.<sup>[\[16\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-16)</sup>
  - Find the [longest repeated substrings](https://en.wikipedia.org/wiki/Longest_repeated_substring_problem) in  time.<sup>[\[17\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-17)</sup>
  - Find the most frequently occurring substrings of a minimum length in  time.<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>
  - Find the shortest strings from  that do not occur in , in  time, if there are  such strings.<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>
  - Find the shortest substrings occurring only once in  time.<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>
  - Find, for each , the shortest substrings of  not occurring elsewhere in  in  time.<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>

The suffix tree can be prepared for constant time [lowest common ancestor](https://en.wikipedia.org/wiki/Lowest_common_ancestor) retrieval between nodes in  time.<sup>[\[18\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-18)</sup> One can then also:

- Find the longest common prefix between the suffixes  and  in .<sup>[\[19\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-19)</sup>
- Search for a pattern *P* of length *m* with at most *k* mismatches in  time, where *z* is the number of hits.<sup>[\[20\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-20)</sup>
- Find all  maximal [palindromes](https://en.wikipedia.org/wiki/Palindrome) in ,<sup>[\[21\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-21)</sup> or  time if gaps of length  are allowed, or  if  mismatches are allowed.<sup>[\[22\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-22)</sup>
- Find all  [tandem repeats](https://en.wikipedia.org/wiki/Tandem_repeats) in , and *k*-mismatch tandem repeats in .<sup>[\[23\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-23)</sup>
- Find the [longest common substrings](https://en.wikipedia.org/wiki/Longest_common_substring_problem) to at least  strings in  for  in  time.<sup>[\[24\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-24)</sup>
- Find the [longest palindromic substring](https://en.wikipedia.org/wiki/Longest_palindromic_substring) of a given string (using the generalized suffix tree of the string and its reverse) in linear time.<sup>[\[25\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-25)</sup>

## Applications

\[
[edit](http://en.wikipedia.org/w/index.php?title=Suffix_tree&action=edit&section=4)\]

Suffix trees can be used to solve a large number of string problems that occur in text-editing, free-text search, [computational biology](https://en.wikipedia.org/wiki/Computational_biology) and other application areas.<sup>[\[26\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-allisons-26)</sup> Primary applications include:[\[26\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-allisons-26)

- [String search](https://en.wikipedia.org/wiki/String_search#Index_methods), in *O*(*m*) complexity, where *m* is the length of the sub-string (but with initial *O*(*n*) time required to build the suffix tree for the string)
- Finding the longest repeated substring
- Finding the longest common substring
- Finding the longest [palindrome](https://en.wikipedia.org/wiki/Palindrome) in a string

Suffix trees are often used in [bioinformatics](https://en.wikipedia.org/wiki/Bioinformatics) applications, searching for patterns in [DNA](https://en.wikipedia.org/wiki/DNA) or [protein](https://en.wikipedia.org/wiki/Protein) sequences (which can be viewed as long strings of characters). The ability to search efficiently with mismatches might be considered their greatest strength. Suffix trees are also used in [data compression](https://en.wikipedia.org/wiki/Data_compression); they can be used to find repeated data, and can be used for the sorting stage of the [Burrows–Wheeler transform](https://en.wikipedia.org/wiki/Burrows–Wheeler_transform). Variants of the [LZW](https://en.wikipedia.org/wiki/LZW) compression schemes use suffix trees ([LZSS](https://en.wikipedia.org/wiki/LZSS)). A suffix tree is also used in [suffix tree clustering](https://en.wikipedia.org/wiki/Suffix_tree_clustering), a [data clustering](https://en.wikipedia.org/wiki/Data_clustering) algorithm used in some search engines.[\[27\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-27)

## Implementation

\[
[edit](http://en.wikipedia.org/w/index.php?title=Suffix_tree&action=edit&section=5)\]

If each node and edge can be represented in  space, the entire tree can be represented in  space. The total length of all the strings on all of the edges in the tree is , but each edge can be stored as the position and length of a substring of S, giving a total space usage of  computer words. The worst-case space usage of a suffix tree is seen with a [fibonacci word](https://en.wikipedia.org/wiki/Fibonacci_word), giving the full  nodes.

An important choice when making a suffix tree implementation is the parent-child relationships between nodes. The most common is using [linked lists](https://en.wikipedia.org/wiki/Linked_list) called **sibling lists**. Each node has a pointer to its first child, and to the next node in the child list it is a part of. Other implementations with efficient running time properties use [hash maps](https://en.wikipedia.org/wiki/Hash_map), sorted or unsorted [arrays](https://en.wikipedia.org/wiki/Array_data_structure) (with [array doubling](https://en.wikipedia.org/wiki/Dynamic_array)), or [balanced search trees](https://en.wikipedia.org/wiki/Self-balancing_binary_search_tree). We are interested in:

- The cost of finding the child on a given character.
- The cost of inserting a child.
- The cost of enlisting all children of a node (divided by the number of children in the table below).

Let σ be the size of the alphabet. Then you have the following costs:<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>

|  | Lookup | Insertion | Traversal | 
|---|---|---|---|
| Sibling lists / unsorted arrays | *O*(*σ*) | Θ(1) | Θ(1) | 
| Bitwise sibling trees | *O*(log *σ*) | Θ(1) | Θ(1) | 
| Hash maps | Θ(1) | Θ(1) | *O*(*σ*) | 
| Balanced search tree | *O*(log *σ*) | *O*(log *σ*) | *O*(1) | 
| Sorted arrays | *O*(log *σ*) | *O*(*σ*) | *O*(1) | 
| Hash maps + sibling lists | *O*(1) | *O*(1) | *O*(1) | 

The insertion cost is amortised, and that the costs for hashing are given for perfect hashing.

The large amount of information in each edge and node makes the suffix tree very expensive, consuming about 10 to 20 times the memory size of the source text in good implementations. The [suffix array](https://en.wikipedia.org/wiki/Suffix_array) reduces this requirement to a factor of 8 (for array including [LCP](https://en.wikipedia.org/wiki/LCP_array) values built within 32-bit address space and 8-bit characters.) This factor depends on the properties and may reach 2 with usage of 4-byte wide characters (needed to contain any symbol in some [UNIX-like](https://en.wikipedia.org/wiki/UNIX-like) systems, see [wchar\_t](https://en.wikipedia.org/wiki/Wchar_t)) on 32-bit systems.<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup> Researchers have continued to find smaller indexing structures.

## Parallel construction

\[
[edit](http://en.wikipedia.org/w/index.php?title=Suffix_tree&action=edit&section=6)\]

Various parallel algorithms to speed up suffix tree construction have been proposed.[\[28\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-FOOTNOTEApostolicoIliopoulosLandauSchieber1988-28)[\[29\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-FOOTNOTEHariharan1994-29)[\[30\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-FOOTNOTESahinalpVishkin1994-30)[\[31\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-FOOTNOTEFarachMuthukrishnan1996-31)<sup>[\[32\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-FOOTNOTEIliopoulosRytter2004-32)</sup>
Recently, a practical parallel algorithm for suffix tree construction with  [work](https://en.wikipedia.org/wiki/Analysis_of_parallel_algorithms) (sequential time) and  [span](https://en.wikipedia.org/wiki/Analysis_of_parallel_algorithms) has been developed. The algorithm achieves good parallel scalability on shared-memory multicore machines and can index the [human genome](https://en.wikipedia.org/wiki/Human_genome) – approximately 3[GB](https://en.wikipedia.org/wiki/Gigabyte) – in under 3 minutes using a 40-core machine.[\[33\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-FOOTNOTEShunBlelloch2014-33)

## External construction

\[
[edit](http://en.wikipedia.org/w/index.php?title=Suffix_tree&action=edit&section=7)\]

Though linear, the memory usage of a suffix tree is significantly higher than the actual size of the sequence collection. For a large text, construction may require external memory approaches.

There are theoretical results for constructing suffix trees in external
memory.
The algorithm by [Farach-Colton, Ferragina & Muthukrishnan (2000)](http://en.wikipedia.org/wiki/Suffix_tree#CITEREFFarach-ColtonFerraginaMuthukrishnan2000)
is theoretically optimal, with an I/O complexity equal to that of sorting.
However the overall intricacy of this algorithm has prevented, so far, its
practical implementation.[\[34\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-FOOTNOTESmyth2003-34)

On the other hand, there have been practical works for constructing
disk-based suffix trees
which scale to (few) GB/hours.
The state of the art methods are TDD,<sup>[\[35\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-tdd-35)</sup>
TRELLIS,<sup>[\[36\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-trellis-36)</sup>
DiGeST,<sup>[\[37\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-digest-37)</sup>
and
B<sup>2</sup>ST.[\[38\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-b2st-38)

TDD and TRELLIS scale up to the entire human genome resulting in a disk-based suffix tree of a size in the tens of gigabytes.[\[35\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-tdd-35)<sup>[\[36\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-trellis-36)</sup> However, these methods cannot handle efficiently collections of sequences exceeding 3 GB.<sup>[\[37\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-digest-37)</sup>  DiGeST performs significantly better and is able to handle collections of sequences in the order of 6 GB in about 6 hours.[\[37\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-digest-37)

All these methods can efficiently build suffix trees for the case when the
tree does not fit in main memory,
but the input does.
The most recent method, B<sup>2</sup>ST,<sup>[\[38\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-b2st-38)</sup> scales to handle
inputs that do not fit in main memory. ERA  is a recent parallel suffix tree construction method that is significantly faster. ERA can index the entire human genome in 19 minutes on an 8-core desktop computer with 16 GB RAM. On a simple Linux cluster with 16 nodes (4 GB RAM per node), ERA can index the entire human genome in less than 9 minutes.[\[39\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-FOOTNOTEMansourAllamSkiadopoulosKalnis2011-39)

## See also

\[
[edit](http://en.wikipedia.org/w/index.php?title=Suffix_tree&action=edit&section=8)\]

## Notes

\[
[edit](http://en.wikipedia.org/w/index.php?title=Suffix_tree&action=edit&section=9)\]

1. [↑](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-1) Donald E. Knuth; James H. Morris; Vaughan R. Pratt (Jun 1977). ["Fast Pattern Matching in Strings"](https://www.cs.jhu.edu/~misha/ReadingSeminar/Papers/Knuth77.pdf) (PDF). *SIAM Journal on Computing*. **6** (2): 323–350. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1137/0206024](https://doi.org/10.1137%2F0206024). Here: p.339 bottom.
2. [↑](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-2) [Knuth](https://en.wikipedia.org/wiki/Donald_Knuth) conjectured in 1970 that the problem could not be solved in linear time.<sup>[\[1\]](http://en.wikipedia.org/wiki/Suffix_tree#cite_note-1)</sup> In 1973, this was refuted by Weiner's suffix-tree algorithm [Weiner (1973)](http://en.wikipedia.org/wiki/Suffix_tree#CITEREFWeiner1973).
3. [↑](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-3) This term is used here to distinguish Weiner's precursor data structures from proper suffix trees as defined [above](http://en.wikipedia.org/wiki/Suffix_tree#Definition) and unconsidered before [McCreight (1976)](http://en.wikipedia.org/wiki/Suffix_tree#CITEREFMcCreight1976).
4. [↑](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-4) i.e., with each branch labelled by a single character
5. [↑](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-5) See [File:WeinerB aaaabbbbaaaabbbb.gif](https://en.wikipedia.org/wiki/File:WeinerB_aaaabbbbaaaabbbb.gif) and [File:WeinerC aaaabbbbaaaabbbb.gif](https://en.wikipedia.org/wiki/File:WeinerC_aaaabbbbaaaabbbb.gif) for an uncompressed example tree and its compressed correspondant.
6. [1](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-FOOTNOTEGiegerichKurtz1997_6-0) [2](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-FOOTNOTEGiegerichKurtz1997_6-1) [Giegerich & Kurtz (1997)](http://en.wikipedia.org/wiki/Suffix_tree#CITEREFGiegerichKurtz1997).
7. [↑](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-7) [Gusfield (1999)](http://en.wikipedia.org/wiki/Suffix_tree#CITEREFGusfield1999), p.90.
8. [↑](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-8) [Gusfield (1999)](http://en.wikipedia.org/wiki/Suffix_tree#CITEREFGusfield1999), p.90-91.
9. [↑](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-FOOTNOTEFarach1997_9-0) [Farach (1997)](http://en.wikipedia.org/wiki/Suffix_tree#CITEREFFarach1997).
10. [↑](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-10) [Gusfield (1999)](http://en.wikipedia.org/wiki/Suffix_tree#CITEREFGusfield1999), p.92.
11. [↑](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-11) [Gusfield (1999)](http://en.wikipedia.org/wiki/Suffix_tree#CITEREFGusfield1999), p.123.
12. [↑](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-FOOTNOTEBaeza-YatesGonnet1996_12-0) [Baeza-Yates & Gonnet (1996)](http://en.wikipedia.org/wiki/Suffix_tree#CITEREFBaeza-YatesGonnet1996).
13. [↑](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-13) [Gusfield (1999)](http://en.wikipedia.org/wiki/Suffix_tree#CITEREFGusfield1999), p.132.
14. [↑](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-14) [Gusfield (1999)](http://en.wikipedia.org/wiki/Suffix_tree#CITEREFGusfield1999), p.125.
15. [↑](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-15) [Gusfield (1999)](http://en.wikipedia.org/wiki/Suffix_tree#CITEREFGusfield1999), p.144.
16. [↑](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-16) [Gusfield (1999)](http://en.wikipedia.org/wiki/Suffix_tree#CITEREFGusfield1999), p.166.
17. [↑](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-17) Such substrings corresponds to internal nodes of maximal depth within the suffix tree, hence can be found in linear time using depth-first search.
18. [↑](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-18) [Gusfield (1999)](http://en.wikipedia.org/wiki/Suffix_tree#CITEREFGusfield1999), Chapter 8.
19. [↑](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-19) [Gusfield (1999)](http://en.wikipedia.org/wiki/Suffix_tree#CITEREFGusfield1999), p.196.
20. [↑](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-20) [Gusfield (1999)](http://en.wikipedia.org/wiki/Suffix_tree#CITEREFGusfield1999), p.200.
21. [↑](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-21) [Gusfield (1999)](http://en.wikipedia.org/wiki/Suffix_tree#CITEREFGusfield1999), p.198.
22. [↑](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-22) [Gusfield (1999)](http://en.wikipedia.org/wiki/Suffix_tree#CITEREFGusfield1999), p.201.
23. [↑](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-23) [Gusfield (1999)](http://en.wikipedia.org/wiki/Suffix_tree#CITEREFGusfield1999), p.204.
24. [↑](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-24) [Gusfield (1999)](http://en.wikipedia.org/wiki/Suffix_tree#CITEREFGusfield1999), p.205.
25. [↑](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-25) [Gusfield (1999)](http://en.wikipedia.org/wiki/Suffix_tree#CITEREFGusfield1999), pp.197–199.
26. [1](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-allisons_26-0) [2](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-allisons_26-1) Allison, L. ["Suffix Trees"](http://www.allisons.org/ll/AlgDS/Tree/Suffix/). [Archived](https://web.archive.org/web/20081013124759/http://allisons.org/ll/AlgDS/Tree/Suffix/) from the original on 2008-10-13. Retrieved 2008-10-14.
27. [↑](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-27) First introduced by [Zamir & Etzioni (1998)](http://en.wikipedia.org/wiki/Suffix_tree#CITEREFZamirEtzioni1998).
28. [↑](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-FOOTNOTEApostolicoIliopoulosLandauSchieber1988_28-0) [Apostolico et al. (1988)](http://en.wikipedia.org/wiki/Suffix_tree#CITEREFApostolicoIliopoulosLandauSchieber1988).
29. [↑](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-FOOTNOTEHariharan1994_29-0) [Hariharan (1994)](http://en.wikipedia.org/wiki/Suffix_tree#CITEREFHariharan1994).
30. [↑](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-FOOTNOTESahinalpVishkin1994_30-0) [Sahinalp & Vishkin (1994)](http://en.wikipedia.org/wiki/Suffix_tree#CITEREFSahinalpVishkin1994).
31. [↑](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-FOOTNOTEFarachMuthukrishnan1996_31-0) [Farach & Muthukrishnan (1996)](http://en.wikipedia.org/wiki/Suffix_tree#CITEREFFarachMuthukrishnan1996).
32. [↑](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-FOOTNOTEIliopoulosRytter2004_32-0) [Iliopoulos & Rytter (2004)](http://en.wikipedia.org/wiki/Suffix_tree#CITEREFIliopoulosRytter2004).
33. [↑](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-FOOTNOTEShunBlelloch2014_33-0) [Shun & Blelloch (2014)](http://en.wikipedia.org/wiki/Suffix_tree#CITEREFShunBlelloch2014).
34. [↑](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-FOOTNOTESmyth2003_34-0) [Smyth (2003)](http://en.wikipedia.org/wiki/Suffix_tree#CITEREFSmyth2003).
35. [1](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-tdd_35-0) [2](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-tdd_35-1) [Tata, Hankins & Patel (2003)](http://en.wikipedia.org/wiki/Suffix_tree#CITEREFTataHankinsPatel2003).
36. [1](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-trellis_36-0) [2](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-trellis_36-1) [Phoophakdee & Zaki (2007)](http://en.wikipedia.org/wiki/Suffix_tree#CITEREFPhoophakdeeZaki2007).
37. [1](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-digest_37-0) [2](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-digest_37-1) [3](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-digest_37-2) [Barsky et al. (2008)](http://en.wikipedia.org/wiki/Suffix_tree#CITEREFBarskyStegeThomoUpton2008).
38. [1](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-b2st_38-0) [2](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-b2st_38-1) [Barsky et al. (2009)](http://en.wikipedia.org/wiki/Suffix_tree#CITEREFBarskyStegeThomoUpton2009).
39. [↑](http://en.wikipedia.org/wiki/Suffix_tree#cite_ref-FOOTNOTEMansourAllamSkiadopoulosKalnis2011_39-0) [Mansour et al. (2011)](http://en.wikipedia.org/wiki/Suffix_tree#CITEREFMansourAllamSkiadopoulosKalnis2011).

## References

\[
[edit](http://en.wikipedia.org/w/index.php?title=Suffix_tree&action=edit&section=10)\]

- [Aho, Alfred V.](https://en.wikipedia.org/wiki/Alfred_Aho); [Hopcroft, John E.](https://en.wikipedia.org/wiki/John_Hopcroft); [Ullman, Jeffrey D.](https://en.wikipedia.org/wiki/Jeffrey_Ullman) (1974), *The Design and Analysis of Computer Algorithms*, Reading/MA: Addison-Wesley, [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[1974daca.book.....A](https://scixplorer.org/abs/1974daca.book.....A), [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-201-00029-6](https://en.wikipedia.org/wiki/Special:BookSources/0-201-00029-6).
- Apostolico, A.; Iliopoulos, C.; Landau, G. M.; Schieber, B.; Vishkin, U. (1988), ["Parallel construction of a suffix tree with applications"](http://docs.lib.purdue.edu/cgi/viewcontent.cgi?article=1617&context=cstech), *Algorithmica*, **3** (1–4): 347–365, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/bf01762122](https://doi.org/10.1007%2Fbf01762122), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [5024136](https://api.semanticscholar.org/CorpusID:5024136).
- [Baeza-Yates, Ricardo A.](https://en.wikipedia.org/wiki/Ricardo_Baeza-Yates); [Gonnet, Gaston H.](https://en.wikipedia.org/wiki/Gaston_Gonnet) (1996), "Fast text searching for regular expressions or automaton searching on tries", *[Journal of the ACM](https://en.wikipedia.org/wiki/Journal_of_the_ACM)*, **43** (6): 915–936, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/235809.235810](https://doi.org/10.1145%2F235809.235810), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [1420298](https://api.semanticscholar.org/CorpusID:1420298).
- Barsky, Marina; Stege, Ulrike; Thomo, Alex; Upton, Chris (2008), "A new method for indexing genomes using on-disk suffix trees", [*CIKM '08: Proceedings of the 17th ACM Conference on Information and Knowledge Management*](http://webhome.cs.uvic.ca/~thomo/papers/cikm08suffixtrees.pdf) (PDF), New York, NY, USA: ACM, pp. 649–658.
- Barsky, Marina; Stege, Ulrike; Thomo, Alex; Upton, Chris (2009), "Suffix trees for very large genomic sequences", [*CIKM '09: Proceedings of the 18th ACM Conference on Information and Knowledge Management*](http://csci.viu.ca/~barskym/publications/CIKMconference2008.pdf) (PDF), New York, NY, USA: ACM.
- [Farach, Martin](https://en.wikipedia.org/wiki/Martin_Farach-Colton) (1997), ["Optimal Suffix Tree Construction with Large Alphabets"](https://users.cs.utah.edu/~pandey/courses/cs6968/spring23/papers/optsuffixtree.pdf) (PDF), [*38th IEEE Symposium on Foundations of Computer Science (FOCS '97)*](https://en.wikipedia.org/wiki/Symposium_on_Foundations_of_Computer_Science), pp. 137–143.
- [Farach, Martin](https://en.wikipedia.org/wiki/Martin_Farach-Colton); [Muthukrishnan, S.](<https://en.wikipedia.org/wiki/S._Muthukrishnan_(computer_scientist)>) (1996), "Optimal Logarithmic Time Randomized Suffix Tree Construction", [*International Colloquium on Automata Languages and Programming*](https://people.cs.rutgers.edu/~farach/pubs/PRAMSuffixICALP.pdf) (PDF).
- [Farach-Colton, Martin](https://en.wikipedia.org/wiki/Martin_Farach-Colton); Ferragina, Paolo; [Muthukrishnan, S.](<https://en.wikipedia.org/wiki/S._Muthukrishnan_(computer_scientist)>) (2000), "On the sorting-complexity of suffix tree construction.", *Journal of the ACM*, **47** (6): 987–1011, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/355541.355547](https://doi.org/10.1145%2F355541.355547), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [8164822](https://api.semanticscholar.org/CorpusID:8164822).
- Giegerich, R.; Kurtz, S. (1997), ["From Ukkonen to McCreight and Weiner: A Unifying View of Linear-Time Suffix Tree Construction"](https://web.archive.org/web/20160303223209/http://europa.zbh.uni-hamburg.de/pubs/pdf/GieKur1997.pdf) (PDF), *[Algorithmica](https://en.wikipedia.org/wiki/Algorithmica)*, **19** (3): 331–353, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/PL00009177](https://doi.org/10.1007%2FPL00009177), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [18039097](https://api.semanticscholar.org/CorpusID:18039097), archived from [the original](http://europa.zbh.uni-hamburg.de/pubs/pdf/GieKur1997.pdf) (PDF) on 2016-03-03, retrieved 2012-07-13.
- Gusfield, Dan (1997), *Algorithms on Strings, Trees and Sequences: Computer Science and Computational Biology*, Cambridge University Press, [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-521-58519-8](https://en.wikipedia.org/wiki/Special:BookSources/0-521-58519-8).
- Hariharan, Ramesh (1994), "Optimal Parallel Suffix Tree Construction", [*ACM Symposium on Theory of Computing*](https://www.sciencedirect.com/science/article/pii/S0022000097914963/pdf?md5=cf7ddbddc821ab41ef268fb03f6bdbaf&pid=1-s2.0-S0022000097914963-main.pdf) (PDF), vol. 55, pp. 44–69, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1006/jcss.1997.1496](https://doi.org/10.1006%2Fjcss.1997.1496).
- Iliopoulos, Costas; Rytter, Wojciech (2004), "On Parallel Transformations of Suffix Arrays into Suffix Trees", *15th Australasian Workshop on Combinatorial Algorithms*, [CiteSeerX](<https://en.wikipedia.org/wiki/CiteSeerX_(identifier)>) [10.1.1.62.6715](https://citeseerx.ist.psu.edu/viewdoc/summary?doi=10.1.1.62.6715) `{{`[citation](https://en.wikipedia.org/wiki/Template:Citation)}}
: Cite uses deprecated parameter `|citeseerx=` ([help](https://en.wikipedia.org/wiki/Help:CS1_errors#deprecated_params)).
- Mansour, Essam; Allam, Amin; Skiadopoulos, Spiros; Kalnis, Panos (2011), ["ERA: Efficient Serial and Parallel Suffix Tree Construction for Very Long Strings"](http://www.vldb.org/pvldb/vol5/p049_essammansour_vldb2012.pdf) (PDF), *Proceedings of the VLDB Endowment*, **5** (1): 49–60, [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1109.6884](https://arxiv.org/abs/1109.6884), [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2011arXiv1109.6884M](https://scixplorer.org/abs/2011arXiv1109.6884M), [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.14778/2047485.2047490](https://doi.org/10.14778%2F2047485.2047490), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [7582116](https://api.semanticscholar.org/CorpusID:7582116).
- [McCreight, Edward M.](https://en.wikipedia.org/wiki/Edward_M._McCreight) (1976), "A Space-Economical Suffix Tree Construction Algorithm", *[Journal of the ACM](https://en.wikipedia.org/wiki/Journal_of_the_ACM)*, **23** (2): 262–272, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/321941.321946](https://doi.org/10.1145%2F321941.321946), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [9250303](https://api.semanticscholar.org/CorpusID:9250303).
- Phoophakdee, Benjarath; Zaki, Mohammed J. (2007), "Genome-scale disk-based suffix tree indexing", *SIGMOD '07: Proceedings of the ACM SIGMOD International Conference on Management of Data*, New York, NY, USA: ACM, pp. 833–844, [CiteSeerX](<https://en.wikipedia.org/wiki/CiteSeerX_(identifier)>) [10.1.1.81.6031](https://citeseerx.ist.psu.edu/viewdoc/summary?doi=10.1.1.81.6031) `{{`[citation](https://en.wikipedia.org/wiki/Template:Citation)}}
: Cite uses deprecated parameter `|citeseerx=` ([help](https://en.wikipedia.org/wiki/Help:CS1_errors#deprecated_params)).
- Sahinalp, Cenk; Vishkin, Uzi (1994), "Symmetry breaking for suffix tree construction", *ACM Symposium on Theory of Computing*, pp. 300–309, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/195058.195164](https://doi.org/10.1145%2F195058.195164), [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-89791-663-8](https://en.wikipedia.org/wiki/Special:BookSources/0-89791-663-8), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [5985171](https://api.semanticscholar.org/CorpusID:5985171)
- Smyth, William (2003), *Computing Patterns in Strings*, [Addison-Wesley](https://en.wikipedia.org/wiki/Addison-Wesley).
- Shun, Julian; Blelloch, Guy E. (2014), "A Simple Parallel Cartesian Tree Algorithm and its Application to Parallel Suffix Tree Construction", *ACM Transactions on Parallel Computing*, **1**: 1–20, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/2661653](https://doi.org/10.1145%2F2661653), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [1912378](https://api.semanticscholar.org/CorpusID:1912378).
- Tata, Sandeep; Hankins, Richard A.; Patel, Jignesh M. (2003), "Practical Suffix Tree Construction", [*VLDB '03: Proceedings of the 30th International Conference on Very Large Data Bases*](http://www.vldb.org/conf/2004/RS1P3.PDF) (PDF), Morgan Kaufmann, pp. 36–47.
- Ukkonen, E. (1995), ["On-line construction of suffix trees"](http://www.cs.helsinki.fi/u/ukkonen/SuffixT1withFigs.pdf) (PDF), *[Algorithmica](https://en.wikipedia.org/wiki/Algorithmica)*, **14** (3): 249–260, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/BF01206331](https://doi.org/10.1007%2FBF01206331), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [6027556](https://api.semanticscholar.org/CorpusID:6027556).
- Weiner, P. (1973), ["Linear pattern matching algorithms"](https://web.archive.org/web/20160303211939/http://airelles.i3s.unice.fr/files/Weiner.pdf) ( (PDF)), [*14th Annual IEEE Symposium on Switching and Automata Theory*](https://en.wikipedia.org/wiki/Symposium_on_Foundations_of_Computer_Science), pp. 1–11, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/SWAT.1973.13](https://doi.org/10.1109%2FSWAT.1973.13), archived from [the original](http://airelles.i3s.unice.fr/files/Weiner.pdf) on 2016-03-03, retrieved 2015-04-16.
- Zamir, Oren; [Etzioni, Oren](https://en.wikipedia.org/wiki/Oren_Etzioni) (1998), "Web document clustering: a feasibility demonstration", *SIGIR '98: Proceedings of the 21st annual international ACM SIGIR conference on Research and development in information retrieval*, New York, NY, USA: ACM, pp. 46–54, [CiteSeerX](<https://en.wikipedia.org/wiki/CiteSeerX_(identifier)>) [10.1.1.36.4719](https://citeseerx.ist.psu.edu/viewdoc/summary?doi=10.1.1.36.4719) `{{`[citation](https://en.wikipedia.org/wiki/Template:Citation)}}
: Cite uses deprecated parameter `|citeseerx=` ([help](https://en.wikipedia.org/wiki/Help:CS1_errors#deprecated_params)).

## External links

\[
[edit](http://en.wikipedia.org/w/index.php?title=Suffix_tree&action=edit&section=11)\]

- [Suffix Trees](http://www.cise.ufl.edu/~sahni/dsaaj/enrich/c16/suffix.htm) by [Sartaj Sahni](https://en.wikipedia.org/wiki/Sartaj_Sahni)
- [NIST's Dictionary of Algorithms and Data Structures: Suffix Tree](https://web.archive.org/web/20161104005610/https://xlinux.nist.gov/dads/HTML/suffixtree.html)
- [Universal Data Compression Based on the Burrows-Wheeler Transformation: Theory and Practice](http://www.balkenhol.net/papers/t1043.pdf.gz), application of suffix trees in the BWT
- [Theory and Practice of Succinct Data Structures](http://www.cs.helsinki.fi/group/suds/), C++ implementation of a compressed suffix tree
- Ukkonen's Suffix Tree Implementation in C [Part 1](http://www.geeksforgeeks.org/ukkonens-suffix-tree-construction-part-1/) [Part 2](http://www.geeksforgeeks.org/ukkonens-suffix-tree-construction-part-2/) [Part 3](http://www.geeksforgeeks.org/ukkonens-suffix-tree-construction-part-3/) [Part 4](http://www.geeksforgeeks.org/ukkonens-suffix-tree-construction-part-4/) [Part 5](http://www.geeksforgeeks.org/ukkonens-suffix-tree-construction-part-5/) [Part 6](http://www.geeksforgeeks.org/ukkonens-suffix-tree-construction-part-6/)
- [Online Demo: Ukkonen's Suffix Tree Visualization](https://brenden.github.io/ukkonen-animation/)
