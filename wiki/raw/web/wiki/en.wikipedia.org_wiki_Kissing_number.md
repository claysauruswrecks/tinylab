---
source_url: https://en.wikipedia.org/wiki/Kissing_number
ingested: 2026-12-28
kind: web-capture
title: "Kissing number"
sha256: 6ebaa2971004370a27dc5fd1d65dbb19a78a1271be3ad30d31529336a093219d
---
# Kissing number

[n-dimensional spheres](https://en.wikipedia.org/wiki/N-sphere)in (

*n*+ 1)-dimensional

[Euclidean space](https://en.wikipedia.org/wiki/Euclidean_space)?

In [geometry](https://en.wikipedia.org/wiki/Geometry), the **kissing number** of a [mathematical space](https://en.wikipedia.org/wiki/Mathematical_space) is defined as the greatest number of non-overlapping [unit spheres](https://en.wikipedia.org/wiki/Unit_sphere) that can be arranged in that space such that they each touch a common unit sphere. For a given [sphere packing](https://en.wikipedia.org/wiki/Sphere_packing) (arrangement of [spheres](https://en.wikipedia.org/wiki/Sphere)) in a given space, a kissing number can also be defined for each individual sphere as the number of spheres it touches. For a [lattice](<https://en.wikipedia.org/wiki/Lattice_(group)>) packing, the kissing number is the same for every sphere; but for an arbitrary sphere packing, the kissing number may vary from one sphere to another.

Other names for kissing number that have been used are **Newton number** (after the originator of the problem), and **contact number**.

In general, the **kissing number problem** seeks the maximum possible kissing number for [n-dimensional spheres](https://en.wikipedia.org/wiki/N-sphere) in (*n* + 1)-dimensional [Euclidean space](https://en.wikipedia.org/wiki/Euclidean_space). Ordinary spheres correspond to two-dimensional closed surfaces in three-dimensional space.

Finding the kissing number when centers of spheres are confined to a line (the one-dimensional case) or a plane (two-dimensional case) is trivial. Proving a solution to the three-dimensional case, despite being easy to conceptualise and model in the physical world, eluded mathematicians until the mid-20th century.[\[1\]](https://en.wikipedia.org/wiki/Kissing_number#cite_note-Conway-1)<sup>[\[2\]](https://en.wikipedia.org/wiki/Kissing_number#cite_note-Brass-2)</sup> Solutions in higher dimensions are considerably more challenging, and only a handful of cases have been solved exactly. For others, investigations have determined upper and lower bounds based on the [sum of squares hierarchy](https://en.wikipedia.org/wiki/Sum_of_squares_hierarchy) of [semidefinite programs](https://en.wikipedia.org/wiki/Semidefinite_programming), but not exact solutions.[\[3\]](https://en.wikipedia.org/wiki/Kissing_number#cite_note-Mittlemann-3)

## Known greatest kissing numbers

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kissing_number&action=edit&section=1)\]

### One dimension

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kissing_number&action=edit&section=2)\]

In one dimension,<sup>[\[4\]](https://en.wikipedia.org/wiki/Kissing_number#cite_note-4)</sup> the kissing number is 2:

### Two dimensions

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kissing_number&action=edit&section=3)\]

In two dimensions, the kissing number is 6:

**Proof**: Consider a circle with center C that is touched by circles with centers *C*<sub>1</sub>, *C*<sub>2</sub>, ... Consider the rays CC<sub>i</sub>. These rays all emanate from the same center C, so the sum of angles between adjacent rays is 360°.

Assume by contradiction that there are more than six touching circles. Then at least two adjacent rays, say *CC*<sub>1</sub> and *CC*<sub>2</sub>, are separated by an angle of less than 60°. The segments CC<sub>i</sub> have the same length – 2*r* – for all i. Therefore, the triangle △*CC*<sub>1</sub>*C*<sub>2</sub> is [isosceles](https://en.wikipedia.org/wiki/Isosceles), and its third side – *C*<sub>1</sub>*C*<sub>2</sub> – has a side length of less than 2*r*. Therefore, the circles 1 and 2 intersect – a contradiction.[\[5\]](https://en.wikipedia.org/wiki/Kissing_number#cite_note-5)

### Three dimensions

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kissing_number&action=edit&section=4)\]

In three dimensions, the kissing number is 12, but the correct value was much more difficult to establish than in dimensions one and two. It is easy to arrange 12 spheres so that each touches a central sphere, with a lot of space left over, and it is not obvious that there is no way to pack in a 13th sphere. (In fact, there is so much extra space that any two of the 12 outer spheres can exchange places through a continuous movement without any of the outer spheres losing contact with the center one.) This was the subject of a famous disagreement between mathematicians [Isaac Newton](https://en.wikipedia.org/wiki/Isaac_Newton) and [David Gregory](<https://en.wikipedia.org/wiki/David_Gregory_(mathematician)>). Newton correctly thought that the limit was 12; Gregory thought that a 13th could fit. Some incomplete proofs that Newton was correct were offered in the 19th century, most notably one by [Reinhold Hoppe](https://en.wikipedia.org/wiki/Reinhold_Hoppe), but the first correct proof (according to Brass, Moser, and Pach) did not appear until 1953 by [Schütte](https://en.wikipedia.org/wiki/Kurt_Schütte) and [van der Waerden](https://en.wikipedia.org/wiki/Bartel_Leendert_van_der_Waerden).[\[1\]](https://en.wikipedia.org/wiki/Kissing_number#cite_note-Conway-1)[\[2\]](https://en.wikipedia.org/wiki/Kissing_number#cite_note-Brass-2)[\[6\]](https://en.wikipedia.org/wiki/Kissing_number#cite_note-6)

The twelve neighbors of the central sphere correspond to the maximum bulk [coordination number](https://en.wikipedia.org/wiki/Coordination_number) of an atom in a [crystal lattice](https://en.wikipedia.org/wiki/Crystal_lattice) in which all atoms have the same size (as in a chemical element). A coordination number of 12 is found in a [cubic close-packed](https://en.wikipedia.org/wiki/Cubic_close-packed) or a [hexagonal close-packed](https://en.wikipedia.org/wiki/Hexagonal_close-packed) structure.

### Larger dimensions

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kissing_number&action=edit&section=5)\]

In four dimensions, the kissing number is 24. This was proven in 2003 by Oleg Musin.[\[7\]](https://en.wikipedia.org/wiki/Kissing_number#cite_note-Musin-7)<sup>[\[8\]](https://en.wikipedia.org/wiki/Kissing_number#cite_note-8)</sup> Previously, the answer was thought to be either 24 or 25: it is straightforward to produce a packing of 24 spheres around a central sphere (one can place the spheres at the vertices of a suitably scaled [24-cell](https://en.wikipedia.org/wiki/24-cell) centered at the origin), but, as in the three-dimensional case, there is a lot of space left over — even more, in fact, than for *n* = 3 — so the situation was even less clear.

The existence of the highly symmetrical [E<sub>8</sub> lattice](https://en.wikipedia.org/wiki/E8_lattice) and [Leech lattice](https://en.wikipedia.org/wiki/Leech_lattice) has allowed to determine the kissing number for *n* = 8 (namely, 240) and for *n* = 24 (namely, 196,560).[\[9\]](https://en.wikipedia.org/wiki/Kissing_number#cite_note-9)<sup>[\[10\]](https://en.wikipedia.org/wiki/Kissing_number#cite_note-10)</sup> The kissing number in n [dimensions](https://en.wikipedia.org/wiki/Dimension) is unknown for other values of n.

If arrangements are restricted to *lattice* arrangements, in which the centres of the spheres all lie on points in a [lattice](<https://en.wikipedia.org/wiki/Lattice_(group)>), then this restricted kissing number is known for *n* = 1 to 9 and *n* = 24 dimensions.<sup>[\[11\]](https://en.wikipedia.org/wiki/Kissing_number#cite_note-11)</sup> For 5, 6, and 7 dimensions, the arrangement with the highest known kissing number found so far is the optimal lattice arrangement, but the existence of a non-lattice arrangement with a higher kissing number has not been excluded.

## Some known bounds

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kissing_number&action=edit&section=6)\]

The following table lists some known bounds on the kissing number in various dimensions.[\[12\]](https://en.wikipedia.org/wiki/Kissing_number#cite_note-12)[\[13\]](https://en.wikipedia.org/wiki/Kissing_number#cite_note-13)<sup>[\[14\]](https://en.wikipedia.org/wiki/Kissing_number#cite_note-Machado-14)</sup> The dimensions in which the kissing number is known are listed in boldface.

| Dimension | Lower bound | Upper bound | 
|---|---|---|
| **1** | 2 |  | 
| **2** | [6](https://en.wikipedia.org/wiki/A2_lattice) |  | 
| **3** | [12](https://en.wikipedia.org/wiki/A3_lattice) |  | 
| **4** | [24](https://en.wikipedia.org/wiki/D4_lattice)<sup>[\[7\]](https://en.wikipedia.org/wiki/Kissing_number#cite_note-Musin-7)</sup> |  | 
| 5 | [40](https://en.wikipedia.org/wiki/D5_lattice) | 44 | 
| 6 | [72](https://en.wikipedia.org/wiki/E6_lattice) | 77 | 
| 7 | [126](https://en.wikipedia.org/wiki/E7_lattice) | 134 | 
| **8** | [240](https://en.wikipedia.org/wiki/E8_lattice) |  | 
| 9 | 306 <sup>[\[15\]](https://en.wikipedia.org/wiki/Kissing_number#cite_note-Leech_1971-15)</sup> | 363 | 
| 10 | 510 <sup>[\[16\]](https://en.wikipedia.org/wiki/Kissing_number#cite_note-16)</sup> | 553 | 
| 11 | 604 <sup>[\[17\]](https://en.wikipedia.org/wiki/Kissing_number#cite_note-17)</sup> | 868 | 
| 12 | 841 <sup>[\[18\]](https://en.wikipedia.org/wiki/Kissing_number#cite_note-18)</sup> | 1,355 | 
| 13 | 1,154 <sup>[\[19\]](https://en.wikipedia.org/wiki/Kissing_number#cite_note-19)</sup> | 2,064 | 
| 14 | 1,932 <sup>[\[20\]](https://en.wikipedia.org/wiki/Kissing_number#cite_note-20)</sup> | 3,174 | 
| 15 | 2,564 <sup>[\[15\]](https://en.wikipedia.org/wiki/Kissing_number#cite_note-Leech_1971-15)</sup> | 4,853 | 
| 16 | 4,320 <sup>[\[21\]](https://en.wikipedia.org/wiki/Kissing_number#cite_note-21)</sup> | 7,320 | 
| 17 | 5,730 <sup>[\[22\]](https://en.wikipedia.org/wiki/Kissing_number#cite_note-Cohn-22)</sup> | 10,978 | 
| 18 | 8,358 <sup>[\[23\]](https://en.wikipedia.org/wiki/Kissing_number#cite_note-alexlegeartis-23)</sup> | 16,406 | 
| 19 | 12,460 <sup>[\[24\]](https://en.wikipedia.org/wiki/Kissing_number#cite_note-Felpix_d19-d21-24)</sup> | 24,417 | 
| 20 | 19,448 <sup>[\[22\]](https://en.wikipedia.org/wiki/Kissing_number#cite_note-Cohn-22)</sup> | 36,195 | 
| 21 | 31,560 <sup>[\[24\]](https://en.wikipedia.org/wiki/Kissing_number#cite_note-Felpix_d19-d21-24)</sup> | 53,524 | 
| 22 | 49,896 <sup>[\[25\]](https://en.wikipedia.org/wiki/Kissing_number#cite_note-Leech_1967-25)</sup> | 80,810 | 
| 23 | 93,150 <sup>[\[25\]](https://en.wikipedia.org/wiki/Kissing_number#cite_note-Leech_1967-25)</sup> | 122,351 | 
| **24** | [196,560](https://en.wikipedia.org/wiki/Leech_lattice) |  | 

## Generalization

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kissing_number&action=edit&section=7)\]

The kissing number problem can be generalized to the problem of finding the maximum number of non-overlapping [congruent](<https://en.wikipedia.org/wiki/Congruence_(geometry)>) copies of any [convex body](https://en.wikipedia.org/wiki/Convex_body) that touch a given copy of the body. There are different versions of the problem, depending on whether the copies are only required to be congruent to the original body, [translates](<https://en.wikipedia.org/wiki/Translation_(geometry)>) of the original body, or translated by a lattice. For example, for the [regular tetrahedron](https://en.wikipedia.org/wiki/Regular_tetrahedron), it is known that both the lattice kissing number and the translative kissing number are equal to 18, whereas the congruent kissing number is at least 56.[\[26\]](https://en.wikipedia.org/wiki/Kissing_number#cite_note-26)

## Algorithms

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kissing_number&action=edit&section=8)\]

There are several [approximation algorithms](https://en.wikipedia.org/wiki/Approximation_algorithm) on [intersection graphs](https://en.wikipedia.org/wiki/Intersection_graph) where the approximation ratio depends on the kissing number.<sup>[\[27\]](https://en.wikipedia.org/wiki/Kissing_number#cite_note-27)</sup> For example, there is a polynomial-time 10-approximation algorithm to find a maximum non-intersecting subset of a set of rotated unit squares.

The construction of kissing configurations can be formulated as a discrete [Gram-matrix](https://en.wikipedia.org/wiki/Gram_matrix) completion problem with prescribed inner products<sup>[\[28\]](https://en.wikipedia.org/wiki/Kissing_number#cite_note-PackingStar2025-28)</sup>. Given a dimension  and a finite set of allowed inner products , the objective is to maximize the order  of a real symmetric matrix  satisfying , , , and  for . Matrices are extended by adding rows and columns subject to these constraints, with each feasible matrix establishing . The formulation provides a general framework for the kissing number problem, allowing different algorithms to be developed and refined within the same formulation <sup>[\[28\]](https://en.wikipedia.org/wiki/Kissing_number#cite_note-PackingStar2025-28)</sup>.

## Mathematical statement

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kissing_number&action=edit&section=9)\]

The kissing number problem can be stated as the existence of a solution to a set of [inequalities](<https://en.wikipedia.org/wiki/Inequality_(mathematics)>). Let x<sub>n</sub> be a set of N D-dimensional position vectors of sphere centres. The condition that this set of spheres can lie round the central sphere without overlapping is:[\[29\]](https://en.wikipedia.org/wiki/Kissing_number#cite_note-29)

Thus the problem for each dimension can be expressed in the [existential theory of the reals](https://en.wikipedia.org/wiki/Existential_theory_of_the_reals). However, general methods of solving problems in this form take at least [exponential time](https://en.wikipedia.org/wiki/Exponential_time); that is why this problem has only been solved up to four dimensions. By using additional variables y<sub>nm</sub>, this can be converted to a single [quartic equation](https://en.wikipedia.org/wiki/Quartic_function) in  variables:[\[30\]](https://en.wikipedia.org/wiki/Kissing_number#cite_note-30)

Therefore, to solve the case in *D* = 5 dimensions and *N* = [40](https://en.wikipedia.org/wiki/D5_lattice) + 1 vectors would be equivalent to determining the existence of real solutions to a quartic polynomial in 1025 variables. For the *D* = 24 dimensions and *N* = [196560](https://en.wikipedia.org/wiki/Leech_lattice) + 1, the quartic would have 19,322,732,544 variables. An alternative statement in terms of [distance geometry](https://en.wikipedia.org/wiki/Distance_geometry) is given by the squared distances R<sub>mn</sub> between the m-th and n-th sphere centers:

This must be supplemented with the condition that the [Cayley–Menger determinant](https://en.wikipedia.org/wiki/Cayley–Menger_determinant) is zero for any set of points which forms a (*D* + 1)-simplex in D dimensions, since that volume must be zero. Setting  gives a set of simultaneous polynomial equations in just y which must be solved for real values only. The two methods, being entirely equivalent, have various different uses. For example, in the second case, one can randomly alter the values of the y by small amounts to try to minimise the polynomial in terms of the y.

## See also

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kissing_number&action=edit&section=10)\]

## Notes

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kissing_number&action=edit&section=11)\]

1. [1](https://en.wikipedia.org/wiki/Kissing_number#cite_ref-Conway_1-0) [2](https://en.wikipedia.org/wiki/Kissing_number#cite_ref-Conway_1-1) [Conway, John H.](https://en.wikipedia.org/wiki/John_Horton_Conway); [Neil J.A. Sloane](https://en.wikipedia.org/wiki/Neil_Sloane) (1999). [*Sphere Packings, Lattices and Groups*](https://en.wikipedia.org/wiki/Sphere_Packings,_Lattices_and_Groups) (3rd ed.). New York: Springer-Verlag. p. [21](https://books.google.com/books?id=upYwZ6cQumoC&pg=PA21). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-387-98585-9](https://en.wikipedia.org/wiki/Special:BookSources/0-387-98585-9).
2. [1](https://en.wikipedia.org/wiki/Kissing_number#cite_ref-Brass_2-0) [2](https://en.wikipedia.org/wiki/Kissing_number#cite_ref-Brass_2-1) Brass, Peter; Moser, W. O. J.; [Pach, János](https://en.wikipedia.org/wiki/János_Pach) (2005). *Research problems in discrete geometry*. Springer. p. [93](https://books.google.com/books?hl=en&id=cT7TB20y3A8C&pg=PA93). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-387-23815-9](https://en.wikipedia.org/wiki/Special:BookSources/978-0-387-23815-9).
3. [↑](https://en.wikipedia.org/wiki/Kissing_number#cite_ref-Mittlemann_3-0) Mittelmann, Hans D.; Vallentin, Frank (2010). "High accuracy semidefinite programming bounds for kissing numbers". *[Experimental Mathematics](<https://en.wikipedia.org/wiki/Experimental_Mathematics_(journal)>)*. **19** (2): 174–178. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[0902.1105](https://arxiv.org/abs/0902.1105). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1080/10586458.2010.10129070](https://doi.org/10.1080%2F10586458.2010.10129070). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [218279](https://api.semanticscholar.org/CorpusID:218279).
4. [↑](https://en.wikipedia.org/wiki/Kissing_number#cite_ref-4) Note that in one dimension, "spheres" are just pairs of points separated by two-unit distance. (The [vertical](<https://en.wikipedia.org/wiki/Vertex_(geometry)>) dimension of a one-dimensional illustration is merely evocative.) Unlike in higher dimensions, it is necessary to specify that the interiors of the spheres (the two-unit-length open intervals) do not overlap in order for there to be a finite packing density.
5. [↑](https://en.wikipedia.org/wiki/Kissing_number#cite_ref-5) See also Lemma 3.1 in Marathe, M. V.; Breu, H.; Hunt, H. B.; Ravi, S. S.; Rosenkrantz, D. J. (1995). "Simple heuristics for unit disk graphs". *Networks*. **25** (2): 59. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[math/9409226](https://arxiv.org/abs/math/9409226). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1002/net.3230250205](https://doi.org/10.1002%2Fnet.3230250205).
6. [↑](https://en.wikipedia.org/wiki/Kissing_number#cite_ref-6) Zong, Chuanming (2008). "The kissing number, blocking number and covering number of a convex body". In Goodman, Jacob E.; Pach, János; Pollack, Richard (eds.). *Surveys on Discrete and Computational Geometry*. Contemporary Mathematics. Vol. 453. Providence, RI: American Mathematical Society. pp. 529–548. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1090/conm/453/08812](https://doi.org/10.1090%2Fconm%2F453%2F08812). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [9780821842393](https://en.wikipedia.org/wiki/Special:BookSources/9780821842393). [MR](<https://en.wikipedia.org/wiki/MR_(identifier)>) [2405694](https://mathscinet.ams.org/mathscinet-getitem?mr=2405694)..
7. [1](https://en.wikipedia.org/wiki/Kissing_number#cite_ref-Musin_7-0) [2](https://en.wikipedia.org/wiki/Kissing_number#cite_ref-Musin_7-1) O. R. Musin (2003). "The problem of the twenty-five spheres". *Russ. Math. Surv*. **58** (4): 794–795. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2003RuMaS..58..794M](https://scixplorer.org/abs/2003RuMaS..58..794M). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1070/RM2003v058n04ABEH000651](https://doi.org/10.1070%2FRM2003v058n04ABEH000651). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [250839515](https://api.semanticscholar.org/CorpusID:250839515).
8. [↑](https://en.wikipedia.org/wiki/Kissing_number#cite_ref-8) Pfender, Florian; [Ziegler, Günter M.](https://en.wikipedia.org/wiki/Günter_M._Ziegler) (September 2004). ["Kissing numbers, sphere packings, and some unexpected proofs"](https://www.ams.org/notices/200408/fea-pfender.pdf) (PDF). *Notices of the American Mathematical Society*: 873–883..
9. [↑](https://en.wikipedia.org/wiki/Kissing_number#cite_ref-9) [Levenshtein, Vladimir I.](https://en.wikipedia.org/wiki/Vladimir_Levenshtein) (1979). "О границах для упаковок в n-мерном евклидовом пространстве" \[On bounds for packings in *n*-dimensional Euclidean space\]. *[Doklady Akademii Nauk SSSR](https://en.wikipedia.org/wiki/Doklady_Akademii_Nauk_SSSR)* (in Russian). **245** (6): 1299–1303.
10. [↑](https://en.wikipedia.org/wiki/Kissing_number#cite_ref-10) [Odlyzko, A. M.](https://en.wikipedia.org/wiki/Andrew_Odlyzko); [Sloane, N. J. A.](https://en.wikipedia.org/wiki/N.J.A._Sloane) (1979). ["New bounds on the number of unit spheres that can touch a unit sphere in n dimensions"](https://doi.org/10.1016%2F0097-3165%2879%2990074-8). *[Journal of Combinatorial Theory, Series A](https://en.wikipedia.org/wiki/Journal_of_Combinatorial_Theory,_Series_A)*. **26** (2): 210–214. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/0097-3165(79)90074-8](https://doi.org/10.1016%2F0097-3165%2879%2990074-8).
11. [↑](https://en.wikipedia.org/wiki/Kissing_number#cite_ref-11) [Weisstein, Eric W.](https://en.wikipedia.org/wiki/Eric_W._Weisstein) ["Kissing Number"](https://mathworld.wolfram.com/KissingNumber.html). *[MathWorld](https://en.wikipedia.org/wiki/MathWorld)*.
12. [↑](https://en.wikipedia.org/wiki/Kissing_number#cite_ref-12) ["Table of kissing number bounds"](https://web.archive.org/web/20240621031229/https://dspace.mit.edu/bitstream/handle/1721.1/153312/table.pdf?sequence=8) (PDF). Archived from [the original](https://dspace.mit.edu/bitstream/handle/1721.1/153312/table.pdf?sequence=8) (PDF) on 2024-06-21.
13. [↑](https://en.wikipedia.org/wiki/Kissing_number#cite_ref-13) Henry Cohn. ["Kissing numbers"](https://web.archive.org/web/20261016131539/https://cohn.mit.edu/kissing-numbers/). Archived from [the original](https://cohn.mit.edu/kissing-numbers/) on 2026-10-16. Retrieved 2026-10-16.
14. [↑](https://en.wikipedia.org/wiki/Kissing_number#cite_ref-Machado_14-0) Machado, Fabrício C.; Oliveira, Fernando M. (2018). "Improving the Semidefinite Programming Bound for the Kissing Number by Exploiting Polynomial Symmetry". *[Experimental Mathematics](<https://en.wikipedia.org/wiki/Experimental_Mathematics_(journal)>)*. **27** (3): 362–369. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1609.05167](https://arxiv.org/abs/1609.05167). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1080/10586458.2017.1286273](https://doi.org/10.1080%2F10586458.2017.1286273). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [52903026](https://api.semanticscholar.org/CorpusID:52903026).
15. [1](https://en.wikipedia.org/wiki/Kissing_number#cite_ref-Leech_1971_15-0) [2](https://en.wikipedia.org/wiki/Kissing_number#cite_ref-Leech_1971_15-1) Leech, John; Sloane, N. J. A. (1971). ["Sphere Packings and Error-Correcting Codes"](https://www.cambridge.org/core/journals/canadian-journal-of-mathematics/article/sphere-packings-and-errorcorrecting-codes/6187C0A96E44CDF6BBDCD2DF41F615BC). *Canadian Journal of Mathematics*. **23** (4): 718–745. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.4153/CJM-1971-081-3](https://doi.org/10.4153%2FCJM-1971-081-3).
16. [↑](https://en.wikipedia.org/wiki/Kissing_number#cite_ref-16) Ganzhinov, Mikhail (2025). ["Highly symmetric lines"](https://doi.org/10.1016/j.laa.2025.05.002). *Linear Algebra and Its Applications*. **722**: 12–37. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[2207.08266](https://arxiv.org/abs/2207.08266). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/j.laa.2025.05.002](https://doi.org/10.1016%2Fj.laa.2025.05.002).
17. [↑](https://en.wikipedia.org/wiki/Kissing_number#cite_ref-17) Bianchi, Federico; Kwon, Yongchan; Pappu, Aneesh; Zou, James (2026). "Harnessing the Collective Intelligence of AI Agents in the Wild for New Discoveries". [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[2606.10402](https://arxiv.org/abs/2606.10402) \[[cs.CL](https://arxiv.org/archive/cs.CL)\].
18. [↑](https://en.wikipedia.org/wiki/Kissing_number#cite_ref-18) Takhanov, Rustem; Assylbekov, Zhenisbek; Yun, Stanislav (2026). "Structure of kissing arrangements in  and a place for the 841st sphere". [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[2606.18984](https://arxiv.org/abs/2606.18984) \[[cs.IT](https://arxiv.org/archive/cs.IT)\].
19. [↑](https://en.wikipedia.org/wiki/Kissing_number#cite_ref-19) ["V. A. Zinov'ev, T. Ericson, "New Lower Bounds for Contact Numbers in Small Dimensions", Probl. Peredachi Inf., 35:4 (1999), 3–11; Problems Inform. Transmission, 35:4 (1999), 287–294"](https://www.mathnet.ru/php/archive.phtml?wshow=paper&jrnid=ppi&paperid=457&option_lang=eng).
20. [↑](https://en.wikipedia.org/wiki/Kissing_number#cite_ref-20) Ganzhinov, Mikhail (2025). ["Highly symmetric lines"](https://www.sciencedirect.com/science/article/pii/S0024379525001946). *Linear Algebra and Its Applications*. **722**: 12–37. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[2207.08266](https://arxiv.org/abs/2207.08266). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/j.laa.2025.05.002](https://doi.org/10.1016%2Fj.laa.2025.05.002).
21. [↑](https://en.wikipedia.org/wiki/Kissing_number#cite_ref-21) Barnes, E. S.; Wall, G. E. (1959). ["Some extreme forms defined in terms of Abelian groups"](https://doi.org/10.1017/S1446788700025064). *Journal of the Australian Mathematical Society*. **1**: 47–63. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1017/S1446788700025064](https://doi.org/10.1017%2FS1446788700025064).
22. [1](https://en.wikipedia.org/wiki/Kissing_number#cite_ref-Cohn_22-0) [2](https://en.wikipedia.org/wiki/Kissing_number#cite_ref-Cohn_22-1) Cohn, Henry; Li, Anqi (2024). "Improved kissing numbers in seventeen through twenty-one dimensions". [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[2411.04916](https://arxiv.org/abs/2411.04916) \[[math.MG](https://arxiv.org/archive/math.MG)\].
23. [↑](https://en.wikipedia.org/wiki/Kissing_number#cite_ref-alexlegeartis_23-0) ["GitHub - alexlegeartis/KissingNumbers at cf14c5ef4db6059bbf2e570e3f0ce24edfda243e"](https://github.com/alexlegeartis/KissingNumbers/tree/cf14c5ef4db6059bbf2e570e3f0ce24edfda243e). *[GitHub](https://en.wikipedia.org/wiki/GitHub)*.
24. [1](https://en.wikipedia.org/wiki/Kissing_number#cite_ref-Felpix_d19-d21_24-0) [2](https://en.wikipedia.org/wiki/Kissing_number#cite_ref-Felpix_d19-d21_24-1) ["D19-D21-Kissing/Paper.PDF at main · Felpix-Studios/D19-D21-Kissing"](https://github.com/Felpix-Studios/kissing-number/blob/main/preprints/odd-sign-d19-d21/paper.pdf) (PDF). *[GitHub](https://en.wikipedia.org/wiki/GitHub)*.
25. [1](https://en.wikipedia.org/wiki/Kissing_number#cite_ref-Leech_1967_25-0) [2](https://en.wikipedia.org/wiki/Kissing_number#cite_ref-Leech_1967_25-1) Leech, John (1967). ["Notes on Sphere Packings"](https://www.cambridge.org/core/journals/canadian-journal-of-mathematics/article/notes-on-sphere-packings/E926AB3EA0CB315FB5FAEFDE65719E79). *Canadian Journal of Mathematics*. **19**: 251–267. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.4153/CJM-1967-017-0](https://doi.org/10.4153%2FCJM-1967-017-0).
26. [↑](https://en.wikipedia.org/wiki/Kissing_number#cite_ref-26) Lagarias, Jeffrey C.; Zong, Chuanming (December 2012). ["Mysteries in packing regular tetrahedra"](https://www.ams.org/notices/201211/rtx121101540p.pdf) (PDF). *Notices of the American Mathematical Society*. **59** (11): 1540–1549. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1090/noti918](https://doi.org/10.1090%2Fnoti918).
27. [↑](https://en.wikipedia.org/wiki/Kissing_number#cite_ref-27) Kammer, Frank; Tholey, Torsten (July 2012). ["Approximation Algorithms for Intersection Graphs"](https://opus.bibliothek.uni-augsburg.de/opus4/frontdoor/index/index/docId/1303). *Algorithmica*. **68** (2): 312–336. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/s00453-012-9671-1](https://doi.org/10.1007%2Fs00453-012-9671-1). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [3065780](https://api.semanticscholar.org/CorpusID:3065780).
28. [1](https://en.wikipedia.org/wiki/Kissing_number#cite_ref-PackingStar2025_28-0) [2](https://en.wikipedia.org/wiki/Kissing_number#cite_ref-PackingStar2025_28-1) Ma, Chengdong; Théo Tao Zhaowei; Li, Pengyu; Liu, Minghao; Chen, Haojun; Mao, Zihao; Cheng, Yuan; Qi, Yuan; Yang, Yaodong (2025). "Finding Kissing Numbers with Game-theoretic Reinforcement Learning". [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[2511.13391](https://arxiv.org/abs/2511.13391) \[[cs.LG](https://arxiv.org/archive/cs.LG)\].
29. [↑](https://en.wikipedia.org/wiki/Kissing_number#cite_ref-29) Numbers m and n run from 1 to N;  is the sequence of the N positional vectors. As the condition behind the second universal quantifier () does not change if m and n are exchanged, it is sufficient to let this quantor extend just over . For simplification, the sphere radii are assumed to be 1/2.
30. [↑](https://en.wikipedia.org/wiki/Kissing_number#cite_ref-30) Concerning the matrix , only the entries having *m* \< *n* are needed. Or, equivalently, the matrix can be assumed to be antisymmetric. Anyway, the matrix has just  free scalar variables. In addition, there are N D-dimensional vectors x<sub>n</sub>; these correspond to a matrix  of N column vectors.

## References

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kissing_number&action=edit&section=12)\]

- Cohn, Henry; Li, Anqi (2024). "Improved kissing numbers in seventeen through twenty-one dimensions". [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[2411.04916](https://arxiv.org/abs/2411.04916) \[[math.MG](https://arxiv.org/archive/math.MG)\].
- Ma, Chengdong; Théo Tao Zhaowei; Li, Pengyu; Liu, Minghao; Chen, Haojun; Mao, Zihao; Cheng, Yuan; Qi, Yuan; Yang, Yaodong (2025). "Finding Kissing Numbers with Game-theoretic Reinforcement Learning". [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[2511.13391](https://arxiv.org/abs/2511.13391) \[[cs.LG](https://arxiv.org/archive/cs.LG)\].
- T. Aste and [D. Weaire](https://en.wikipedia.org/wiki/Denis_Weaire) *[The Pursuit of Perfect Packing](https://en.wikipedia.org/wiki/The_Pursuit_of_Perfect_Packing)* (Institute Of Physics Publishing London 2000) [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-7503-0648-3](https://en.wikipedia.org/wiki/Special:BookSources/0-7503-0648-3)
- [Table of the Highest Kissing Numbers Presently Known](https://www.math.rwth-aachen.de/~Gabriele.Nebe/LATTICES/kiss.html) maintained by [Gabriele Nebe](https://en.wikipedia.org/wiki/Gabriele_Nebe) and [Neil Sloane](https://en.wikipedia.org/wiki/Neil_Sloane) (lower bounds)
- [Bachoc, Christine](https://en.wikipedia.org/wiki/Christine_Bachoc); Vallentin, Frank (2008). "New upper bounds for kissing numbers from semidefinite programming". *Journal of the American Mathematical Society*. **21** (3): 909–924. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[math.MG/0608426](https://arxiv.org/abs/math.MG/0608426). [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2008JAMS...21..909B](https://scixplorer.org/abs/2008JAMS...21..909B). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1090/S0894-0347-07-00589-9](https://doi.org/10.1090%2FS0894-0347-07-00589-9). [MR](<https://en.wikipedia.org/wiki/MR_(identifier)>) [2393433](https://mathscinet.ams.org/mathscinet-getitem?mr=2393433). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [204096](https://api.semanticscholar.org/CorpusID:204096).

## External links

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kissing_number&action=edit&section=13)\]

- Grime, James (10 October 2018). ["Kissing Numbers"](https://www.youtube.com/watch?v=LZ7X_YOfJqY) (video). *youtube*. [Brady Haran](https://en.wikipedia.org/wiki/Brady_Haran). [Archived](https://ghostarchive.org/varchive/youtube/20211212/LZ7X_YOfJqY) from the original on 2021-12-12. Retrieved 11 October 2018.
