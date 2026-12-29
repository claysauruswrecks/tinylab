---
source_url: https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma
ingested: 2026-12-28
kind: web-capture
title: "Johnson–Lindenstrauss lemma"
sha256: 9a16bcb5a93d9923669f98dc4da6ae5b0d1fdd8c6a2450368120927a699482be
---
# Johnson–Lindenstrauss lemma

In [mathematics](https://en.wikipedia.org/wiki/Mathematics), the **Johnson–Lindenstrauss lemma** is a result named after [William B. Johnson](<https://en.wikipedia.org/wiki/William_B._Johnson_(mathematician)>) and [Joram Lindenstrauss](https://en.wikipedia.org/wiki/Joram_Lindenstrauss) concerning low-distortion [embeddings](https://en.wikipedia.org/wiki/Embedding) of points from high-dimensional into low-dimensional [Euclidean space](https://en.wikipedia.org/wiki/Euclidean_space). The [lemma](<https://en.wikipedia.org/wiki/Lemma_(mathematics)>) states that a set of points in a high-dimensional space can be embedded into a space of much lower dimension in such a way that distances between the points are [nearly preserved](https://en.wikipedia.org/wiki/Stretch_factor). In the classical proof of the lemma, the embedding is a [random](https://en.wikipedia.org/wiki/Random) [orthogonal projection](https://en.wikipedia.org/wiki/Orthogonal_projection).

The lemma has applications in [compressed sensing](https://en.wikipedia.org/wiki/Compressed_sensing), [manifold learning](https://en.wikipedia.org/wiki/Manifold_learning), [dimensionality reduction](https://en.wikipedia.org/wiki/Dimensionality_reduction),  [graph embedding](https://en.wikipedia.org/wiki/Graph_embedding), [cryptography](https://en.wikipedia.org/wiki/Cryptography)<sup>[\[1\]](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_note-1)</sup> and [natural language processing](https://en.wikipedia.org/wiki/Natural_language_processing). Much of the data stored and manipulated on computers, including text and images, can be represented as points in a high-dimensional space (see [vector space model](https://en.wikipedia.org/wiki/Vector_space_model) for the case of text). However, the essential algorithms for working with such data tend to become bogged down very quickly as dimension increases. <sup>[\[Note 1\]](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_note-3)</sup>  It is therefore desirable to reduce the dimensionality of the data in a way that preserves its relevant structure.

## Statement

\[
[edit](https://en.wikipedia.org/w/index.php?title=Johnson%E2%80%93Lindenstrauss_lemma&action=edit&section=1)\]

Given , a set  of  points in  , and an integer ,<sup>[\[3\]](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_note-4)</sup> there is a [linear map](https://en.wikipedia.org/wiki/Linear_map)  such that

for all .

The formula can be rearranged:

Alternatively, for any  and any integer <sup>[\[Note 2\]](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_note-5)</sup> there exists a linear function  such that the restriction  is -[bi-Lipschitz](https://en.wikipedia.org/wiki/Lipschitz_continuity#Definition).[\[Note 3\]](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_note-6)

Also, the lemma is tight up to a constant factor, i.e. there exists a set of points of size *N* that needs dimension

in order to preserve the distances between all pairs of points within a factor of .[\[4\]](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_note-7)

The classical proof of the lemma takes  to be a scalar multiple of an orthogonal projection  onto a random subspace of dimension  in . An orthogonal projection collapses some dimensions of the space it is applied to, which reduces the length of all vectors, as well as distance between vectors in the space. Under the conditions of the lemma, [concentration of measure](https://en.wikipedia.org/wiki/Concentration_of_measure) ensures there is a nonzero chance that a random orthogonal projection reduces pairwise distances between all points in  by roughly a constant factor . Since the chance is nonzero, such projections must exist, so we can choose one  and set .

To obtain the projection algorithmically, it suffices [with high probability](https://en.wikipedia.org/wiki/With_high_probability) to repeatedly sample orthogonal projection matrices at random. If you keep rolling the dice, you will eventually obtain one in polynomial random time.

## Proof

\[
[edit](https://en.wikipedia.org/w/index.php?title=Johnson%E2%80%93Lindenstrauss_lemma&action=edit&section=2)\]

The proof below is based on the course notes of Afonso Bandeira.[\[5\]](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_note-8)

Construct a [random matrix](https://en.wikipedia.org/wiki/Random_matrix) , obtained by sampling each entry from the standard [normal distribution](https://en.wikipedia.org/wiki/Normal_distribution). Define , then for any nonzero vector , let the projected vector be . Standard geometric arguments show that  is [chi-square distributed](https://en.wikipedia.org/wiki/Chi-squared_distribution), that is, . Thus, it satisfies a [concentration inequality for the chi-squared distribution](https://en.wikipedia.org/wiki/Chi-squared_distribution#Concentration):

By the union bound, the probability that this relation is true for all of is greater than .

When , the probability is nonzero.

More generally, when , the probability is greater than, or equal to , allowing arbitrarily high probability of success per sample, and *a fortiori* polynomial random time.

## Alternate statement

\[
[edit](https://en.wikipedia.org/w/index.php?title=Johnson%E2%80%93Lindenstrauss_lemma&action=edit&section=3)\]

A related lemma is the distributional Johnson-Lindenstrauss lemma. This lemma states that for any  and positive integer , there exists a distribution over  from which the matrix  is drawn such that for  and for any unit-length  vector , the claim below holds.[\[6\]](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_note-9)

One can obtain the JL lemma from the distributional version by setting  and  for some pair *u*,*v* both in *X*. Then the JL lemma follows by a union bound over all such pairs.

## Sparse Johnson-Lindenstrauss transform

\[
[edit](https://en.wikipedia.org/w/index.php?title=Johnson%E2%80%93Lindenstrauss_lemma&action=edit&section=4)\]

### Database-friendly JL transform

\[
[edit](https://en.wikipedia.org/w/index.php?title=Johnson%E2%80%93Lindenstrauss_lemma&action=edit&section=5)\]

(Achlioptas, 2003)<sup>[\[7\]](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_note-10)</sup> proposed "database-friendly" JL transform, using matrices with only entries from (-1, 0, +1).

**Theorem** (Achlioptas, 2003, Theorem 1.1)—Let the random  projection matrix  have entries drawn i.i.d., either from

or from

Given a vector , we define the random projection . Then for any vector , we have

Fix some [unit vector](https://en.wikipedia.org/wiki/Unit_vector) . Define . We have .

Now, since the  are IID, we want to apply a Chernoff concentration bound for  around 1. This requires upper-bounding the [cumulant generating function](https://en.wikipedia.org/wiki/Cumulant_generating_function) (CGF).

**Moment bounds** (Achlioptas, 2003, Section 6)—For any , the moment of  is upper-bound by the standard gaussian :

**Proof**

is easy: just apply the fact that when is odd, since we can decompose it into a product of expectations, and one of those is the expectation of an odd power of Radamacher, which is zero.

Now, the trick is that we can rewrite  as , where each  is a standard gaussian. Then we need to compare:  and


In the top sum, a term  decomposes into a product of expectations, times . The product of expectations is zero, unless the indices  are paired off. In that case, the term  is the square of something, and so

while  is also the square of , and so


In the bottom sum, we run a similar argument with each such term  but in this case, since we have , we find that in each case,


And so, summing all of them up, .

The same argument works for the other case. Specifically, if is distributed like that, then , and the proof goes through exactly the same way.

Now that  is stochastically dominated by the standard gaussian, and , it remains to perform a [Chernoff bound](https://en.wikipedia.org/wiki/Chernoff_bound) for , which requires bounding the cumulant generating function on both ends.

**Proof**

For any , we can compute the cumulant generating function

Similarly, for any ,

So by the standard Chernoff bound method, for any and any ,

The right side is maximized at , at which point we have

That’s one half of the bound done. For the other half, begin with some , and expand the exponential to the second order:

So by the standard Chernoff bound method, for any and any ,

Plug in , and simplify, we find the right side is  and expand to third Taylor power,


### Sparser JL transform on well-spread vectors

\[
[edit](https://en.wikipedia.org/w/index.php?title=Johnson%E2%80%93Lindenstrauss_lemma&action=edit&section=6)\]

(Matoušek, 2008)<sup>[\[8\]](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_note-11)</sup> proposed a variant of the above JL transform that is even more sparsified, though it only works on "well-spread" vectors.

**Theorem** (Matoušek 2008, Theorem 4.1)—Assume that , where  are absolute constants, and *k* is an integer.

Let be a matrix sampled IID with

Then, for any unit vector such that , we have

where .

The above cases are generalized to the case for matrices with independent, mean-zero, unit variance, [subgaussian](https://en.wikipedia.org/wiki/Sub-Gaussian_distribution) entries in (Dirksen, 2016).[\[9\]](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_note-12)

## Speeding up the JL transform

\[
[edit](https://en.wikipedia.org/w/index.php?title=Johnson%E2%80%93Lindenstrauss_lemma&action=edit&section=7)\]

Given *A*, computing the matrix vector product takes  time. There has been some work in deriving distributions for which the matrix vector product can be computed in less than  time.

There are two major lines of work. The first, *Fast Johnson Lindenstrauss Transform* (FJLT),<sup>[\[10\]](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_note-13)</sup> was introduced by Ailon and [Chazelle](https://en.wikipedia.org/wiki/Bernard_Chazelle) in 2006.
This method allows the computation of the matrix vector product in just  for any constant .

Another approach is to build a distribution supported over matrices that are sparse.<sup>[\[11\]](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_note-14)</sup>
This method allows keeping only an  fraction of the entries in the matrix, which means the computation can be done in just  time.
Furthermore, if the vector has only  non-zero entries, the Sparse JL takes time , which may be much less than the  time used by Fast JL.

## Tensorized random projections

\[
[edit](https://en.wikipedia.org/w/index.php?title=Johnson%E2%80%93Lindenstrauss_lemma&action=edit&section=8)\]

It is possible to combine two JL matrices by taking the so-called [face-splitting product](https://en.wikipedia.org/wiki/Khatri–Rao_product#Face-splitting_product), which is defined as the tensor products of the rows (was proposed by [V. Slyusar](https://en.wikipedia.org/wiki/Vadym_Slyusar)<sup>[\[12\]](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_note-Fortiana-15)</sup> in 1996[\[13\]](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_note-slyusar-16)[\[14\]](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_note-slyusar1-17)[\[15\]](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_note-DIPED-18)[\[16\]](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_note-slyusar2-19)<sup>[\[17\]](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_note-general-20)</sup> for [radar](https://en.wikipedia.org/wiki/Radar) and [digital antenna array](https://en.wikipedia.org/wiki/Digital_antenna_array) applications).
More directly, let  and  be two matrices.
Then the [face-splitting product](https://en.wikipedia.org/wiki/Khatri–Rao_product#Face-splitting_product)  is[\[13\]](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_note-slyusar-16)[\[14\]](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_note-slyusar1-17)[\[15\]](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_note-DIPED-18)[\[16\]](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_note-slyusar2-19)[\[17\]](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_note-general-20)

This idea of tensorization was used by Kasiviswanathan et al. for [differential privacy](https://en.wikipedia.org/wiki/Differential_privacy).[\[18\]](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_note-21)

JL matrices defined like this use fewer random bits, and can be applied quickly to vectors that have tensor structure, due to the following identity:[\[15\]](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_note-DIPED-18)

  ,

where  is the element-wise ([Hadamard](<https://en.wikipedia.org/wiki/Hadamard_product_(matrices)>)) product.
Such computations have been used to efficiently compute [polynomial kernels](https://en.wikipedia.org/wiki/Polynomial_kernel) and many other linear-algebra algorithms<sup>\[*[clarification needed](https://en.wikipedia.org/wiki/Wikipedia:Please_clarify)*\]</sup>.[\[19\]](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_note-woodruff-22)

In 2020<sup>[\[20\]](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_note-highdeg-23)</sup> it was shown that if the matrices  are independent  or Gaussian matrices, the combined matrix  satisfies the distributional JL lemma if the number of rows is at least

  .

For large this is as good as the completely random Johnson-Lindenstrauss, but a matching lower bound in the same paper shows that this exponential dependency on is necessary. Alternative JL constructions are suggested to circumvent this.

## See also

\[
[edit](https://en.wikipedia.org/w/index.php?title=Johnson%E2%80%93Lindenstrauss_lemma&action=edit&section=9)\]

## Notes

\[
[edit](https://en.wikipedia.org/w/index.php?title=Johnson%E2%80%93Lindenstrauss_lemma&action=edit&section=10)\]

1. [↑](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_ref-3) For instance, writing about [nearest neighbor search](https://en.wikipedia.org/wiki/Nearest_neighbor_search) in high-dimensional data sets, [Jon Kleinberg](https://en.wikipedia.org/wiki/Jon_Kleinberg) writes: "The more sophisticated algorithms typically achieve a query time that is logarithmic in *n* at the expense of an exponential dependence on the dimension *d*; indeed, even the average case analysis of heuristics such as k-d trees reveal an exponential dependence on *d* in the query time.<sup>[\[2\]](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_note-2)</sup>
2. [↑](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_ref-5) Or any integer
3. [↑](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_ref-6) This result follows from the above result. Sketch of proof: Note  and  for all . Do casework for 1=*N* and 1\<*N*, applying the above result to  in the latter case, noting

## References

\[
[edit](https://en.wikipedia.org/w/index.php?title=Johnson%E2%80%93Lindenstrauss_lemma&action=edit&section=11)\]

1. [↑](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_ref-1) Beullens, Ward; Seiler, Gregor (2022), [*LaBRADOR: Compact Proofs for R1CS from Module-SIS*](https://eprint.iacr.org/2022/1341), 2022/1341, retrieved 2026-10-07
2. [↑](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_ref-2) [Kleinberg, Jon M.](https://en.wikipedia.org/wiki/Jon_Kleinberg) (1997), "Two Algorithms for Nearest-neighbor Search in High Dimensions", *Proceedings of the Twenty-Ninth Annual ACM Symposium on Theory of Computing*, STOC '97, New York, NY, USA: ACM, pp. 599–608, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/258533.258653](https://doi.org/10.1145%2F258533.258653), [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-89791-888-6](https://en.wikipedia.org/wiki/Special:BookSources/0-89791-888-6)
3. [↑](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_ref-4) Fernandez-Granda, Carlos. ["Lecture notes 5: Random projections"](https://cims.nyu.edu/~cfgranda/pages/OBDA_spring16/material/random_projections.pdf) (PDF). p. 6. Lemma 2.6 (Johnson-Lindenstrauss lemma)
4. [↑](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_ref-7) [Larsen, Kasper Green](https://en.wikipedia.org/wiki/Kasper_Green_Larsen); [Nelson, Jelani](https://en.wikipedia.org/wiki/Jelani_Nelson) (2017), "Optimality of the Johnson-Lindenstrauss Lemma", *Proceedings of the 58th Annual IEEE Symposium on Foundations of Computer Science (FOCS)*, pp. 633–638, [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1609.02094](https://arxiv.org/abs/1609.02094), [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/FOCS.2017.64](https://doi.org/10.1109%2FFOCS.2017.64), [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-1-5386-3464-6](https://en.wikipedia.org/wiki/Special:BookSources/978-1-5386-3464-6), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [16745](https://api.semanticscholar.org/CorpusID:16745)
5. [↑](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_ref-8) [MIT 18.S096 (Fall 2015): Topics in Mathematics of Data Science, Lecture 5, Johnson-Lindenstrauss Lemma and Gordons Theorem](https://ocw.mit.edu/courses/18-s096-topics-in-mathematics-of-data-science-fall-2015/f9261308512f6b90e284599f94055bb4_MIT18_S096F15_Ses15_16.pdf)
6. [↑](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_ref-9) [Johnson, William B.](<https://en.wikipedia.org/wiki/William_B._Johnson_(mathematician)>); [Lindenstrauss, Joram](https://en.wikipedia.org/wiki/Joram_Lindenstrauss) (1984), "Extensions of Lipschitz mappings into a Hilbert space", in Beals, Richard; Beck, Anatole; Bellow, Alexandra; et al. (eds.), [*Conference in modern analysis and probability (New Haven, Conn., 1982)*](https://archive.org/details/conferenceinmode0000conf/page/189), Contemporary Mathematics, vol. 26, Providence, RI: American Mathematical Society, pp. [189–206](https://archive.org/details/conferenceinmode0000conf/page/189), [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1090/conm/026/737400](https://doi.org/10.1090%2Fconm%2F026%2F737400), [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-8218-5030-X](https://en.wikipedia.org/wiki/Special:BookSources/0-8218-5030-X), [MR](<https://en.wikipedia.org/wiki/MR_(identifier)>) [0737400](https://mathscinet.ams.org/mathscinet-getitem?mr=0737400), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [117819162](https://api.semanticscholar.org/CorpusID:117819162)
7. [↑](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_ref-10) Achlioptas, Dimitris (June 2003). ["Database-friendly random projections: Johnson-Lindenstrauss with binary coins"](<https://doi.org/10.1016/s0022-0000(03)00025-4>). *Journal of Computer and System Sciences*. **66** (4): 671–687. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/s0022-0000(03)00025-4](https://doi.org/10.1016%2Fs0022-0000%2803%2900025-4). [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [0022-0000](https://search.worldcat.org/issn/0022-0000).
8. [↑](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_ref-11) [Matoušek, Jiří](<https://en.wikipedia.org/wiki/Jiří_Matoušek_(mathematician)>) (September 2008). ["On variants of the Johnson–Lindenstrauss lemma"](https://onlinelibrary.wiley.com/doi/10.1002/rsa.20218). *Random Structures & Algorithms*. **33** (2): 142–156. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1002/rsa.20218](https://doi.org/10.1002%2Frsa.20218). [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [1042-9832](https://search.worldcat.org/issn/1042-9832).
9. [↑](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_ref-12) Dirksen, Sjoerd (2016-10-01). ["Dimensionality Reduction with Subgaussian Matrices: A Unified Theory"](https://link.springer.com/article/10.1007/s10208-015-9280-x). *Foundations of Computational Mathematics*. **16** (5): 1367–1396. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1402.3973](https://arxiv.org/abs/1402.3973). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/s10208-015-9280-x](https://doi.org/10.1007%2Fs10208-015-9280-x). [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [1615-3383](https://search.worldcat.org/issn/1615-3383).
10. [↑](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_ref-13) Ailon, Nir; [Chazelle, Bernard](https://en.wikipedia.org/wiki/Bernard_Chazelle) (2006), "Approximate nearest neighbors and the fast Johnson–Lindenstrauss transform", *Proceedings of the 38th Annual ACM Symposium on Theory of Computing*, New York: ACM Press, pp. 557–563, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/1132516.1132597](https://doi.org/10.1145%2F1132516.1132597), [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [1-59593-134-1](https://en.wikipedia.org/wiki/Special:BookSources/1-59593-134-1), [MR](<https://en.wikipedia.org/wiki/MR_(identifier)>) [2277181](https://mathscinet.ams.org/mathscinet-getitem?mr=2277181), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [490517](https://api.semanticscholar.org/CorpusID:490517)
11. [↑](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_ref-14) [Kane, Daniel M.](<https://en.wikipedia.org/wiki/Daniel_Kane_(mathematician)>); [Nelson, Jelani](https://en.wikipedia.org/wiki/Jelani_Nelson) (2014), "Sparser Johnson-Lindenstrauss Transforms", *[Journal of the ACM](https://en.wikipedia.org/wiki/Journal_of_the_ACM)*, **61** (1): 1, [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1012.1577](https://arxiv.org/abs/1012.1577), [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/2559902](https://doi.org/10.1145%2F2559902), [MR](<https://en.wikipedia.org/wiki/MR_(identifier)>) [3167920](https://mathscinet.ams.org/mathscinet-getitem?mr=3167920), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [7821848](https://api.semanticscholar.org/CorpusID:7821848). A preliminary version of this paper was published in the *Proceedings of the Twenty-Third Annual ACM-SIAM Symposium on Discrete Algorithms*, 2012.
12. [↑](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_ref-Fortiana_15-0) Esteve, Anna; Boj, Eva; Fortiana, Josep (2009), "Interaction terms in distance-based regression", *Communications in Statistics*, **38** (18–20): 3498–3509, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1080/03610920802592860](https://doi.org/10.1080%2F03610920802592860), [MR](<https://en.wikipedia.org/wiki/MR_(identifier)>) [2589790](https://mathscinet.ams.org/mathscinet-getitem?mr=2589790), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [122303508](https://api.semanticscholar.org/CorpusID:122303508)
13. [1](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_ref-slyusar_16-0) [2](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_ref-slyusar_16-1) Slyusar, V. I. (December 27, 1996), ["End products in matrices in radar applications."](http://slyusar.kiev.ua/en/IZV_1998_3.pdf) (PDF), *Radioelectronics and Communications Systems*, **41** (3): 50–53
14. [1](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_ref-slyusar1_17-0) [2](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_ref-slyusar1_17-1) Slyusar, V. I. (1997-05-20), ["Analytical model of the digital antenna array on a basis of face-splitting matrix products."](http://slyusar.kiev.ua/ICATT97.pdf) (PDF), *Proc. ICATT-97, Kyiv*: 108–109
15. [1](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_ref-DIPED_18-0) [2](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_ref-DIPED_18-1) [3](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_ref-DIPED_18-2) Slyusar, V. I. (1997-09-15), ["New operations of matrices product for applications of radars"](http://slyusar.kiev.ua/DIPED_1997.pdf) (PDF), *Proc. Direct and Inverse Problems of Electromagnetic and Acoustic Wave Theory (DIPED-97), Lviv.*: 73–74
16. [1](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_ref-slyusar2_19-0) [2](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_ref-slyusar2_19-1) Slyusar, V. I. (March 13, 1998), ["A Family of Face Products of Matrices and its Properties"](http://slyusar.kiev.ua/FACE.pdf) (PDF), *Cybernetics and Systems Analysis C/C of Kibernetika I Sistemnyi Analiz.- 1999.*, **35** (3): 379–384, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/BF02733426](https://doi.org/10.1007%2FBF02733426), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [119661450](https://api.semanticscholar.org/CorpusID:119661450)
17. [1](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_ref-general_20-0) [2](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_ref-general_20-1) Slyusar, V. I. (2003), ["Generalized face-products of matrices in models of digital antenna arrays with nonidentical channels"](http://slyusar.kiev.ua/en/IZV_2003_10.pdf) (PDF), *Radioelectronics and Communications Systems*, **46** (10): 9–17
18. [↑](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_ref-21) Kasiviswanathan, Shiva Prasad; Rudelson, Mark; Smith, Adam D.; Ullman, Jonathan R. (2010), "The price of privately releasing contingency tables and the spectra of random matrices with correlated rows", in Schulman, Leonard J. (ed.), *Proceedings of the 42nd ACM Symposium on Theory of Computing, STOC 2010, Cambridge, Massachusetts, USA, 5–8 June 2010*, Association for Computing Machinery, pp. 775–784, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/1806689.1806795](https://doi.org/10.1145%2F1806689.1806795), [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-1-4503-0050-6](https://en.wikipedia.org/wiki/Special:BookSources/978-1-4503-0050-6), [OSTI](<https://en.wikipedia.org/wiki/OSTI_(identifier)>) [990798](https://www.osti.gov/biblio/990798), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [5714334](https://api.semanticscholar.org/CorpusID:5714334)
19. [↑](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_ref-woodruff_22-0) Woodruff, David P. (2014), *Sketching as a Tool for Numerical Linear Algebra*, Foundations and Trends in Theoretical Computer Science, vol. 10, [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1411.4357](https://arxiv.org/abs/1411.4357), [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1561/0400000060](https://doi.org/10.1561%2F0400000060), [MR](<https://en.wikipedia.org/wiki/MR_(identifier)>) [3285427](https://mathscinet.ams.org/mathscinet-getitem?mr=3285427), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [51783444](https://api.semanticscholar.org/CorpusID:51783444)
20. [↑](https://en.wikipedia.org/wiki/Johnson%E2%80%93Lindenstrauss_lemma#cite_ref-highdeg_23-0) Ahle, Thomas; Kapralov, Michael; Knudsen, Jakob; [Pagh, Rasmus](https://en.wikipedia.org/wiki/Rasmus_Pagh); Velingker, Ameya; Woodruff, David; Zandieh, Amir (2020), "Oblivious Sketching of High-Degree Polynomial Kernels", *ACM-SIAM Symposium on Discrete Algorithms*, Association for Computing Machinery, pp. 141–160, [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1909.01410](https://arxiv.org/abs/1909.01410), [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1137/1.9781611975994.9](https://doi.org/10.1137%2F1.9781611975994.9), [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-1-61197-599-4](https://en.wikipedia.org/wiki/Special:BookSources/978-1-61197-599-4)

## Further reading

\[
[edit](https://en.wikipedia.org/w/index.php?title=Johnson%E2%80%93Lindenstrauss_lemma&action=edit&section=12)\]

- Achlioptas, Dimitris (2003), "Database-friendly random projections: Johnson–Lindenstrauss with binary coins", *[Journal of Computer and System Sciences](https://en.wikipedia.org/wiki/Journal_of_Computer_and_System_Sciences)*, **66** (4): 671–687, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/S0022-0000(03)00025-4](https://doi.org/10.1016%2FS0022-0000%2803%2900025-4), [MR](<https://en.wikipedia.org/wiki/MR_(identifier)>) [2005771](https://mathscinet.ams.org/mathscinet-getitem?mr=2005771). Journal version of a paper previously appearing at PODC 2001.
- [Baraniuk, Richard](https://en.wikipedia.org/wiki/Richard_Baraniuk); Davenport, Mark; [DeVore, Ronald](https://en.wikipedia.org/wiki/Ronald_DeVore); Wakin, Michael (2008), "A simple proof of the restricted isometry property for random matrices", *[Constructive Approximation](https://en.wikipedia.org/wiki/Constructive_Approximation)*, **28** (3): 253–263, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/s00365-007-9003-x](https://doi.org/10.1007%2Fs00365-007-9003-x), [hdl](<https://en.wikipedia.org/wiki/Hdl_(identifier)>):[1911/21683](https://hdl.handle.net/1911%2F21683), [MR](<https://en.wikipedia.org/wiki/MR_(identifier)>) [2453366](https://mathscinet.ams.org/mathscinet-getitem?mr=2453366), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [15911073](https://api.semanticscholar.org/CorpusID:15911073).
- Dasgupta, Sanjoy; Gupta, Anupam (2003), ["An elementary proof of a theorem of Johnson and Lindenstrauss"](http://cseweb.ucsd.edu/~dasgupta/papers/jl.pdf) (PDF), *Random Structures & Algorithms*, **22** (1): 60–65, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1002/rsa.10073](https://doi.org/10.1002%2Frsa.10073), [MR](<https://en.wikipedia.org/wiki/MR_(identifier)>) [1943859](https://mathscinet.ams.org/mathscinet-getitem?mr=1943859), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [10327785](https://api.semanticscholar.org/CorpusID:10327785).
- [Landweber, Peter](https://en.wikipedia.org/wiki/Peter_Landweber); Lazar, Emanuel A.; Patel, Neel (2016), "On fiber diameters of continuous maps", *[American Mathematical Monthly](https://en.wikipedia.org/wiki/American_Mathematical_Monthly)*, **123** (4): 392–397, [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1503.07597](https://arxiv.org/abs/1503.07597), [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.4169/amer.math.monthly.123.4.392](https://doi.org/10.4169%2Famer.math.monthly.123.4.392), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [51751732](https://api.semanticscholar.org/CorpusID:51751732)
- Slyusar, V. I. (1997-05-20), ["Analytical model of the digital antenna array on a basis of face-splitting matrix products."](http://slyusar.kiev.ua/ICATT97.pdf) (PDF), *Proc. ICATT-97, Kyiv*: 108–109
- Slyusar, V. I. (March 13, 1998), ["A Family of Face Products of Matrices and its Properties"](http://slyusar.kiev.ua/FACE.pdf) (PDF), *Cybernetics and Systems Analysis C/C of Kibernetika I Sistemnyi Analiz.- 1999.*, **35** (3): 379–384, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/BF02733426](https://doi.org/10.1007%2FBF02733426), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [119661450](https://api.semanticscholar.org/CorpusID:119661450).
- [*The Modern Algorithmic Toolbox Lecture #4: Dimensionality Reduction*](https://web.stanford.edu/class/cs168/l/l4.pdf) (PDF), 2023
