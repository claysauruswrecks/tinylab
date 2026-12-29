---
source_url: http://en.wikipedia.org/wiki/Suffix_array
ingested: 2026-12-28
kind: web-capture
title: "Suffix array"
sha256: b89463d519048ff8ff86641dce83b1de5cb2942131562f29effeacfeee58d88b
---
# Suffix array

| Suffix array |  | 
|---|---|
| [Type](https://en.wikipedia.org/wiki/List_of_data_structures) | [Array](https://en.wikipedia.org/wiki/Array_data_structure) | 
| Invented by | [Manber & Myers (1990)](http://en.wikipedia.org/wiki/Suffix_array#CITEREFManberMyers1990) | 
| [Time complexity](https://en.wikipedia.org/wiki/Time_complexity) in [big O notation](https://en.wikipedia.org/wiki/Big_O_notation) |  | 

|  | Average | Worst case | 
|---|---|---|
| Space |  |  | 
| Construction |  |  | 

In [computer science](https://en.wikipedia.org/wiki/Computer_science), a **suffix array** is a sorted [array](https://en.wikipedia.org/wiki/Array_data_structure) of all [suffixes](<https://en.wikipedia.org/wiki/Suffix_(computer_science)>) of a [string](<https://en.wikipedia.org/wiki/String_(computer_science)>). It is a [data structure](https://en.wikipedia.org/wiki/Data_structure) used in, among others, full-text indices, data-compression algorithms, and the field of [bibliometrics](https://en.wikipedia.org/wiki/Bibliometrics).

Suffix arrays were introduced by [Manber & Myers (1990)](http://en.wikipedia.org/wiki/Suffix_array#CITEREFManberMyers1990) as a simple, space efficient alternative to [suffix trees](https://en.wikipedia.org/wiki/Suffix_tree). They had independently been discovered by [Gaston Gonnet](https://en.wikipedia.org/wiki/Gaston_Gonnet) in 1987 under the name *PAT array* ([Gonnet, Baeza-Yates & Snider 1992](http://en.wikipedia.org/wiki/Suffix_array#CITEREFGonnetBaeza-YatesSnider1992)).

[Li, Li & Huo (2016)](http://en.wikipedia.org/wiki/Suffix_array#CITEREFLiLiHuo2016) gave the first in-place  time suffix array construction algorithm that is optimal both in time and space, where *in-place* means that the algorithm only needs  additional space beyond the input string and the output suffix array.

Enhanced suffix arrays (ESAs) are suffix arrays with additional tables that reproduce the full functionality of suffix trees preserving the same time and memory complexity.<sup>[\[1\]](http://en.wikipedia.org/wiki/Suffix_array#cite_note-FOOTNOTEAbouelhodaKurtzOhlebusch2004-1)</sup>
A sorted array of only some (rather than all) suffixes of a string is called a [sparse suffix array](https://en.wikipedia.org/wiki/Sparse_suffix_array?action=edit&redlink=1).[\[2\]](http://en.wikipedia.org/wiki/Suffix_array#cite_note-FOOTNOTEIKärkkäinenKempa2014-2)

## Definition

\[
[edit](http://en.wikipedia.org/w/index.php?title=Suffix_array&action=edit&section=1)\]

Let be an -string and let denote the substring of ranging from to inclusive.

The suffix array  of  is now defined to be an array of integers providing the starting positions of [suffixes](<https://en.wikipedia.org/wiki/Suffix_(computer_science)>) of  in [lexicographical order](https://en.wikipedia.org/wiki/Lexicographical_order). This means, an entry  contains the starting position of the -th smallest suffix in  and thus for all : .

Each [suffix](<https://en.wikipedia.org/wiki/Suffix_(computer_science)>) of  shows up in  exactly once. Suffixes are simple strings. These strings are sorted (as in a paper dictionary), before their starting positions (integer indices) are saved in .

## Example

\[
[edit](http://en.wikipedia.org/w/index.php?title=Suffix_array&action=edit&section=2)\]

Consider the text =`banana$` to be indexed:

| i | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 
|---|---|---|---|---|---|---|---|
|  | b | a | n | a | n | a | $ | 

The text ends with the special sentinel letter `$` that is unique and lexicographically smaller than any other character. The text has the following suffixes:

| Suffix | i | 
|---|---|
| banana$ | 1 | 
| anana$ | 2 | 
| nana$ | 3 | 
| ana$ | 4 | 
| na$ | 5 | 
| a$ | 6 | 
| $ | 7 | 

These suffixes can be sorted in ascending order:

| Suffix | i | 
|---|---|
| $ | 7 | 
| a$ | 6 | 
| ana$ | 4 | 
| anana$ | 2 | 
| banana$ | 1 | 
| na$ | 5 | 
| nana$ | 3 | 

The suffix array contains the starting positions of these sorted suffixes:

| i = | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 
|---|---|---|---|---|---|---|---|
| = | 7 | 6 | 4 | 2 | 1 | 5 | 3 | 

The suffix array with the suffixes written out vertically underneath for clarity:

| i = | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 
|---|---|---|---|---|---|---|---|
| = | 7 | 6 | 4 | 2 | 1 | 5 | 3 | 
| 1 | $ | a | a | a | b | n | n | 
| 2 |  | $ | n | n | a | a | a | 
| 3 |  |  | a | a | n | $ | n | 
| 4 |  |  | $ | n | a |  | a | 
| 5 |  |  |  | a | n |  | $ | 
| 6 |  |  |  | $ | a |  |  | 
| 7 |  |  |  |  | $ |  |  | 

So for example,  contains the value 4, and therefore refers to the suffix starting at position 4 within , which is the suffix `ana$`.

## Correspondence to suffix trees

\[
[edit](http://en.wikipedia.org/w/index.php?title=Suffix_array&action=edit&section=3)\]

Suffix arrays are closely related to [suffix trees](https://en.wikipedia.org/wiki/Suffix_tree):

- Suffix arrays can be constructed by performing a [depth-first traversal](https://en.wikipedia.org/wiki/Depth-first_traversal) of a suffix tree. The suffix array corresponds to the leaf-labels given in the order in which these are visited during the traversal, if edges are visited in the lexicographical order of their first character.
- A suffix tree can be constructed in linear time by using a combination of suffix array and [LCP array](https://en.wikipedia.org/wiki/LCP_array). For a description of the algorithm, see the [corresponding section](https://en.wikipedia.org/wiki/LCP_array#Suffix_tree_construction) in the [LCP array](https://en.wikipedia.org/wiki/LCP_array) article.

It has been shown that every suffix tree algorithm can be systematically replaced with an algorithm that uses a suffix array enhanced with additional information (such as the [LCP array](https://en.wikipedia.org/wiki/LCP_array)) and solves the same problem in the same time complexity.<sup>[\[1\]](http://en.wikipedia.org/wiki/Suffix_array#cite_note-FOOTNOTEAbouelhodaKurtzOhlebusch2004-1)</sup>
Advantages of suffix arrays over suffix trees include improved space requirements, simpler linear time construction algorithms (e.g., compared to [Ukkonen's algorithm](https://en.wikipedia.org/wiki/Ukkonen's_algorithm)) and improved cache locality.[\[3\]](http://en.wikipedia.org/wiki/Suffix_array#cite_note-FOOTNOTEAbouelhodaKurtzOhlebusch2002-3)

## Space efficiency

\[
[edit](http://en.wikipedia.org/w/index.php?title=Suffix_array&action=edit&section=4)\]

Suffix arrays were introduced by [Manber & Myers (1990)](http://en.wikipedia.org/wiki/Suffix_array#CITEREFManberMyers1990) in order to improve over the space requirements of [suffix trees](https://en.wikipedia.org/wiki/Suffix_tree): Suffix arrays store  integers. Assuming an integer requires  bytes, a suffix array requires  bytes in total. This is significantly less than the  bytes which are required by a careful suffix tree implementation.[\[4\]](http://en.wikipedia.org/wiki/Suffix_array#cite_note-FOOTNOTEKurtz1999-4)

However, in certain applications, the space requirements of suffix arrays may still be prohibitive. Analyzed in bits, a suffix array requires space, whereas the original text over an alphabet of size only requires bits. For a human genome with and the suffix array would therefore occupy about 16 times more memory than the genome itself.

Such discrepancies motivated a trend towards [compressed suffix arrays](https://en.wikipedia.org/wiki/Compressed_suffix_array) and [BWT](https://en.wikipedia.org/wiki/Burrows–Wheeler_transform)-based compressed full-text indices such as the [FM-index](https://en.wikipedia.org/wiki/FM-index). These data structures require only space within the size of the text or even less.

## Construction algorithms

\[
[edit](http://en.wikipedia.org/w/index.php?title=Suffix_array&action=edit&section=5)\]

A suffix tree can be built in and can be converted into a suffix array by traversing the tree depth-first also in , so there exist algorithms that can build a suffix array in .

A naive approach to construct a suffix array is to use a [comparison-based sorting algorithm](https://en.wikipedia.org/wiki/Comparison_sort). These algorithms require  suffix comparisons, but a suffix comparison runs in  time, so the overall runtime of this approach is .

More advanced algorithms take advantage of the fact that the suffixes to be sorted are not arbitrary strings but related to each other. These algorithms strive to achieve the following goals:[\[5\]](http://en.wikipedia.org/wiki/Suffix_array#cite_note-FOOTNOTEPuglisiSmythTurpin2007-5)

- minimal asymptotic complexity
- lightweight in space, meaning little or no working memory beside the text and the suffix array itself is needed
- fast in practice

One of the first algorithms to achieve all goals is the SA-IS algorithm of [Nong, Zhang & Chan (2009)](http://en.wikipedia.org/wiki/Suffix_array#CITEREFNongZhangChan2009). The algorithm is also rather simple (\< 100 [LOC](https://en.wikipedia.org/wiki/Source_lines_of_code)) and can be enhanced to simultaneously construct the [LCP array](https://en.wikipedia.org/wiki/LCP_array).<sup>[\[6\]](http://en.wikipedia.org/wiki/Suffix_array#cite_note-FOOTNOTEFischer2011-6)</sup> The SA-IS algorithm is one of the fastest known suffix array construction algorithms. A careful implementation by Yuta Mori<sup>[\[7\]](http://en.wikipedia.org/wiki/Suffix_array#cite_note-7)</sup> outperforms most other linear or super-linear construction approaches.

Beside time and space requirements, suffix array construction algorithms are also differentiated by their supported [alphabet](<https://en.wikipedia.org/wiki/Alphabet_(computer_science)>):  *constant alphabets* where the alphabet size is bound by a constant, *integer alphabets* where characters are integers in a range depending on  and *general alphabets* where only character comparisons are allowed.[\[8\]](http://en.wikipedia.org/wiki/Suffix_array#cite_note-FOOTNOTEBurkhardtKärkkäinen2003-8)

Most suffix array construction algorithms are based on one of the following approaches:[\[5\]](http://en.wikipedia.org/wiki/Suffix_array#cite_note-FOOTNOTEPuglisiSmythTurpin2007-5)

- *Prefix doubling* algorithms are based on a strategy of [Karp, Miller & Rosenberg (1972)](http://en.wikipedia.org/wiki/Suffix_array#CITEREFKarpMillerRosenberg1972). The idea is to find prefixes that honor the lexicographic ordering of suffixes. The assessed prefix length doubles in each iteration of the algorithm until a prefix is unique and provides the rank of the associated suffix.
- *Recursive* algorithms follow the approach of the suffix tree construction algorithm by [Farach (1997)](http://en.wikipedia.org/wiki/Suffix_array#CITEREFFarach1997) to recursively sort a subset of suffixes. This subset is then used to infer a suffix array of the remaining suffixes. Both of these suffix arrays are then merged to compute the final suffix array.
- *Induced copying* algorithms are similar to recursive algorithms in the sense that they use an already sorted subset to induce a fast sort of the remaining suffixes. The difference is that these algorithms favor iteration over recursion to sort the selected suffix subset. A survey of this diverse group of algorithms has been put together by [Puglisi, Smyth & Turpin (2007)](http://en.wikipedia.org/wiki/Suffix_array#CITEREFPuglisiSmythTurpin2007).

A well-known recursive algorithm for integer alphabets is the *DC3 / skew* algorithm of [Kärkkäinen & Sanders (2003)](http://en.wikipedia.org/wiki/Suffix_array#CITEREFKärkkäinenSanders2003). It runs in linear time and has successfully been used as the basis for parallel<sup>[\[9\]](http://en.wikipedia.org/wiki/Suffix_array#cite_note-FOOTNOTEKullaSanders2007-9)</sup> and [external memory](https://en.wikipedia.org/wiki/External_memory_algorithm)<sup>[\[10\]](http://en.wikipedia.org/wiki/Suffix_array#cite_note-FOOTNOTEDementievKärkkäinenMehnertSanders2008-10)</sup> suffix array construction algorithms.

Recent work by [Salson et al. (2010)](http://en.wikipedia.org/wiki/Suffix_array#CITEREFSalsonLecroqLéonardMouchard2010) proposes an algorithm for updating the suffix array of a text that has been edited instead of rebuilding a new suffix array from scratch. Even if the theoretical worst-case time complexity is , it appears to perform well in practice: experimental results from the authors showed that their implementation of dynamic suffix arrays is generally more efficient than rebuilding when considering the insertion of a reasonable number of letters in the original text.

In practical [open source](https://en.wikipedia.org/wiki/Open_source) work, a commonly used routine for suffix array construction was qsufsort, based on the 1999 Larsson-Sadakane algorithm.<sup>[\[11\]](http://en.wikipedia.org/wiki/Suffix_array#cite_note-11)</sup> This routine has been superseded by Yuta Mori's DivSufSort, "the fastest known suffix sorting algorithm in main memory" as of 2017. It too can be modified to compute an LCP array. It uses a induced copying combined with Itoh-Tanaka.<sup>[\[12\]](http://en.wikipedia.org/wiki/Suffix_array#cite_note-12)</sup> In 2021 a faster implementation of the algorithm was presented by Ilya Grebnov <sup>[\[13\]](http://en.wikipedia.org/wiki/Suffix_array#cite_note-13)</sup> which in average showed 65% performance improvement over DivSufSort implementation on the [Silesia corpus](https://en.wikipedia.org/wiki/Silesia_corpus).[\[14\]](http://en.wikipedia.org/wiki/Suffix_array#cite_note-14)

## Generalized suffix array

\[
[edit](http://en.wikipedia.org/w/index.php?title=Suffix_array&action=edit&section=6)\]

The concept of a suffix array can be extended to more than one string. This is called a generalized suffix array (or GSA), a suffix array that contains all suffixes for a set of strings (for example,  and is lexicographically sorted with all suffixes of each string.[\[15\]](http://en.wikipedia.org/wiki/Suffix_array#cite_note-FOOTNOTEShi1996-15)

## Applications

\[
[edit](http://en.wikipedia.org/w/index.php?title=Suffix_array&action=edit&section=7)\]

The suffix array of a string can be used as an [index](<https://en.wikipedia.org/wiki/Index_(search_engine)>) to quickly locate every occurrence of a substring pattern  within the string . Finding every occurrence of the pattern is equivalent to finding every suffix that begins with the substring. Thanks to the lexicographical ordering, these suffixes will be grouped together in the suffix array and can be found efficiently with two [binary searches](https://en.wikipedia.org/wiki/Binary_search). The first search locates the starting position of the interval, and the second one determines the end position:
<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>

```
n = len(S)
def search(P: str) -> tuple[int, int]:
    """
    Return indices (s, r) such that the interval A[s:r] (excluding the end
    index) represents all suffixes of S that start with the pattern P.
    """
    # Find starting position of interval
    l = 0  # in Python, arrays are indexed starting at 0
    r = n
    while l < r:
        mid = (l + r) // 2  # division rounding down to nearest integer
        # suffixAt(A[i]) is the ith smallest suffix
        if P > suffixAt(A[mid]):
            l = mid + 1
        else:
            r = mid
    s = l
    
    # Find ending position of interval
    r = n
    while l < r:
        mid = (l + r) // 2
        if suffixAt(A[mid]).startswith(P):
            l = mid + 1
        else:
            r = mid
    return (s, r)
```
Finding the substring pattern  of length  in the string  of length  takes  time, given that a single suffix comparison needs to compare  characters. [Manber & Myers (1990)](http://en.wikipedia.org/wiki/Suffix_array#CITEREFManberMyers1990) describe how this bound can be improved to  time using [LCP](https://en.wikipedia.org/wiki/LCP_array) information. The idea is that a pattern comparison does not need to re-compare certain characters, when it is already known that these are part of the longest common prefix of the pattern and the current search interval. [Abouelhoda, Kurtz & Ohlebusch (2004)](http://en.wikipedia.org/wiki/Suffix_array#CITEREFAbouelhodaKurtzOhlebusch2004) improve the bound even further and achieve a search time of  for constant alphabet size, as known from [suffix trees](https://en.wikipedia.org/wiki/Suffix_tree).

Suffix sorting algorithms can be used to compute the [Burrows–Wheeler transform (BWT)](https://en.wikipedia.org/wiki/Burrows–Wheeler_transform). The [BWT](https://en.wikipedia.org/wiki/Burrows–Wheeler_transform) requires sorting of all cyclic permutations of a string. If this string ends in a special end-of-string character that is lexicographically smaller than all other character (i.e., $), then the order of the sorted rotated [BWT](https://en.wikipedia.org/wiki/Burrows–Wheeler_transform) matrix corresponds to the order of suffixes in a suffix array. The [BWT](https://en.wikipedia.org/wiki/Burrows–Wheeler_transform) can therefore be computed in linear time by first constructing a suffix array of the text and then deducing the [BWT](https://en.wikipedia.org/wiki/Burrows–Wheeler_transform) string: .

Suffix arrays can also be used to look up substrings in [example-based machine translation](https://en.wikipedia.org/wiki/Example-based_machine_translation), demanding much less storage than a full [phrase table](https://en.wikipedia.org/wiki/Phrase_table?action=edit&redlink=1) as used in [Statistical machine translation](https://en.wikipedia.org/wiki/Statistical_machine_translation).

Many additional applications of the suffix array require the [LCP array](https://en.wikipedia.org/wiki/LCP_array). Some of these are detailed in the [application section](https://en.wikipedia.org/wiki/LCP_array#Applications) of the latter.

## Enhanced suffix arrays

\[
[edit](http://en.wikipedia.org/w/index.php?title=Suffix_array&action=edit&section=8)\]

Suffix trees are powerful data structures that have wide application in areas of pattern and string matching, indexing and textual statistics. However, it occupies a significant amount of space and thus has a drawback in many real-time applications that require processing a considerably large amount of data like genome analysis. To overcome this drawback, the Enhanced Suffix Array was developed. It is a data structure consisting of a suffix array and an additional table called the child table that contains the information about the parent-child relationship between the nodes in the suffix tree. The node branching data structure for this tree is a [linked list](https://en.wikipedia.org/wiki/Linked_list). Enhanced suffix arrays are superior to suffix trees in terms of both space efficiency and time complexity and are easy to implement. Moreover, they can be applied to any algorithm that uses a suffix tree by using an abstract concept called LCP-interval trees. The time complexity for searching a pattern of length  in an enhanced suffix array is .

The enhanced suffix array is composed of two arrays:

1. pos array pos\[1,...n\]: It represents a sorted list of all S suffixes. Only the initial positions of the suffixes are stored in the array to reduce the space complexity since the suffixes are too large.
2. lcp array lcp\[1,...n\]: It is an array of n integers that maintains the lengths of the longest common prefix of two consecutive suffixes stored in the pos array.

### Constructing the lcp-interval

\[
[edit](http://en.wikipedia.org/w/index.php?title=Suffix_array&action=edit&section=9)\]

For a suffix array of S, the lcp-interval associated with the corresponding node of suffix tree of S can be defined as:

> Interval \[i,..j\], 0 ≤ i ≤ j ≤ n is an lcp-interval of lcp-value, if
>
> 1. lcptab\[i\] \< l,
> 2. lcptab\[k\] ≥ l for all i + 1 ≤ k ≤ j,
> 3. lcptab\[k\] = l for some i + 1 ≤ k ≤ j if i ≠ j and l = n − i + 1 if i = j,
> 4. lcptab\[j + 1\] \< l.

The length of the longest common prefix of pos\[i − 1\] and pos\[i\] is stored in lcp\[i\],where 2 ≤ i ≤ n. The lcp-interval portrays the same parent-child relationship as that among the associated nodes in the suffix tree of S.This shows that if the corresponding node of \[i..j\] is a child of the corresponding node of \[k..l\], a lcp-interval \[i..j\] is a child interval of another lcp-interval \[k..l\]. If \[k..l\] is a child interval of \[i..j\], a lcp-interval \[i..j\] is the parent interval of a lcp-interval \[k..l\].

### Constructing a child table

\[
[edit](http://en.wikipedia.org/w/index.php?title=Suffix_array&action=edit&section=10)\]

The child table *cldtab* is composed of three n arrays, *up*, *down* and *nextlIndex*. The information about the edges of the corresponding suffix tree is stored and maintained by the *up* and *down* arrays. The *nextlIndex* array stores the links in the linked list used for node branching the suffix tree.

The *up*, *down* and *nextlIndex* array are defined as follows:

1. The element *up\[i\]* records the starting index of the longest lcp-second interval’s child interval, which ends at index *i-1*.
2. The initial index of the second child interval of the longest lcp-interval, starting at index *i* is stored in the element *down\[i\]*.
3. [If and only if](https://en.wikipedia.org/wiki/If_and_only_if) the interval is neither the first child nor the final child of its parent, the element *nextlIndex\[i\]* contains the first index of the next sibling interval of the longest lcp-interval, starting at index *i*.

By performing a bottom-up traversal of the lcp-interval of the tree, the child table can be constructed in linear time. The *up/down* values and the *nextlIndex* values can be computed separately by using two distinct algorithms.

### Constructing a suffix link table

\[
[edit](http://en.wikipedia.org/w/index.php?title=Suffix_array&action=edit&section=11)\]

The suffix links for an enhanced suffix array can be computed by generating the suffix link interval \[*1,..,r*\] for each \[i,..j\] interval during the preprocessing. The left and right elements l and r of the interval are maintained in the first index of \[i,..,j\]. The table for this interval ranges from 0 to n. The suffix link table is constructed by the left-to-right breadth-first traversal of the lcp-interval tree. Every time an *l*-interval is computed, it is added to the list of l-intervals, which is referred to as the l-list. When the lcp-value > 0, for every *l*-interval\[i,..,j\] in the list, link\[i\] is calculated. The interval \[*l*,..,*r*\] is computed by a binary search in(*l*-1)-list, where *l* is the largest left boundary amongst all the *l*-1 intervals. The suffix link interval of \[i,..j\] is represented by this interval\[*l,..,r*\]. The values *l* and *r* are ultimately stored in the first index of \[i,..,j\].

## Notes

\[
[edit](http://en.wikipedia.org/w/index.php?title=Suffix_array&action=edit&section=12)\]

1. [1](http://en.wikipedia.org/wiki/Suffix_array#cite_ref-FOOTNOTEAbouelhodaKurtzOhlebusch2004_1-0) [2](http://en.wikipedia.org/wiki/Suffix_array#cite_ref-FOOTNOTEAbouelhodaKurtzOhlebusch2004_1-1) [Abouelhoda, Kurtz & Ohlebusch 2004](http://en.wikipedia.org/wiki/Suffix_array#CITEREFAbouelhodaKurtzOhlebusch2004).
2. [↑](http://en.wikipedia.org/wiki/Suffix_array#cite_ref-FOOTNOTEIKärkkäinenKempa2014_2-0) [I, Kärkkäinen & Kempa 2014](http://en.wikipedia.org/wiki/Suffix_array#CITEREFIKärkkäinenKempa2014).
3. [↑](http://en.wikipedia.org/wiki/Suffix_array#cite_ref-FOOTNOTEAbouelhodaKurtzOhlebusch2002_3-0) [Abouelhoda, Kurtz & Ohlebusch 2002](http://en.wikipedia.org/wiki/Suffix_array#CITEREFAbouelhodaKurtzOhlebusch2002).
4. [↑](http://en.wikipedia.org/wiki/Suffix_array#cite_ref-FOOTNOTEKurtz1999_4-0) [Kurtz 1999](http://en.wikipedia.org/wiki/Suffix_array#CITEREFKurtz1999).
5. [1](http://en.wikipedia.org/wiki/Suffix_array#cite_ref-FOOTNOTEPuglisiSmythTurpin2007_5-0) [2](http://en.wikipedia.org/wiki/Suffix_array#cite_ref-FOOTNOTEPuglisiSmythTurpin2007_5-1) [Puglisi, Smyth & Turpin 2007](http://en.wikipedia.org/wiki/Suffix_array#CITEREFPuglisiSmythTurpin2007).
6. [↑](http://en.wikipedia.org/wiki/Suffix_array#cite_ref-FOOTNOTEFischer2011_6-0) [Fischer 2011](http://en.wikipedia.org/wiki/Suffix_array#CITEREFFischer2011).
7. [↑](http://en.wikipedia.org/wiki/Suffix_array#cite_ref-7) Mori, Yuta. ["sais"](https://web.archive.org/web/20230309123010/https://sites.google.com/site/yuta256/sais). Archived from [the original](https://sites.google.com/site/yuta256/sais) on 9 Mar 2023. Retrieved 31 Aug 2023.
8. [↑](http://en.wikipedia.org/wiki/Suffix_array#cite_ref-FOOTNOTEBurkhardtKärkkäinen2003_8-0) [Burkhardt & Kärkkäinen 2003](http://en.wikipedia.org/wiki/Suffix_array#CITEREFBurkhardtKärkkäinen2003).
9. [↑](http://en.wikipedia.org/wiki/Suffix_array#cite_ref-FOOTNOTEKullaSanders2007_9-0) [Kulla & Sanders 2007](http://en.wikipedia.org/wiki/Suffix_array#CITEREFKullaSanders2007).
10. [↑](http://en.wikipedia.org/wiki/Suffix_array#cite_ref-FOOTNOTEDementievKärkkäinenMehnertSanders2008_10-0) [Dementiev et al. 2008](http://en.wikipedia.org/wiki/Suffix_array#CITEREFDementievKärkkäinenMehnertSanders2008).
11. [↑](http://en.wikipedia.org/wiki/Suffix_array#cite_ref-11) Larsson, N. Jesper; Sadakane, Kunihiko (22 November 2007). ["Faster suffix sorting"](https://doi.org/10.1016%2Fj.tcs.2007.07.017). *Theoretical Computer Science*. **387** (3): 258–272. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/j.tcs.2007.07.017](https://doi.org/10.1016%2Fj.tcs.2007.07.017). [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [0304-3975](https://search.worldcat.org/issn/0304-3975).
12. [↑](http://en.wikipedia.org/wiki/Suffix_array#cite_ref-12) Fischer, Johannes; Kurpicz, Florian (5 October 2017). "Dismantling DivSufSort". *Proceedings of the Prague Stringology Conference 2017*. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1710.01896](https://arxiv.org/abs/1710.01896).
13. [↑](http://en.wikipedia.org/wiki/Suffix_array#cite_ref-13) ["New saca and bwt library (libsais)"](<https://encode.su/threads/3579-New-saca-and-bwt-library-(libsais)>). *encode.su*. Retrieved 2021-10-03.
14. [↑](http://en.wikipedia.org/wiki/Suffix_array#cite_ref-14) Grebnov, Ilya (2021-09-22), [*libsais*](https://github.com/IlyaGrebnov/libsais), retrieved 2021-10-02
15. [↑](http://en.wikipedia.org/wiki/Suffix_array#cite_ref-FOOTNOTEShi1996_15-0) [Shi 1996](http://en.wikipedia.org/wiki/Suffix_array#CITEREFShi1996).

## References

\[
[edit](http://en.wikipedia.org/w/index.php?title=Suffix_array&action=edit&section=13)\]

- [Manber, Udi](https://en.wikipedia.org/wiki/Udi_Manber); [Myers, Gene](https://en.wikipedia.org/wiki/Gene_Myers) (1990). [*Suffix arrays: a new method for on-line string searches*](http://dl.acm.org/citation.cfm?id=320176.320218). First Annual ACM-SIAM Symposium on Discrete Algorithms. pp. 319–327.
- [Manber, Udi](https://en.wikipedia.org/wiki/Udi_Manber); [Myers, Gene](https://en.wikipedia.org/wiki/Gene_Myers) (1993). ["Suffix arrays: a new method for on-line string searches"](http://dl.acm.org/citation.cfm?id=320176.320218). *SIAM Journal on Computing*. **22** (5): 935–948. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1137/0222058](https://doi.org/10.1137%2F0222058). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [5074629](https://api.semanticscholar.org/CorpusID:5074629).
- Li, Zhize; Li, Jian; Huo, Hongwei (2016). *Optimal In-Place Suffix Sorting*. Proceedings of the 25th International Symposium on String Processing and Information Retrieval (SPIRE). Lecture Notes in Computer Science. Vol. 11147. Springer. pp. 268–284. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1610.08305](https://arxiv.org/abs/1610.08305). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/978-3-030-00479-8\_22](https://doi.org/10.1007%2F978-3-030-00479-8_22). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-3-030-00478-1](https://en.wikipedia.org/wiki/Special:BookSources/978-3-030-00478-1).
- Shi, Fei (1996). "Suffix arrays for multiple strings: A method for on-line multiple string searches". *Concurrency and Parallelism, Programming, Networking, and Security*. Lecture Notes in Computer Science. Vol. 1179. Springer Berlin Heidelberg. pp. 11–22. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/BFb0027775](https://doi.org/10.1007%2FBFb0027775). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-3-540-62031-0](https://en.wikipedia.org/wiki/Special:BookSources/978-3-540-62031-0).
- Abouelhoda, Mohamed Ibrahim; Kurtz, Stefan; Ohlebusch, Enno (2002). *The Enhanced Suffix Array and Its Applications to Genome Analysis*. Algorithms in Bioinformatics. [Lecture Notes in Computer Science](https://en.wikipedia.org/wiki/Lecture_Notes_in_Computer_Science). Vol. 2452. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/3-540-45784-4\_35](https://doi.org/10.1007%2F3-540-45784-4_35). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-3-540-44211-0](https://en.wikipedia.org/wiki/Special:BookSources/978-3-540-44211-0).
- Abouelhoda, Mohamed Ibrahim; Kurtz, Stefan; Ohlebusch, Enno (March 2004). ["Replacing suffix trees with enhanced suffix arrays"](https://doi.org/10.1016%2FS1570-8667%2803%2900065-0). *Journal of Discrete Algorithms*. **2** (1): 53–86. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/S1570-8667(03)00065-0](https://doi.org/10.1016%2FS1570-8667%2803%2900065-0). [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [1570-8667](https://search.worldcat.org/issn/1570-8667).
- Gonnet, G.H.; Baeza-Yates, R.A.; Snider, T. (1992). ["New indices for text: PAT trees and PAT arrays"](http://orion.lcg.ufrj.br/Dr.Dobbs/books/book5/chap05.htm). *Information Retrieval: Data Structures and Algorithms*.
- Kurtz, S (1999). "Reducing the space requirement of suffix trees". *Software: Practice and Experience*. **29** (13): 1149–1171. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1002/(SICI)1097-024X(199911)29:13\<1149::AID-SPE274>3.0.CO;2-O](https://doi.org/10.1002%2F%28SICI%291097-024X%28199911%2929%3A13%3C1149%3A%3AAID-SPE274%3E3.0.CO%3B2-O). [hdl](<https://en.wikipedia.org/wiki/Hdl_(identifier)>):[10338.dmlcz/135448](https://hdl.handle.net/10338.dmlcz%2F135448).
- Puglisi, Simon J.; Smyth, W. F.; Turpin, Andrew H. (2007). ["A taxonomy of suffix array construction algorithms"](http://researchrepository.murdoch.edu.au/id/eprint/27889/). *ACM Computing Surveys*. **39** (2): 4. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/1242471.1242472](https://doi.org/10.1145%2F1242471.1242472). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [2653529](https://api.semanticscholar.org/CorpusID:2653529).
- Nong, Ge; Zhang, Sen; Chan, Wai Hong (2009). *Linear Suffix Array Construction by Almost Pure Induced-Sorting*. 2009 Data Compression Conference. p. 193. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/DCC.2009.42](https://doi.org/10.1109%2FDCC.2009.42). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-7695-3592-0](https://en.wikipedia.org/wiki/Special:BookSources/978-0-7695-3592-0).
- Fischer, Johannes (2011). *Inducing the LCP-Array*. Algorithms and Data Structures. Lecture Notes in Computer Science. Vol. 6844. pp. 374–385. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1101.3448](https://arxiv.org/abs/1101.3448). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/978-3-642-22300-6\_32](https://doi.org/10.1007%2F978-3-642-22300-6_32). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-3-642-22299-3](https://en.wikipedia.org/wiki/Special:BookSources/978-3-642-22299-3).
- Salson, M.; Lecroq, T.; Léonard, M.; Mouchard, L. (2010). ["Dynamic extended suffix arrays"](https://doi.org/10.1016%2Fj.jda.2009.02.007). *Journal of Discrete Algorithms*. **8** (2): 241. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/j.jda.2009.02.007](https://doi.org/10.1016%2Fj.jda.2009.02.007).
- Burkhardt, Stefan; Kärkkäinen, Juha (2003). *Fast Lightweight Suffix Array Construction and Checking*. Combinatorial Pattern Matching. Lecture Notes in Computer Science. Vol. 2676. pp. 55–69. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/3-540-44888-8\_5](https://doi.org/10.1007%2F3-540-44888-8_5). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-3-540-40311-1](https://en.wikipedia.org/wiki/Special:BookSources/978-3-540-40311-1).
- Karp, Richard M.; Miller, Raymond E.; Rosenberg, Arnold L. (1972). *Rapid identification of repeated patterns in strings, trees and arrays*. Proceedings of the fourth annual ACM symposium on Theory of computing - STOC '72. pp. 125–136. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/800152.804905](https://doi.org/10.1145%2F800152.804905).
- Farach, M. (1997). *Optimal suffix tree construction with large alphabets*. Proceedings 38th Annual Symposium on Foundations of Computer Science. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/SFCS.1997.646102](https://doi.org/10.1109%2FSFCS.1997.646102). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-8186-8197-7](https://en.wikipedia.org/wiki/Special:BookSources/0-8186-8197-7).
- I, Tomohiro; Kärkkäinen, Juha; Kempa, Dominik (2014). *Faster Sparse Suffix Sorting*. Leibniz International Proceedings in Informatics (LIPIcs). Vol. 25. Schloss Dagstuhl – Leibniz-Zentrum fuer Informatik. pp. 386–396. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.4230/LIPIcs.STACS.2014.386](https://doi.org/10.4230%2FLIPIcs.STACS.2014.386). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-3-939897-65-1](https://en.wikipedia.org/wiki/Special:BookSources/978-3-939897-65-1).
- Kärkkäinen, Juha; [Sanders, Peter](<https://en.wikipedia.org/wiki/Peter_Sanders_(computer_scientist)>) (2003). *Simple Linear Work Suffix Array Construction*. Automata, Languages and Programming. Lecture Notes in Computer Science. Vol. 2719. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/3-540-45061-0\_73](https://doi.org/10.1007%2F3-540-45061-0_73). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-3-540-40493-4](https://en.wikipedia.org/wiki/Special:BookSources/978-3-540-40493-4).
- Dementiev, Roman; Kärkkäinen, Juha; Mehnert, Jens; [Sanders, Peter](<https://en.wikipedia.org/wiki/Peter_Sanders_(computer_scientist)>) (2008). ["Better external memory suffix array construction"](https://publikationen.bibliothek.kit.edu/1000009446). *Journal of Experimental Algorithmics*. **12**: 1–24. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/1227161.1402296](https://doi.org/10.1145%2F1227161.1402296). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [12296500](https://api.semanticscholar.org/CorpusID:12296500).
- Kulla, Fabian; [Sanders, Peter](<https://en.wikipedia.org/wiki/Peter_Sanders_(computer_scientist)>) (2007). "Scalable parallel suffix array construction". *Parallel Computing*. **33** (9): 605–612. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/j.parco.2007.06.004](https://doi.org/10.1016%2Fj.parco.2007.06.004).
- Mohamed Ibrahim Abouelhoda, Stefan Kurtz, and Enno Ohlebusch. "Replacing suffix trees with enhanced suffix arrays." *Journal of Discrete Algorithms*, 2(1):53–86, 2004.
- Dong Kyue Kim, Jeong Eun Jeon, and Heejin Park. "An efficient index data structure with the capabilities of suffix trees and suffix arrays for alphabets of non-negligible size." *String Processing and Information Retrieval Lecture Notes in Computer Science*, page138–149, 2004.

## External links

\[
[edit](http://en.wikipedia.org/w/index.php?title=Suffix_array&action=edit&section=14)\]

[Suffix array](https://commons.wikimedia.org/wiki/Category:Suffix%20array).
