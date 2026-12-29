---
source_url: https://en.wikipedia.org/wiki/Orthogonal_Procrustes_problem
ingested: 2026-12-28
kind: web-capture
title: "Orthogonal Procrustes problem"
sha256: c4f5fa943a9ddf70da781455ea40b7c27763e2c41b2398c7eae98b2c28848a98
---
# Orthogonal Procrustes problem

The **orthogonal Procrustes problem**<sup>[\[1\]](https://en.wikipedia.org/wiki/Orthogonal_Procrustes_problem#cite_note-1)</sup> is a [matrix approximation](https://en.wikipedia.org/wiki/Matrix_approximation) problem in [linear algebra](https://en.wikipedia.org/wiki/Linear_algebra).  In its classical form, one is given two [matrices](<https://en.wikipedia.org/wiki/Matrix_(mathematics)>)  and  and asked to find an [orthogonal matrix](https://en.wikipedia.org/wiki/Orthogonal_matrix)  which most closely maps  to .[\[2\]](https://en.wikipedia.org/wiki/Orthogonal_Procrustes_problem#cite_note-2)<sup>[\[3\]](https://en.wikipedia.org/wiki/Orthogonal_Procrustes_problem#cite_note-3)</sup> Specifically, the orthogonal Procrustes problem is an [optimization problem](https://en.wikipedia.org/wiki/Optimization_problem) given by

where  denotes the [Frobenius norm](https://en.wikipedia.org/wiki/Frobenius_norm).  This is a special case of [Wahba's problem](https://en.wikipedia.org/wiki/Wahba's_problem) (with identical weights; instead of considering two matrices, in Wahba's problem the columns of the matrices are considered as individual vectors). Another difference is that Wahba's problem tries to find a proper rotation matrix instead of just an orthogonal one.

The name [Procrustes](https://en.wikipedia.org/wiki/Procrustes) refers to a bandit from Greek mythology who made his victims fit his bed by either stretching their limbs or cutting them off.

## Solution

\[
[edit](https://en.wikipedia.org/w/index.php?title=Orthogonal_Procrustes_problem&action=edit&section=1)\]

This problem was originally solved by [Peter Schönemann](https://en.wikipedia.org/wiki/Peter_Schönemann) in a 1964 thesis, and shortly after appeared in the journal Psychometrika.[\[4\]](https://en.wikipedia.org/wiki/Orthogonal_Procrustes_problem#cite_note-4)

This problem is equivalent to finding the nearest orthogonal matrix to a given matrix , i.e. solving the *closest orthogonal approximation problem*

  .

To find matrix , one uses the [singular value decomposition](https://en.wikipedia.org/wiki/Singular_value_decomposition) (for which the entries of  are non-negative)

to write

### Proof of Solution

\[
[edit](https://en.wikipedia.org/w/index.php?title=Orthogonal_Procrustes_problem&action=edit&section=2)\]

One proof depends on the basic properties of the [Frobenius inner product](https://en.wikipedia.org/wiki/Frobenius_inner_product) that induces the [Frobenius norm](https://en.wikipedia.org/wiki/Frobenius_norm):

  This quantity is an orthogonal matrix (as it is a product of orthogonal matrices) and thus the expression is maximised when equals the identity matrix . Thus

where is the solution for the optimal value of that minimizes the norm squared .

## Generalized/constrained Procrustes problems

\[
[edit](https://en.wikipedia.org/w/index.php?title=Orthogonal_Procrustes_problem&action=edit&section=3)\]

There are a number of related problems to the classical orthogonal Procrustes problem.  One might generalize it by seeking the closest matrix in which the columns are [orthogonal](https://en.wikipedia.org/wiki/Orthogonal), but not necessarily [orthonormal](https://en.wikipedia.org/wiki/Orthonormal).[\[5\]](https://en.wikipedia.org/wiki/Orthogonal_Procrustes_problem#cite_note-5)

Alternately, one might constrain it by only allowing [rotation matrices](https://en.wikipedia.org/wiki/Rotation_matrix) (i.e. orthogonal matrices with [determinant](https://en.wikipedia.org/wiki/Determinant) 1, also known as [special orthogonal matrices](https://en.wikipedia.org/wiki/Orthogonal_matrix)).  In this case, one can write (using the above decomposition )

where  is a modified , with the smallest singular value replaced by  (+1 or -1), and the other singular values replaced by 1, so that the determinant of R is guaranteed to be positive.<sup>[\[6\]](https://en.wikipedia.org/wiki/Orthogonal_Procrustes_problem#cite_note-6)</sup> For more information, see the [Kabsch algorithm](https://en.wikipedia.org/wiki/Kabsch_algorithm).

## See also

\[
[edit](https://en.wikipedia.org/w/index.php?title=Orthogonal_Procrustes_problem&action=edit&section=4)\]

## References

\[
[edit](https://en.wikipedia.org/w/index.php?title=Orthogonal_Procrustes_problem&action=edit&section=5)\]

1. [↑](https://en.wikipedia.org/wiki/Orthogonal_Procrustes_problem#cite_ref-1) Gower, J.C; Dijksterhuis, G.B. (2004), *Procrustes Problems*, Oxford University Press
2. [↑](https://en.wikipedia.org/wiki/Orthogonal_Procrustes_problem#cite_ref-2) Hurley, J.R.; Cattell, R.B. (1962), "Producing direct rotation to test a hypothesized factor structure", *Behavioral Science*, **7** (2): 258–262, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1002/bs.3830070216](https://doi.org/10.1002%2Fbs.3830070216)
3. [↑](https://en.wikipedia.org/wiki/Orthogonal_Procrustes_problem#cite_ref-3) Golub, G.H.; Van Loan, C. (2013). *Matrix Computations* (4 ed.). JHU Press. p. 327. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-1421407944](https://en.wikipedia.org/wiki/Special:BookSources/978-1421407944).
4. [↑](https://en.wikipedia.org/wiki/Orthogonal_Procrustes_problem#cite_ref-4) [Schönemann, P.H.](https://en.wikipedia.org/wiki/Peter_Schönemann) (1966), ["A generalized solution of the orthogonal Procrustes problem"](https://web.stanford.edu/class/cs273/refs/procrustes.pdf) (PDF), *Psychometrika*, **31**: 1–10, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/BF02289451](https://doi.org/10.1007%2FBF02289451), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [121676935](https://api.semanticscholar.org/CorpusID:121676935).
5. [↑](https://en.wikipedia.org/wiki/Orthogonal_Procrustes_problem#cite_ref-5) Everson, R (1997), [*Orthogonal, but not Orthonormal, Procrustes Problems*](http://empslocal.ex.ac.uk/people/staff/reverson/uploads/Site/procrustes.pdf) (PDF)
6. [↑](https://en.wikipedia.org/wiki/Orthogonal_Procrustes_problem#cite_ref-6) Eggert, DW; Lorusso, A; Fisher, RB (1997), "Estimating 3-D rigid body transformations: a comparison of four major algorithms", *Machine Vision and Applications*, **9** (5): 272–290, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/s001380050048](https://doi.org/10.1007%2Fs001380050048), [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [1611749](https://api.semanticscholar.org/CorpusID:1611749)
