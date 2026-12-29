---
source_url: https://en.wikipedia.org/wiki/Pinsker%27s_inequality
ingested: 2026-12-28
kind: web-capture
title: "Pinsker's inequality"
sha256: 1886d3f0236a2f568555ab3abe1ec5e6c6e50c430c79f82050d0798a5f92fcf4
---
# Pinsker's inequality

In [information theory](https://en.wikipedia.org/wiki/Information_theory), **Pinsker's inequality**, named after its inventor [Mark Semenovich Pinsker](https://en.wikipedia.org/wiki/Mark_Semenovich_Pinsker), is an [inequality](<https://en.wikipedia.org/wiki/Inequality_(mathematics)>) that bounds the [total variation distance](https://en.wikipedia.org/wiki/Total_variation_distance) (or statistical distance) in terms of the [Kullback–Leibler divergence](https://en.wikipedia.org/wiki/Kullback–Leibler_divergence).
The inequality is tight up to constant factors.[\[1\]](https://en.wikipedia.org/wiki/Pinsker%27s_inequality#cite_note-1)

## Formal statement

\[
[edit](https://en.wikipedia.org/w/index.php?title=Pinsker%27s_inequality&action=edit&section=1)\]

Pinsker's inequality states that, if  and  are two [probability distributions](https://en.wikipedia.org/wiki/Probability_distribution) on a [measurable space](https://en.wikipedia.org/wiki/Measurable_space) , then

where

is the [total variation distance](https://en.wikipedia.org/wiki/Total_variation_distance_of_probability_measures) (or statistical distance) between  and  and

is the [Kullback–Leibler divergence](https://en.wikipedia.org/wiki/Kullback–Leibler_divergence) in [nats](<https://en.wikipedia.org/wiki/Nat_(unit)>).  When the sample space  is a [finite set](https://en.wikipedia.org/wiki/Finite_set), the Kullback–Leibler divergence is given by

Note that in terms of the [total variation norm](https://en.wikipedia.org/wiki/Total_variation#Total_variation_of_a_measure)  of the [signed measure](https://en.wikipedia.org/wiki/Signed_measure) , Pinsker's inequality differs from the one given above by a factor of two:

A proof of Pinsker's inequality uses the [partition inequality](https://en.wikipedia.org/wiki/Partition_inequality?action=edit&redlink=1) for [*f*-divergences](https://en.wikipedia.org/wiki/F-divergence).

### Alternative version

\[
[edit](https://en.wikipedia.org/w/index.php?title=Pinsker%27s_inequality&action=edit&section=2)\]


Note that the expression of Pinsker inequality depends on what basis of [logarithm](https://en.wikipedia.org/wiki/Logarithm) is used in the definition of KL-divergence.  is defined using  (logarithm in base ), whereas  is typically defined with  (logarithm in base 2). Then,

Given the above comments, there is an alternative statement of Pinsker's inequality in some literature that relates [information divergence](https://en.wikipedia.org/wiki/Kullback–Leibler_divergence) to variation distance:

i.e.,

in which

is the [(non-normalized) variation distance](https://en.wikipedia.org/wiki/Total_variation) between two [probability density functions](https://en.wikipedia.org/wiki/Probability_density_function)  and   on the same alphabet .[\[2\]](https://en.wikipedia.org/wiki/Pinsker%27s_inequality#cite_note-2)

This form of Pinsker's inequality shows that "convergence in divergence" is a stronger notion than "convergence in variation distance".

A simple proof by [John Pollard](<https://en.wikipedia.org/wiki/John_Pollard_(mathematician)>) is shown by letting :

Here Titu's lemma is also known as [Sedrakyan's inequality](https://en.wikipedia.org/wiki/Sedrakyan's_inequality).

Note that the lower bound from Pinsker's inequality is vacuous for any distributions where , since the total variation distance is at most . For such distributions, an alternative bound can be used, due to [Bretagnolle and Huber](https://en.wikipedia.org/wiki/Bretagnolle–Huber_inequality)<sup>[\[3\]](https://en.wikipedia.org/wiki/Pinsker%27s_inequality#cite_note-3)</sup> (see, also, Tsybakov<sup>[\[4\]](https://en.wikipedia.org/wiki/Pinsker%27s_inequality#cite_note-4)</sup>):

## History

\[
[edit](https://en.wikipedia.org/w/index.php?title=Pinsker%27s_inequality&action=edit&section=3)\]

Pinsker first proved the inequality with a greater constant. The inequality in the above form was proved independently by [Kullback](https://en.wikipedia.org/wiki/Solomon_Kullback), [Csiszár](https://en.wikipedia.org/wiki/Imre_Csiszár), and [Kemperman](https://en.wikipedia.org/wiki/Johannes_Kemperman).[\[5\]](https://en.wikipedia.org/wiki/Pinsker%27s_inequality#cite_note-5)

## Inverse problem

\[
[edit](https://en.wikipedia.org/w/index.php?title=Pinsker%27s_inequality&action=edit&section=4)\]

A precise inverse of the inequality cannot hold:  for every , there are distributions  with  but . An easy example is given by the two-point space  with  and .[\[6\]](https://en.wikipedia.org/wiki/Pinsker%27s_inequality#cite_note-6)

However, an inverse inequality holds on finite spaces  with a constant depending on .<sup>[\[7\]](https://en.wikipedia.org/wiki/Pinsker%27s_inequality#cite_note-7)</sup> More specifically, it can be shown that with the definition  we have for any measure  which is absolutely continuous to

As a consequence, if  has full [support](<https://en.wikipedia.org/wiki/Support_(measure_theory)>) (i.e.  for all ), then

## Proof of Pinsker’s inequality

\[
[edit](https://en.wikipedia.org/w/index.php?title=Pinsker%27s_inequality&action=edit&section=5)\]

**Lemma 1.1 (Pinsker’s inequality)**  *Let  and  be two distributions defined on the universe* . *Then,* [\[8\]](https://en.wikipedia.org/wiki/Pinsker%27s_inequality#cite_note-8)

**Proof:** <u>A special case:</u>

and,

We assume (other case is similar), and let

Since

and when , we conclude that where Thus we have that for this special case.

<u>General case:</u> Let  and  be distributions on  Let  be

and and be

Then,

Define a random variable as We have that Since and we have

■

## See also

\[
[edit](https://en.wikipedia.org/w/index.php?title=Pinsker%27s_inequality&action=edit&section=6)\]

## References

\[
[edit](https://en.wikipedia.org/w/index.php?title=Pinsker%27s_inequality&action=edit&section=7)\]

1. [↑](https://en.wikipedia.org/wiki/Pinsker%27s_inequality#cite_ref-1) Csiszár, Imre; Körner, János (2011). [*Information Theory: Coding Theorems for Discrete Memoryless Systems*](https://books.google.com/books?id=2gsLkQlb8JAC&pg=PA44). Cambridge University Press. p. 44. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [9781139499989](https://en.wikipedia.org/wiki/Special:BookSources/9781139499989).
2. [↑](https://en.wikipedia.org/wiki/Pinsker%27s_inequality#cite_ref-2) Raymond W., Yeung (2008). *Information Theory and Network Coding*. Hong Kong: Springer. p. 26. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-387-79233-0](https://en.wikipedia.org/wiki/Special:BookSources/978-0-387-79233-0).
3. [↑](https://en.wikipedia.org/wiki/Pinsker%27s_inequality#cite_ref-3) Bretagnolle, J.; Huber, C, *Estimation des densités: risque minimax*, Séminaire de Probabilités, XII (Univ. Strasbourg, Strasbourg, 1976/1977), pp. 342–363, Lecture Notes in Math., 649, Springer, Berlin, 1978, Lemma 2.1 (French).
4. [↑](https://en.wikipedia.org/wiki/Pinsker%27s_inequality#cite_ref-4) Tsybakov, Alexandre B., *Introduction to nonparametric estimation*, Revised and extended from the 2004 French original. Translated by Vladimir Zaiats. Springer Series in Statistics. Springer, New York, 2009. xii+214 pp. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-387-79051-0](https://en.wikipedia.org/wiki/Special:BookSources/978-0-387-79051-0), Equation 2.25.
5. [↑](https://en.wikipedia.org/wiki/Pinsker%27s_inequality#cite_ref-5) Tsybakov, Alexandre (2009). [*Introduction to Nonparametric Estimation*](https://archive.org/details/introductiontono00tsyb). Springer. p. [132](https://archive.org/details/introductiontono00tsyb/page/n142). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [9780387790527](https://en.wikipedia.org/wiki/Special:BookSources/9780387790527).
6. [↑](https://en.wikipedia.org/wiki/Pinsker%27s_inequality#cite_ref-6) The divergence becomes infinite whenever one of the two distributions assigns probability zero to an event while the other assigns it a nonzero probability (no matter how small); see e.g. Basu, Mitra; Ho, Tin Kam (2006). [*Data Complexity in Pattern Recognition*](https://books.google.com/books?id=GflBKbzym9oC&pg=PA161). Springer. p. 161. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [9781846281723](https://en.wikipedia.org/wiki/Special:BookSources/9781846281723)..
7. [↑](https://en.wikipedia.org/wiki/Pinsker%27s_inequality#cite_ref-7) See Remark 1 in Sason, Igal; Verdú, Sergio (2015). "Upper bounds on the relative entropy and Rényi divergence as a function of total variation distance for finite alphabets". *2015 IEEE Information Theory Workshop - Fall (ITW)*. pp. 214–218. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1503.03417](https://arxiv.org/abs/1503.03417). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/ITWF.2015.7360766](https://doi.org/10.1109%2FITWF.2015.7360766). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-1-4673-7852-9](https://en.wikipedia.org/wiki/Special:BookSources/978-1-4673-7852-9).
8. [↑](https://en.wikipedia.org/wiki/Pinsker%27s_inequality#cite_ref-8) Tulsiani, Madhur, and Gökalp Demirci. “I[nformation and Coding Theory Lecture 5: October 14, 2014](https://home.ttic.edu/~madhurt/courses/infotheory2014/l5.pdf).” University of Chicago.

## Further reading

\[
[edit](https://en.wikipedia.org/w/index.php?title=Pinsker%27s_inequality&action=edit&section=8)\]

- Thomas M. Cover and Joy A. Thomas: *Elements of Information Theory*, 2nd edition, Willey-Interscience, 2006
- Nicolo Cesa-Bianchi and Gábor Lugosi: *Prediction, Learning, and Games*, Cambridge University Press, 2006
- "A Historical Perspective on Schützenberger-Pinsker Inequalities": [https://telecom-paris.hal.science/hal-04136990/document](https://telecom-paris.hal.science/hal-04136990/document)
