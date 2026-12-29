---
source_url: http://en.wikipedia.org/wiki/Lyndon_word
ingested: 2026-12-28
kind: web-capture
title: "Lyndon word"
sha256: ea39aab227a1eab7cf8d3d758ca20bb43e55b0cd7f686256f2ecddcdfe9f584f
---
# Lyndon word

In [mathematics](https://en.wikipedia.org/wiki/Mathematics), in the areas of [combinatorics](https://en.wikipedia.org/wiki/Combinatorics) and [computer science](https://en.wikipedia.org/wiki/Computer_science), a **Lyndon word** is a nonempty [string](<https://en.wikipedia.org/wiki/String_(computer_science)>) that is strictly smaller in [lexicographic order](https://en.wikipedia.org/wiki/Lexicographic_order) than all of its [rotations](https://en.wikipedia.org/wiki/Circular_shift). Lyndon words are named after mathematician [Roger Lyndon](https://en.wikipedia.org/wiki/Roger_Lyndon), who investigated them in 1954, calling them **standard lexicographic sequences**.[\[1\]](http://en.wikipedia.org/wiki/Lyndon_word#cite_note-1)[Anatoly Shirshov](https://en.wikipedia.org/wiki/Anatoly_Shirshov) introduced Lyndon words in 1953 calling them **regular words**.<sup>[\[2\]](http://en.wikipedia.org/wiki/Lyndon_word#cite_note-2)</sup>  Lyndon words are a special case of [Hall words](https://en.wikipedia.org/wiki/Hall_word); almost all properties of Lyndon words are shared by Hall words.

## Definitions

\[
[edit](http://en.wikipedia.org/w/index.php?title=Lyndon_word&action=edit&section=1)\]

Several equivalent definitions exist.

A -ary Lyndon word of length  is an -character [string](<https://en.wikipedia.org/wiki/String_(computer_science)#Formal_theory>) over an [alphabet](<https://en.wikipedia.org/wiki/Alphabet_(computer_science)>) of size  which is the unique [lexicographically](https://en.wikipedia.org/wiki/Lexicographical_order) minimal word in the [multiset](https://en.wikipedia.org/wiki/Multiset) of all its rotations. In particular, a Lyndon word differs from all of its non-trivial rotations, so it is aperiodic by definition.[\[3\]](http://en.wikipedia.org/wiki/Lyndon_word#cite_note-bpm-3)

Alternately, is a Lyndon word if and only if it is nonempty and lexicographically smaller than any of its proper suffixes: that is, for every factorization with nonempty words, we have (or equivalently, ).

A recursive characterisation of Lyndon words is:  is a single letter, or  for smaller Lyndon words  with .<sup>[\[4\]](http://en.wikipedia.org/wiki/Lyndon_word#cite_note-m01-4)</sup> Although there may be more than one choice of such , there is a particular *standard  factorization* in which  is as long as possible.[\[5\]](http://en.wikipedia.org/wiki/Lyndon_word#cite_note-bp07-5)

## Enumeration

\[
[edit](http://en.wikipedia.org/w/index.php?title=Lyndon_word&action=edit&section=2)\]

The Lyndon words over the two-symbol binary alphabet {0,1}, sorted by length and then lexicographically within each length class, form an infinite sequence that begins

  0, 1, 01, 001, 011, 0001, 0011, 0111, 00001, 00011, 00101, 00111, 01011, 01111, ...

The first string that does not belong to this sequence, "00", is omitted because it is periodic (it consists of two repetitions of the substring "0"); the second omitted string, "10", is aperiodic but is not minimal in its permutation class as it can be cyclically permuted to the smaller string "01".

The empty string also meets the definition of a Lyndon word of length zero.  The numbers of binary Lyndon words of each length, starting with length zero, form the [integer sequence](https://en.wikipedia.org/wiki/Integer_sequence)

Lyndon words correspond to aperiodic [necklace](<https://en.wikipedia.org/wiki/Necklace_(combinatorics)>) class representatives and can thus be counted with [Moreau's necklace-counting polynomial](https://en.wikipedia.org/wiki/Moreau's_necklace-counting_function) .[\[3\]](http://en.wikipedia.org/wiki/Lyndon_word#cite_note-bpm-3)[\[6\]](http://en.wikipedia.org/wiki/Lyndon_word#cite_note-6)

## Generation

\[
[edit](http://en.wikipedia.org/w/index.php?title=Lyndon_word&action=edit&section=3)\]

[Duval (1988)](http://en.wikipedia.org/wiki/Lyndon_word#CITEREFDuval1988) provides an efficient [algorithm](https://en.wikipedia.org/wiki/Algorithm) for listing the Lyndon words of length at most  with a given alphabet size  in [lexicographic order](https://en.wikipedia.org/wiki/Lexicographic_order). If  is one of the words in the sequence, then the next word after  can be found by the following steps:

1. Repeat and truncate it to a new word of length exactly .
2. As long as the final symbol of is the last symbol in the sorted ordering of the alphabet, remove it, producing a shorter word.
3. Replace the final remaining symbol of by its successor in the sorted ordering of the alphabet.

For example, suppose we are generating the binary Lyndon words of length up to 7, and we have generated up to , then the steps are:

1. Repeat and truncate to get
2. Since the last symbol is 0, it is not the final symbol.
3. Increment the last symbol to obtain .

The worst-case time to generate the successor of a word  by this procedure is .
However, if the words being generated are stored in an [array](https://en.wikipedia.org/wiki/Array_data_structure) of length , and the construction of  from  is performed by adding symbols onto the end of  rather than by making a new copy of , then the average time to generate the successor of  (assuming each word is equally likely) is constant. Therefore, the sequence of all Lyndon words of length at most  can be generated in time proportional to the length of the sequence.<sup>[\[7\]](http://en.wikipedia.org/wiki/Lyndon_word#cite_note-7)</sup> A constant fraction of the words in this sequence have length exactly , so the same procedure can be used to efficiently generate words of length exactly  or words whose length divides , by filtering out the generated words that do not fit these criteria.

## Standard factorization

\[
[edit](http://en.wikipedia.org/w/index.php?title=Lyndon_word&action=edit&section=4)\]

According to the [Chen–Fox–Lyndon theorem](https://en.wikipedia.org/wiki/Chen–Fox–Lyndon_theorem), every string may be formed in a unique way by concatenating a sequence of Lyndon words, in such a way that the words in the sequence are nonincreasing lexicographically.<sup>[\[8\]](http://en.wikipedia.org/wiki/Lyndon_word#cite_note-8)</sup> The final Lyndon word in this sequence is the lexicographically smallest suffix of the given string.<sup>[\[9\]](http://en.wikipedia.org/wiki/Lyndon_word#cite_note-D83-9)</sup> A factorization into a nonincreasing sequence of Lyndon words (the so-called Lyndon factorization) can be constructed in [linear time](https://en.wikipedia.org/wiki/Linear_time).<sup>[\[9\]](http://en.wikipedia.org/wiki/Lyndon_word#cite_note-D83-9)</sup> Lyndon factorizations may be used as part of a bijective variant of the [Burrows–Wheeler transform](https://en.wikipedia.org/wiki/Burrows–Wheeler_transform) for [data compression](https://en.wikipedia.org/wiki/Data_compression),<sup>[\[10\]](http://en.wikipedia.org/wiki/Lyndon_word#cite_note-10)</sup> and in algorithms for [digital geometry](https://en.wikipedia.org/wiki/Digital_geometry).[\[11\]](http://en.wikipedia.org/wiki/Lyndon_word#cite_note-11)

Such factorizations can be written (uniquely) as finite binary trees, with the leaves labelled by the alphabet, with each rightward branch given by the final Lyndon word in the sequence.<sup>[\[12\]](http://en.wikipedia.org/wiki/Lyndon_word#cite_note-FOOTNOTEGlen2012-12)</sup>
Such trees are sometimes called **standard bracketings** and can be taken as factorization of the elements of a [free group](https://en.wikipedia.org/wiki/Free_group) or as the basis elements for a [free Lie algebra](https://en.wikipedia.org/wiki/Free_Lie_algebra). These trees are a special case of [Hall trees](https://en.wikipedia.org/wiki/Hall_word) (as Lyndon words are a special case of Hall words), and so likewise, the Hall words provide a standard order, called the [commutator collecting process](https://en.wikipedia.org/wiki/Commutator_collecting_process) for groups, and basis for Lie algebras.<sup>[\[13\]](http://en.wikipedia.org/wiki/Lyndon_word#cite_note-13)</sup>
Indeed, they provide an explicit construction for the commutators appearing in the [Poincaré–Birkhoff–Witt theorem](https://en.wikipedia.org/wiki/Poincaré–Birkhoff–Witt_theorem) needed for the construction of [universal enveloping algebras](https://en.wikipedia.org/wiki/Universal_enveloping_algebra).

Every Lyndon word can be understood as a [permutation](https://en.wikipedia.org/wiki/Permutation), the **suffix standard permutation**.

### Duval algorithm

\[
[edit](http://en.wikipedia.org/w/index.php?title=Lyndon_word&action=edit&section=5)\]

[Duval (1983)](http://en.wikipedia.org/wiki/Lyndon_word#CITEREFDuval1983) developed an algorithm for finding the standard factorization that runs in linear time and constant space. It iterates over a string trying to find as long a Lyndon word as possible. When it finds one, it adds it to the result list and proceeds to search the remaining part of the string. The resulting list of strings is the standard factorization of the given string. More formal description of the algorithm follows.

Given a string *S* of length *N*, one should proceed with the following steps:

1. Let *m* be the index of the symbol-candidate to be appended to the already collected symbols. Initially, *m* = 1 (indices of symbols in a string start from zero).
2. Let *k* be the index of the symbol we would compare others to. Initially, *k* = 0.
3. While *k* and *m* are less than *N*, compare *S*\[*k*\] (the *k*-th symbol of the string *S*) to *S*\[*m*\]. There are three possible outcomes:
   1. *S*\[*k*\] is equal to *S*\[*m*\]: append *S*\[*m*\] to the current collected symbols. Increment *k* and *m*.
   2. *S*\[*k*\] is less than *S*\[*m*\]: if we append *S*\[*m*\] to the current collected symbols, we'll get a Lyndon word. But we can't add it to the result list yet because it may be just a part of a larger Lyndon word. Thus, just increment *m* and set *k* to 0 so the next symbol would be compared to the first one in the string.
   3. *S*\[*k*\] is greater than *S*\[*m*\]: if we append *S*\[*m*\] to the current collected symbols, it will be neither a Lyndon word nor a possible beginning of one. Thus, add the first *m*−*k* collected symbols to the result list, remove them from the string, set *m* to 1 and *k* to 0 so that they point to the second and the first symbol of the string respectively.
4. When *m* > *N*, it is essentially the same as encountering minus infinity, thus, add the first *m*−*k* collected symbols to the result list after removing them from the string, set *m* to 1 and *k* to 0, and return to the previous step.
5. Add *S* to the result list.

## Connection to de Bruijn sequences

\[
[edit](http://en.wikipedia.org/w/index.php?title=Lyndon_word&action=edit&section=6)\]

If one concatenates together, in lexicographic order, all the Lyndon words that have length dividing a given number *n*, the result is a [de Bruijn sequence](https://en.wikipedia.org/wiki/De_Bruijn_sequence), a circular sequence of symbols such that each possible length-*n* sequence appears exactly once as one of its contiguous subsequences. For example, the concatenation of the binary Lyndon words whose length divides four is

  0 0001 0011 01 0111 1

This construction, together with the efficient generation of Lyndon words, provides an efficient method for constructing a particular de Bruijn sequence in [linear time](https://en.wikipedia.org/wiki/Linear_time) and [logarithmic space](<https://en.wikipedia.org/wiki/L_(complexity)>).[\[14\]](http://en.wikipedia.org/wiki/Lyndon_word#cite_note-14)

## Additional properties and applications

\[
[edit](http://en.wikipedia.org/w/index.php?title=Lyndon_word&action=edit&section=7)\]

Lyndon words have an application to the description of [free Lie algebras](https://en.wikipedia.org/wiki/Free_Lie_algebra), in constructing a basis for the homogeneous part of a given degree; this was Lyndon's original motivation for introducing these words.<sup>[\[4\]](http://en.wikipedia.org/wiki/Lyndon_word#cite_note-m01-4)</sup> Lyndon words may be understood as a special case of [Hall sets](https://en.wikipedia.org/wiki/Hall_set).[\[4\]](http://en.wikipedia.org/wiki/Lyndon_word#cite_note-m01-4)

For prime *p*, the number of irreducible [monic polynomials](https://en.wikipedia.org/wiki/Monic_polynomial) of degree *d* over the field  is the same as the number of Lyndon words of length *d* in an alphabet of *p* symbols; they can be placed into explicit correspondence.[\[15\]](http://en.wikipedia.org/wiki/Lyndon_word#cite_note-FOOTNOTEGolomb1969-15)

A theorem of Radford states that a [shuffle algebra](https://en.wikipedia.org/wiki/Shuffle_algebra) over a field of characteristic 0 can be viewed as a polynomial algebra over the Lyndon words. More precisely, let *A* be an alphabet, let *k* be a field of characteristic 0 (or, more general, a commutative -algebra), and let *R* be the free noncommutative *k*-algebra *k* ⟨ *x<sub>a</sub>* | *a* ∈ *A* ⟩. The words over *A* can then be identified with the "noncommutative monomials" (i.e., products of the *x<sub>a</sub>*) in *R*; namely, we identify a word (*a*<sub>1</sub>,*a*<sub>2</sub>,...,*a<sub>n</sub>*) with the monomial *xa*<sub>1</sub>*x*<sub>*a*<sub>2</sub></sub>...*x<sub>a<sub>n</sub></sub>*. Thus, the words over *A* form a *k*-[vector space](https://en.wikipedia.org/wiki/Vector_space) basis of *R*. Then, a *shuffle product* is defined on *R*; this is a *k*-bilinear, associative and commutative product, which is denoted by ш, and which on the words can be recursively defined by

  1 ш *v* = *v* for any word *v*;
  *u* ш 1 = *u* for any word *u*;
  *ua* ш *vb* = (*u* ш *vb*)*a* + (*ua* ш *v*)*b* for any *a*,*b* ∈ A and any words *u* and *v*.

The *shuffle algebra* on the alphabet *A* is defined to be the additive group *R* endowed with ш as multiplication. Radford's theorem<sup>[\[16\]](http://en.wikipedia.org/wiki/Lyndon_word#cite_note-radf79-16)</sup> now states that the Lyndon words are algebraically independent elements of this shuffle algebra, and generate it; thus, the shuffle algebra is isomorphic to a [polynomial ring](https://en.wikipedia.org/wiki/Polynomial_ring) over *k*, with the indeterminates corresponding to the Lyndon words.[\[16\]](http://en.wikipedia.org/wiki/Lyndon_word#cite_note-radf79-16)

## See also

\[
[edit](http://en.wikipedia.org/w/index.php?title=Lyndon_word&action=edit&section=8)\]

## Notes

\[
[edit](http://en.wikipedia.org/w/index.php?title=Lyndon_word&action=edit&section=9)\]

1. [↑](http://en.wikipedia.org/wiki/Lyndon_word#cite_ref-1) [Lyndon (1954)](http://en.wikipedia.org/wiki/Lyndon_word#CITEREFLyndon1954).
2. [↑](http://en.wikipedia.org/wiki/Lyndon_word#cite_ref-2) [Shirshov (1953)](http://en.wikipedia.org/wiki/Lyndon_word#CITEREFShirshov1953).
3. [1](http://en.wikipedia.org/wiki/Lyndon_word#cite_ref-bpm_3-0) [2](http://en.wikipedia.org/wiki/Lyndon_word#cite_ref-bpm_3-1) [Berstel & Perrin (2007)](http://en.wikipedia.org/wiki/Lyndon_word#CITEREFBerstelPerrin2007); [Melançon (2001)](http://en.wikipedia.org/wiki/Lyndon_word#CITEREFMelançon2001).
4. [1](http://en.wikipedia.org/wiki/Lyndon_word#cite_ref-m01_4-0) [2](http://en.wikipedia.org/wiki/Lyndon_word#cite_ref-m01_4-1) [3](http://en.wikipedia.org/wiki/Lyndon_word#cite_ref-m01_4-2) [Melançon (2001)](http://en.wikipedia.org/wiki/Lyndon_word#CITEREFMelançon2001).
5. [↑](http://en.wikipedia.org/wiki/Lyndon_word#cite_ref-bp07_5-0) [Berstel & Perrin (2007)](http://en.wikipedia.org/wiki/Lyndon_word#CITEREFBerstelPerrin2007).
6. [↑](http://en.wikipedia.org/wiki/Lyndon_word#cite_ref-6) [Ruskey (2003)](http://en.wikipedia.org/wiki/Lyndon_word#CITEREFRuskey2003) provides details of these counts for Lyndon words and several related concepts.
7. [↑](http://en.wikipedia.org/wiki/Lyndon_word#cite_ref-7) [Berstel & Pocchiola (1994)](http://en.wikipedia.org/wiki/Lyndon_word#CITEREFBerstelPocchiola1994).
8. [↑](http://en.wikipedia.org/wiki/Lyndon_word#cite_ref-8) [Melançon (2001)](http://en.wikipedia.org/wiki/Lyndon_word#CITEREFMelançon2001). [Berstel & Perrin (2007)](http://en.wikipedia.org/wiki/Lyndon_word#CITEREFBerstelPerrin2007) write that although this is commonly credited to [Chen, Fox & Lyndon (1958)](http://en.wikipedia.org/wiki/Lyndon_word#CITEREFChenFoxLyndon1958), and follows from results in that paper, it was not stated explicitly until [Schützenberger (1965)](http://en.wikipedia.org/wiki/Lyndon_word#CITEREFSchützenberger1965). It was formulated explicitly by [Shirshov (1958)](http://en.wikipedia.org/wiki/Lyndon_word#CITEREFShirshov1958), see [Schützenberger & Sherman (1963)](http://en.wikipedia.org/wiki/Lyndon_word#CITEREFSchützenbergerSherman1963).
9. [1](http://en.wikipedia.org/wiki/Lyndon_word#cite_ref-D83_9-0) [2](http://en.wikipedia.org/wiki/Lyndon_word#cite_ref-D83_9-1) [Duval (1983)](http://en.wikipedia.org/wiki/Lyndon_word#CITEREFDuval1983).
10. [↑](http://en.wikipedia.org/wiki/Lyndon_word#cite_ref-10) [Gil & Scott (2009)](http://en.wikipedia.org/wiki/Lyndon_word#CITEREFGilScott2009); [Kufleitner (2009)](http://en.wikipedia.org/wiki/Lyndon_word#CITEREFKufleitner2009).
11. [↑](http://en.wikipedia.org/wiki/Lyndon_word#cite_ref-11) [Brlek et al. (2009)](http://en.wikipedia.org/wiki/Lyndon_word#CITEREFBrlekLachaudProvençalReutenauer2009).
12. [↑](http://en.wikipedia.org/wiki/Lyndon_word#cite_ref-FOOTNOTEGlen2012_12-0) [Glen (2012)](http://en.wikipedia.org/wiki/Lyndon_word#CITEREFGlen2012).
13. [↑](http://en.wikipedia.org/wiki/Lyndon_word#cite_ref-13) [Melançon (1992)](http://en.wikipedia.org/wiki/Lyndon_word#CITEREFMelançon1992); [Melançon & Reutenauer (1989)](http://en.wikipedia.org/wiki/Lyndon_word#CITEREFMelançonReutenauer1989); [Hohlweg & Reutenauer (2003)](http://en.wikipedia.org/wiki/Lyndon_word#CITEREFHohlwegReutenauer2003)
14. [↑](http://en.wikipedia.org/wiki/Lyndon_word#cite_ref-14) According to [Berstel & Perrin (2007)](http://en.wikipedia.org/wiki/Lyndon_word#CITEREFBerstelPerrin2007), the sequence generated in this way was first described (with a different generation method) by [Martin (1934)](http://en.wikipedia.org/wiki/Lyndon_word#CITEREFMartin1934), and the connection between it and Lyndon words was observed by [Fredricksen & Maiorana (1978)](http://en.wikipedia.org/wiki/Lyndon_word#CITEREFFredricksenMaiorana1978).
15. [↑](http://en.wikipedia.org/wiki/Lyndon_word#cite_ref-FOOTNOTEGolomb1969_15-0) [Golomb (1969)](http://en.wikipedia.org/wiki/Lyndon_word#CITEREFGolomb1969).
16. [1](http://en.wikipedia.org/wiki/Lyndon_word#cite_ref-radf79_16-0) [2](http://en.wikipedia.org/wiki/Lyndon_word#cite_ref-radf79_16-1) [Radford (1979)](http://en.wikipedia.org/wiki/Lyndon_word#CITEREFRadford1979)

## References

\[
[edit](http://en.wikipedia.org/w/index.php?title=Lyndon_word&action=edit&section=10)\]

- Berstel, Jean; [Perrin, Dominique](https://en.wikipedia.org/wiki/Dominique_Perrin) (2007), ["The origins of combinatorics on words"](http://www-igm.univ-mlv.fr/~berstel/Articles/2007Origins.pdf) (PDF), *[European Journal of Combinatorics](https://en.wikipedia.org/wiki/European_Journal_of_Combinatorics)*, **28** (3): 996–1022, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/j.ejc.2005.07.019](https://doi.org/10.1016%2Fj.ejc.2005.07.019), [MR](<https://en.wikipedia.org/wiki/MR_(identifier)>) [2300777](https://mathscinet.ams.org/mathscinet-getitem?mr=2300777).
- Berstel, J.; Pocchiola, M. (1994), ["Average cost of Duval's algorithm for generating Lyndon words"](http://www-igm.univ-mlv.fr/~berstel/Articles/1994AverageCostDuval.pdf) (PDF), *[Theoretical Computer Science](<https://en.wikipedia.org/wiki/Theoretical_Computer_Science_(journal)>)*, **132** (1–2): 415–425, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/0304-3975(94)00013-1](https://doi.org/10.1016%2F0304-3975%2894%2900013-1), [MR](<https://en.wikipedia.org/wiki/MR_(identifier)>) [1290554](https://mathscinet.ams.org/mathscinet-getitem?mr=1290554).
- Brlek, S.; Lachaud, J.-O.; Provençal, X.; Reutenauer, C. (2009), ["Lyndon + Christoffel = digitally convex"](http://www.lama.univ-savoie.fr/~provencal/articles/BrlekLachaudProvencalReutenauer--LyndonChristoffelConvex.pdf) (PDF), *[Pattern Recognition](<https://en.wikipedia.org/wiki/Pattern_Recognition_(journal)>)*, **42** (10): 2239–2246, [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2009PatRe..42.2239B](https://scixplorer.org/abs/2009PatRe..42.2239B), [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/j.patcog.2008.11.010](https://doi.org/10.1016%2Fj.patcog.2008.11.010).
- Chen, K.-T.; [Fox, R. H.](https://en.wikipedia.org/wiki/Ralph_Fox); [Lyndon, R. C.](https://en.wikipedia.org/wiki/Roger_Lyndon) (1958), "Free differential calculus. IV. The quotient groups of the lower central series", *[Annals of Mathematics](https://en.wikipedia.org/wiki/Annals_of_Mathematics)*, 2nd Ser., **68** (1): 81–95, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.2307/1970044](https://doi.org/10.2307%2F1970044), [JSTOR](<https://en.wikipedia.org/wiki/JSTOR_(identifier)>) [1970044](https://www.jstor.org/stable/1970044), [MR](<https://en.wikipedia.org/wiki/MR_(identifier)>) [0102539](https://mathscinet.ams.org/mathscinet-getitem?mr=0102539).
- Duval, Jean-Pierre (1983), "Factorizing words over an ordered alphabet", *[Journal of Algorithms](https://en.wikipedia.org/wiki/Journal_of_Algorithms)*, **4** (4): 363–381, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/0196-6774(83)90017-2](https://doi.org/10.1016%2F0196-6774%2883%2990017-2).
- Duval, Jean-Pierre (1988), "Génération d'une section des classes de conjugaison et arbre des mots de Lyndon de longueur bornée", *[Theoretical Computer Science](<https://en.wikipedia.org/wiki/Theoretical_Computer_Science_(journal)>)* (in French), **60** (3): 255–283, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/0304-3975(88)90113-2](https://doi.org/10.1016%2F0304-3975%2888%2990113-2), [MR](<https://en.wikipedia.org/wiki/MR_(identifier)>) [0979464](https://mathscinet.ams.org/mathscinet-getitem?mr=0979464).
- Fredricksen, Harold; Maiorana, James (1978), "Necklaces of beads in *k* colors and *k*-ary de Bruijn sequences", *[Discrete Mathematics](<https://en.wikipedia.org/wiki/Discrete_Mathematics_(journal)>)*, **23** (3): 207–210, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/0012-365X(78)90002-X](https://doi.org/10.1016%2F0012-365X%2878%2990002-X), [MR](<https://en.wikipedia.org/wiki/MR_(identifier)>) [0523071](https://mathscinet.ams.org/mathscinet-getitem?mr=0523071).
- Gil, J.; Scott, D. A. (2009), [*A bijective string sorting transform*](http://bijective.dogma.net/00yyy.pdf) (PDF).
- Glen, Amy (2012), ["Combinatorics of Lyndon Words"](https://amyglen.files.wordpress.com/2012/03/melbourne_talk_feb2012.pdf) (PDF), *Mini-Conference: Combinatorics, representations, and structure of Lie type*, University of Melbourne
- [Golomb, Solomon W.](https://en.wikipedia.org/wiki/Solomon_W._Golomb) (1969), "Irreducible polynomials, synchronizing codes, primitive necklaces and cyclotomic algebra", in Bose, R.C.; Dowling, T.A. (eds.), *Combinatorial mathematics and its applications: Proceedings of the conference held at the University of North Carolina at Chapel Hill, April 10–14, 1967*, University of North Carolina monograph series in probability and statistics, vol. 4, University of North Carolina Press, pp. 358–370, [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [9780807878200](https://en.wikipedia.org/wiki/Special:BookSources/9780807878200), [OCLC](<https://en.wikipedia.org/wiki/OCLC_(identifier)>) [941682678](https://search.worldcat.org/oclc/941682678)
- Hohlweg, Christophe; Reutenauer, Christophe (2003), ["Lyndon words, permutations and trees"](https://www.lacim.uqam.ca/~christo/Publiés/2003/LyndonPermPreprint.pdf) (PDF), *[Theoretical Computer Science](<https://en.wikipedia.org/wiki/Theoretical_Computer_Science_(journal)>)*, **307** (1): 173–8, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/S0304-3975(03)00099-9](https://doi.org/10.1016%2FS0304-3975%2803%2900099-9)
- Kufleitner, Manfred (2009), "On bijective variants of the [Burrows-Wheeler transform](https://en.wikipedia.org/wiki/Burrows-Wheeler_transform)", in Holub, Jan; Žďárek, Jan (eds.), [*Prague Stringology Conference*](http://www.stringology.org/event/2009/p07.html), pp. 65–69, [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[0908.0239](https://arxiv.org/abs/0908.0239), [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2009arXiv0908.0239K](https://scixplorer.org/abs/2009arXiv0908.0239K).
- [Lothaire, M.](https://en.wikipedia.org/wiki/M._Lothaire) (1983), [*Combinatorics on words*](https://books.google.com/books?id=UV9_3plEr8wC), Encyclopedia of Mathematics and its Applications, vol. 17, Addison-Wesley Publishing Co., Reading, Mass., [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-201-13516-9](https://en.wikipedia.org/wiki/Special:BookSources/978-0-201-13516-9), [MR](<https://en.wikipedia.org/wiki/MR_(identifier)>) [0675953](https://mathscinet.ams.org/mathscinet-getitem?mr=0675953)
- [Lyndon, R. C.](https://en.wikipedia.org/wiki/Roger_Lyndon) (1954), "On Burnside's problem", *[Transactions of the American Mathematical Society](https://en.wikipedia.org/wiki/Transactions_of_the_American_Mathematical_Society)*, **77** (2): 202–215, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.2307/1990868](https://doi.org/10.2307%2F1990868), [JSTOR](<https://en.wikipedia.org/wiki/JSTOR_(identifier)>) [1990868](https://www.jstor.org/stable/1990868), [MR](<https://en.wikipedia.org/wiki/MR_(identifier)>) [0064049](https://mathscinet.ams.org/mathscinet-getitem?mr=0064049).
- Martin, M. H. (1934), "A problem in arrangements", *[Bulletin of the American Mathematical Society](https://en.wikipedia.org/wiki/Bulletin_of_the_American_Mathematical_Society)*, **40** (12): 859–864, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1090/S0002-9904-1934-05988-3](https://doi.org/10.1090%2FS0002-9904-1934-05988-3), [MR](<https://en.wikipedia.org/wiki/MR_(identifier)>) [1562989](https://mathscinet.ams.org/mathscinet-getitem?mr=1562989).
- Melançon, Guy (1992), ["Combinatorics of Hall trees and Hall words"](https://core.ac.uk/download/pdf/82581798.pdf) (PDF), *[Journal of Combinatorial Theory, Series A](https://en.wikipedia.org/wiki/Journal_of_Combinatorial_Theory,_Series_A)*, **59** (2): 285–308, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/0097-3165(92)90070-B](https://doi.org/10.1016%2F0097-3165%2892%2990070-B)
- Melançon, Guy (2001) \[1994\], ["Lyndon word"](https://www.encyclopediaofmath.org/index.php?title=Lyndon_word), *[Encyclopedia of Mathematics](https://en.wikipedia.org/wiki/Encyclopedia_of_Mathematics)*, EMS Press
- Melançon, Guy; Reutenauer, Christophe (1989), "Lyndon words, free algebras and shuffles", *[Canadian Journal of Mathematics](https://en.wikipedia.org/wiki/Canadian_Journal_of_Mathematics)*, **41** (4): 577–591, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.4153/CJM-1989-025-2](https://doi.org/10.4153%2FCJM-1989-025-2), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [17395250](https://api.semanticscholar.org/CorpusID:17395250)
- Ruskey, Frank (2003), [*Info on necklaces, Lyndon words, De Bruijn sequences*](https://web.archive.org/web/20061002130346/http://www.theory.csc.uvic.ca/~cos/inf/neck/NecklaceInfo.html), archived from [the original](http://www.theory.csc.uvic.ca/~cos/inf/neck/NecklaceInfo.html) on 2006-10-02.
- [Schützenberger, M. P.](https://en.wikipedia.org/wiki/Marcel-Paul_Schützenberger); Sherman, S (1963), "On a formal product over the conjugate classes in a free group", *[Journal of Mathematical Analysis and Applications](https://en.wikipedia.org/wiki/Journal_of_Mathematical_Analysis_and_Applications)*, **7** (3): 482–488, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/0022-247X(63)90070-2](https://doi.org/10.1016%2F0022-247X%2863%2990070-2), [MR](<https://en.wikipedia.org/wiki/MR_(identifier)>) [0158002](https://mathscinet.ams.org/mathscinet-getitem?mr=0158002).
- [Schützenberger, M. P.](https://en.wikipedia.org/wiki/Marcel-Paul_Schützenberger) (1965), "On a factorisation of free monoids", *[Proceedings of the American Mathematical Society](https://en.wikipedia.org/wiki/Proceedings_of_the_American_Mathematical_Society)*, **16** (1): 21–24, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.2307/2033993](https://doi.org/10.2307%2F2033993), [JSTOR](<https://en.wikipedia.org/wiki/JSTOR_(identifier)>) [2033993](https://www.jstor.org/stable/2033993), [MR](<https://en.wikipedia.org/wiki/MR_(identifier)>) [0170971](https://mathscinet.ams.org/mathscinet-getitem?mr=0170971).
- Shirshov, A. I. (1953), "Subalgebras of free Lie algebras", *[Matematicheskii Sbornik](https://en.wikipedia.org/wiki/Matematicheskii_Sbornik)*, New Series, **33** (75): 441–452, [MR](<https://en.wikipedia.org/wiki/MR_(identifier)>) [0059892](https://mathscinet.ams.org/mathscinet-getitem?mr=0059892)
- Shirshov, A. I. (1958), "On free Lie rings", *[Matematicheskii Sbornik](https://en.wikipedia.org/wiki/Matematicheskii_Sbornik)*, New Series, **45** (87): 113–122, [MR](<https://en.wikipedia.org/wiki/MR_(identifier)>) [0099356](https://mathscinet.ams.org/mathscinet-getitem?mr=0099356)
- Radford, David E. (1979), "A natural ring basis for the shuffle algebra and an application to group schemes", *[Journal of Algebra](https://en.wikipedia.org/wiki/Journal_of_Algebra)*, **58** (2): 432–454, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/0021-8693(79)90171-6](https://doi.org/10.1016%2F0021-8693%2879%2990171-6).
