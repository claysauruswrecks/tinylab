---
source_url: https://en.wikipedia.org/wiki/Polar_decomposition
ingested: 2026-12-28
kind: web-capture
title: "Polar decomposition"
sha256: f669244e9d40cfcde2258b19de081a933f1ea5efcdfa6bc681490b19b1f1d326
---
# Polar decomposition

In [mathematics](https://en.wikipedia.org/wiki/Mathematics), the **polar decomposition** of a square [real](https://en.wikipedia.org/wiki/Real_number) or [complex](https://en.wikipedia.org/wiki/Complex_number) [matrix](<https://en.wikipedia.org/wiki/Matrix_(mathematics)>)  is a [factorization](https://en.wikipedia.org/wiki/Matrix_decomposition) of the form , where  is a [unitary matrix](https://en.wikipedia.org/wiki/Unitary_matrix), and  is a [positive semi-definite](https://en.wikipedia.org/wiki/Positive_semi-definite_matrix) [Hermitian matrix](https://en.wikipedia.org/wiki/Hermitian_matrix) ( is an [orthogonal matrix](https://en.wikipedia.org/wiki/Orthogonal_matrix), and  is a positive semi-definite [symmetric matrix](https://en.wikipedia.org/wiki/Symmetric_matrix) in the real case), both square and of the same size.<sup>[\[1\]](https://en.wikipedia.org/wiki/Polar_decomposition#cite_note-1)</sup> It was first introduced by French engineer [Léon Autonne](https://en.wikipedia.org/wiki/Léon_Autonne) in 1902.[\[2\]](https://en.wikipedia.org/wiki/Polar_decomposition#cite_note-2)

If a real  matrix  is interpreted as a [linear transformation](https://en.wikipedia.org/wiki/Linear_transformation) of -dimensional [space](https://en.wikipedia.org/wiki/Cartesian_space) , the polar decomposition separates it into a [rotation](<https://en.wikipedia.org/wiki/Rotation_(geometry)>) or [reflection](<https://en.wikipedia.org/wiki/Reflection_(geometry)>)  of  and a [scaling](<https://en.wikipedia.org/wiki/Scaling_(geometry)>) of the space along a set of  orthogonal axes.

The polar decomposition of a square matrix  always exists. If  is [invertible](https://en.wikipedia.org/wiki/Invertible_matrix), the decomposition is unique, and the factor  will be [positive-definite](https://en.wikipedia.org/wiki/Positive-definite_matrix). In that case,  can be written uniquely in the form , where  is unitary, and  is the unique self-adjoint [logarithm](https://en.wikipedia.org/wiki/Logarithm_of_a_matrix) of the matrix .<sup>[\[3\]](https://en.wikipedia.org/wiki/Polar_decomposition#cite_note-3)</sup> This decomposition is useful in computing the [fundamental group](https://en.wikipedia.org/wiki/Fundamental_group) of (matrix) [Lie groups](https://en.wikipedia.org/wiki/Lie_group).[\[4\]](https://en.wikipedia.org/wiki/Polar_decomposition#cite_note-4)

The polar decomposition can also be defined as , where is a symmetric positive-definite matrix with the same eigenvalues as but different eigenvectors.

The polar decomposition of a matrix can be seen as the matrix analog of the [polar form](https://en.wikipedia.org/wiki/Complex_number#Polar_form) of a [complex number](https://en.wikipedia.org/wiki/Complex_number)  as , where  is its [absolute value](https://en.wikipedia.org/wiki/Absolute_value#Complex_numbers) (a non-negative [real number](https://en.wikipedia.org/wiki/Real_number)), and  is a complex number with unit norm (an element of the [circle group](https://en.wikipedia.org/wiki/Circle_group)).

The definition  may be extended to rectangular matrices  by requiring  to be a [semi-unitary](https://en.wikipedia.org/wiki/Semi-orthogonal_matrix) matrix, and  to be a positive-semidefinite Hermitian matrix. The decomposition always exists, and  is always unique. The matrix  is unique if and only if  has full rank.[\[5\]](https://en.wikipedia.org/wiki/Polar_decomposition#cite_note-higham1990-5)

## Geometric interpretation

\[
[edit](https://en.wikipedia.org/w/index.php?title=Polar_decomposition&action=edit&section=1)\]

A real square  matrix  can be interpreted as the [linear transformation](https://en.wikipedia.org/wiki/Linear_transformation) of  that takes a column vector  to .  Then, in the polar decomposition , the factor  is an  real orthogonal matrix.  The polar decomposition then can be seen as expressing the linear transformation defined by  into a [scaling](<https://en.wikipedia.org/wiki/Scaling_(geometry)>) of the space  along each eigenvector  of  by a scale factor  (the action of ), followed by a rotation of  (the action of ).

Alternatively, the decomposition expresses the transformation defined by as a rotation () followed by a scaling () along certain orthogonal directions. The scale factors are the same, but the directions are different.

## Properties

\[
[edit](https://en.wikipedia.org/w/index.php?title=Polar_decomposition&action=edit&section=2)\]

Let  be a complex  matrix with polar decomposition  Then the polar decomposition of the [complex conjugate](https://en.wikipedia.org/wiki/Complex_conjugate) of  is given by  Note that
gives the corresponding polar decomposition of the [determinant](https://en.wikipedia.org/wiki/Determinant) of *A*, since  and  In particular, if  has determinant 1, then both  and  have determinant 1.

The positive-semidefinite matrix *P* is always unique, even if *A* is [singular](https://en.wikipedia.org/wiki/Singular_matrices), and can be obtained as
where  denotes the [conjugate transpose](https://en.wikipedia.org/wiki/Conjugate_transpose) of . Here  is a positive-semidefinite Hermitian matrix and, therefore, has a unique positive-semidefinite Hermitian [square root](https://en.wikipedia.org/wiki/Square_root_of_a_matrix).<sup>[\[6\]](https://en.wikipedia.org/wiki/Polar_decomposition#cite_note-6)</sup> If *A* is invertible, then *P* is positive-definite, thus also invertible, and the matrix *U* is uniquely determined by

### Relation to the SVD

\[
[edit](https://en.wikipedia.org/w/index.php?title=Polar_decomposition&action=edit&section=3)\]

In terms of the [singular value decomposition](https://en.wikipedia.org/wiki/Singular_value_decomposition) (SVD) of , , one has
where , , and  are unitary matrices ([orthogonal](https://en.wikipedia.org/wiki/Orthogonal_matrix) if the field is the reals ). This confirms that  is positive-definite, and  is unitary. Thus, the existence of the SVD is equivalent to the existence of polar decomposition.

One can also decompose in the form Here is the same as before, and is given by This is known as the left polar decomposition, whereas the previous decomposition is known as the right polar decomposition. Left polar decomposition is also known as reverse polar decomposition.

The **polar decomposition** of a square invertible real matrix  is of the form
where  is a [positive-definite](https://en.wikipedia.org/wiki/Positive-semidefinite_matrix) [matrix](https://en.wikipedia.org/wiki/Hermitian_matrix), and  is an orthogonal matrix.

### Relation to normal matrices

\[
[edit](https://en.wikipedia.org/w/index.php?title=Polar_decomposition&action=edit&section=4)\]

The matrix  with polar decomposition  is [normal](https://en.wikipedia.org/wiki/Normal_matrix) if and only if  and  [commute](https://en.wikipedia.org/wiki/Commuting_matrices) (), or equivalently, they are [simultaneously diagonalizable](https://en.wikipedia.org/wiki/Diagonalizable_matrix#Simultaneous_diagonalization).

## Construction and proofs of existence

\[
[edit](https://en.wikipedia.org/w/index.php?title=Polar_decomposition&action=edit&section=5)\]

The core idea behind the construction of the polar decomposition is similar to that used to compute the [singular-value decomposition](https://en.wikipedia.org/wiki/Singular-value_decomposition).

### Derivation for normal matrices

\[
[edit](https://en.wikipedia.org/w/index.php?title=Polar_decomposition&action=edit&section=6)\]

If  is [normal](https://en.wikipedia.org/wiki/Normal_matrix), then it is unitarily equivalent to a diagonal matrix:  for some unitary matrix  and some diagonal matrix  This makes the derivation of its polar decomposition particularly straightforward, as we can then write

where  is the matrix of absolute diagonal values, and  is a diagonal matrix containing the *phases* of the elements of  that is,  when , and  when

The polar decomposition is thus with and diagonal in the eigenbasis of and having eigenvalues equal to the phases and absolute values of those of respectively.

### Derivation for invertible matrices

\[
[edit](https://en.wikipedia.org/w/index.php?title=Polar_decomposition&action=edit&section=7)\]

From the [singular-value decomposition](https://en.wikipedia.org/wiki/Singular-value_decomposition), it can be shown that a matrix  is invertible if and only if  (equivalently, ) is. Moreover, this is true if and only if the eigenvalues of  are all not zero.[\[7\]](https://en.wikipedia.org/wiki/Polar_decomposition#cite_note-7)

In this case, the polar decomposition is directly obtained by writing and observing that is unitary. To see this, we can exploit the spectral decomposition of to write .

In this expression,  is unitary because  is. To show that also  is unitary, we can use the [SVD](https://en.wikipedia.org/wiki/Singular-value_decomposition) to write , so that 
where again  is unitary by construction.

Yet another way to directly show the unitarity of  is to note that, writing the [SVD](https://en.wikipedia.org/wiki/Singular-value_decomposition) of  in terms of rank-1 matrices as , where are the singular values of , we have 
 
which directly implies the unitarity of  because a matrix is unitary if and only if its singular values have unitary absolute value.

Note how, from the above construction, it follows that *the unitary matrix in the polar decomposition of an invertible matrix is uniquely defined*.

### General derivation

\[
[edit](https://en.wikipedia.org/w/index.php?title=Polar_decomposition&action=edit&section=8)\]

The SVD of a square matrix  reads , with  unitary matrices, and  a diagonal, positive semi-definite matrix. By simply inserting an additional pair of s or s, we obtain the two forms of the polar decomposition of :More generally, if  is some rectangular  matrix, its SVD can be written as  where now  and  are isometries with dimensions  and , respectively, where , and  is again a diagonal positive semi-definite square matrix with dimensions . We can now apply the same reasoning used in the above equation to write , but now  is not in general unitary. Nonetheless,  has the same support and range as , and it satisfies  and . This makes  into an isometry when its action is restricted onto the support of , that is, it means that  is a [partial isometry](https://en.wikipedia.org/wiki/Partial_isometry).

As an explicit example of this more general case, consider the SVD of the following matrix:We then havewhich is an isometry, but not unitary. On the other hand, if we consider the decomposition ofwe findwhich is a partial isometry (but not an isometry).

## Bounded operators on Hilbert space

\[
[edit](https://en.wikipedia.org/w/index.php?title=Polar_decomposition&action=edit&section=9)\]

The **polar decomposition** of any [bounded linear operator](https://en.wikipedia.org/wiki/Bounded_linear_operator) *A* between complex [Hilbert spaces](https://en.wikipedia.org/wiki/Hilbert_space) is a canonical factorization as the product of a [partial isometry](https://en.wikipedia.org/wiki/Partial_isometry) and a non-negative operator.

The polar decomposition for matrices generalizes as follows: if *A* is a bounded linear operator then there is a unique factorization of *A* as a product *A* = *UP* where *U* is a partial isometry, *P* is a non-negative self-adjoint operator and the initial space of *U* is the closure of the range of *P*.

The operator *U* must be weakened to a partial isometry, rather than unitary, because of the following issues. If *A* is the [one-sided shift](https://en.wikipedia.org/wiki/Shift_operator) on *l*<sup>2</sup>(**N**), then |*A*| = {*A<sup>\*</sup>A*}<sup>1/2</sup> = *I*. So if *A* = *U* |*A*|, *U* must be *A*, which is not unitary.

The existence of a polar decomposition is a consequence of [Douglas' lemma](https://en.wikipedia.org/wiki/Douglas'_lemma):

**Lemma**—If *A*, *B* are bounded operators on a Hilbert space *H*, and *A<sup>\*</sup>A* ≤ *B<sup>\*</sup>B*, then there exists a contraction *C* such that *A = CB*. Furthermore, *C* is unique if ker(*B<sup>\*</sup>*) ⊂ ker(*C*).

The operator *C* can be defined by *C*(*Bh*) := *Ah* for all *h* in *H*, extended by continuity to the closure of *Ran*(*B*), and by zero on the orthogonal complement to all of *H*. The lemma then follows since *A<sup>\*</sup>A* ≤ *B<sup>\*</sup>B* implies ker(*B*) ⊂ ker(*A*).

In particular. If *A<sup>\*</sup>A* = *B<sup>\*</sup>B*, then *C* is a partial isometry, which is unique if ker(*B<sup>\*</sup>*) ⊂ ker(*C*).
In general, for any bounded operator *A*,
where (*A<sup>\*</sup>A*)<sup>1/2</sup> is the unique positive square root of *A<sup>\*</sup>A* given by the usual [functional calculus](https://en.wikipedia.org/wiki/Functional_calculus). So by the lemma, we have
for some partial isometry *U*, which is unique if ker(*A<sup>\*</sup>*) ⊂ ker(*U*). Take *P* to be (*A<sup>\*</sup>A*)<sup>1/2</sup> and one obtains the polar decomposition *A* = *UP*. Notice that an analogous argument can be used to show *A = P'U'*, where *P'*  is positive and *U'* a partial isometry.

When *H* is finite-dimensional, *U* can be extended to a unitary operator; this is not true in general (see example above). Alternatively, the polar decomposition can be shown using the operator version of [singular value decomposition](https://en.wikipedia.org/wiki/Singular_value_decomposition#Bounded_operators_on_Hilbert_spaces).

By property of the [continuous functional calculus](https://en.wikipedia.org/wiki/Continuous_functional_calculus), |*A*| is in the [C\*-algebra](https://en.wikipedia.org/wiki/C*-algebra) generated by *A*. A similar but weaker statement holds for the partial isometry: *U* is in the [von Neumann algebra](https://en.wikipedia.org/wiki/Von_Neumann_algebra) generated by *A*. If *A* is invertible, the polar part *U* will be in the [C\*-algebra](https://en.wikipedia.org/wiki/C*-algebra) as well.

## Unbounded operators

\[
[edit](https://en.wikipedia.org/w/index.php?title=Polar_decomposition&action=edit&section=10)\]

If *A* is a closed, densely defined [unbounded operator](https://en.wikipedia.org/wiki/Unbounded_operator) between complex Hilbert spaces then it still has a (unique) **polar decomposition**
where |*A*| is a (possibly unbounded) non-negative self-adjoint operator with the same domain as *A*, and *U* is a partial isometry vanishing on the orthogonal complement of the range ran(|*A*|).

The proof uses the same lemma as above, which goes through for unbounded operators in general. If dom(*A*<sup>\*</sup>*A*) = dom(*B<sup>\*</sup>B*), and *A*<sup>\*</sup>*Ah* = *B*<sup>\*</sup>*Bh* for all *h* ∈ dom(*A*<sup>\*</sup>*A*), then there exists a partial isometry *U* such that *A* = *UB*. *U* is unique if ran(*B*)<sup>⊥</sup> ⊂ ker(*U*). The operator *A* being closed and densely defined ensures that the operator *A*<sup>\*</sup>*A* is self-adjoint (with dense domain) and therefore allows one to define (*A*<sup>\*</sup>*A*)<sup>1/2</sup>. Applying the lemma gives polar decomposition.

If an unbounded operator *A* is [affiliated](https://en.wikipedia.org/wiki/Affiliated_operator) to a von Neumann algebra **M**, and *A* = *UP* is its polar decomposition, then *U* is in **M** and so is the spectral projection of *P*, 1<sub>*B*</sub>(*P*), for any Borel set *B* in \[0, ∞).

## Quaternion polar decomposition

\[
[edit](https://en.wikipedia.org/w/index.php?title=Polar_decomposition&action=edit&section=11)\]

The polar decomposition of [quaternions](https://en.wikipedia.org/wiki/Quaternion)  with [orthonormal basis](https://en.wikipedia.org/wiki/Orthonormal_basis) quaternions  depends on the unit 2-dimensional sphere  of [square roots of minus one](https://en.wikipedia.org/wiki/Quaternion#Square_roots_of_−1), known as *[right versors](https://en.wikipedia.org/wiki/Right_versor)*. Given any   on this sphere and an angle −π \< *a* ≤ π, the [versor](https://en.wikipedia.org/wiki/Versor)  is on the unit [3-sphere](https://en.wikipedia.org/wiki/3-sphere) of  For *a* = 0 and *a* = π, the versor is 1 or −1, regardless of which r is selected. The [norm](<https://en.wikipedia.org/wiki/Norm_(mathematics)>) t of a quaternion q is the [Euclidean distance](https://en.wikipedia.org/wiki/Euclidean_distance) from the origin to q. When a quaternion is not just a real number, then there is a *unique* polar decomposition:
Here r, a, t are all uniquely determined such that r is a right versor (*r*<sup>2</sup> = –1), a satisfies 0 \< *a* \< π, and *t* > 0.

## Alternative planar decompositions

\[
[edit](https://en.wikipedia.org/w/index.php?title=Polar_decomposition&action=edit&section=12)\]

In the [Cartesian plane](https://en.wikipedia.org/wiki/Cartesian_plane), alternative planar [ring](<https://en.wikipedia.org/wiki/Ring_(mathematics)>) decompositions arise as follows:

- If *x* ≠ 0, *z* = *x*(1 + ε(*y*/*x*)) is a polar decomposition of a [dual number](https://en.wikipedia.org/wiki/Dual_number) *z* = *x* + *yε*, where *ε*<sup>2</sup> = 0; i.e., *ε* is [nilpotent](https://en.wikipedia.org/wiki/Nilpotent). In this polar decomposition, the unit circle has been replaced by the line *x* = 1, the polar angle by the [slope](https://en.wikipedia.org/wiki/Slope) *y*/*x*, and the radius *x* is negative in the left half-plane.
- If *x*<sup>2</sup> ≠ *y*<sup>2</sup>, then the [unit hyperbola](https://en.wikipedia.org/wiki/Unit_hyperbola) *x*<sup>2</sup> − *y*<sup>2</sup> = 1, and [its conjugate](https://en.wikipedia.org/wiki/Conjugate_hyperbola) *x*<sup>2</sup> − *y*<sup>2</sup> = −1 can be used to form a polar decomposition based on the branch of the unit hyperbola through (1, 0). This branch is parametrized by the [hyperbolic angle](https://en.wikipedia.org/wiki/Hyperbolic_angle) *a* and is written  where *j*<sup>2</sup> = +1, and the arithmetic<sup>[\[8\]](https://en.wikipedia.org/wiki/Polar_decomposition#cite_note-8)</sup> of [split-complex numbers](https://en.wikipedia.org/wiki/Split-complex_number) is used. The branch through (−1, 0) is traced by −*e*<sup>*aj*</sup>. Since the operation of multiplying by *j* reflects a point across the line *y* = *x*, the conjugate hyperbola has branches traced by *je*<sup>*aj*</sup> or −*je*<sup>*aj*</sup>. Therefore a point in one of the quadrants has a polar decomposition in one of the forms:  The set {1, −1, *j*, −*j*} has products that make it isomorphic to the [Klein four-group](https://en.wikipedia.org/wiki/Klein_four-group). Evidently polar decomposition in this case involves an element from that group.

Polar decomposition of an element of the [algebra](https://en.wikipedia.org/wiki/Algebra_over_a_field) M(2, R) of 2 × 2 real matrices uses these alternative planar decompositions since any planar [subalgebra](https://en.wikipedia.org/wiki/Subalgebra) is isomorphic to dual numbers, split-complex numbers, or ordinary complex numbers.

## Numerical determination of the matrix polar decomposition

\[
[edit](https://en.wikipedia.org/w/index.php?title=Polar_decomposition&action=edit&section=13)\]

To compute an approximation of the polar decomposition *A* = *UP*, usually the unitary factor *U* is approximated.[\[9\]](https://en.wikipedia.org/wiki/Polar_decomposition#cite_note-higham1986-9)<sup>[\[10\]](https://en.wikipedia.org/wiki/Polar_decomposition#cite_note-byers2008-10)</sup> The iteration is based on [Heron's method](https://en.wikipedia.org/wiki/Heron's_method) for the square root of *1* and computes, starting from , the sequence

The combination of inversion and Hermite conjugation is chosen so that in the singular value decomposition, the unitary factors remain the same and the iteration reduces to Heron's method on the singular values.

This basic iteration may be refined to speed up the process:

- Every step or in regular intervals, the range of the singular values of  is estimated and then the matrix is rescaled to  to center the singular values around *1*. The scaling factor  is computed using matrix norms of the matrix and its inverse. Examples of such scale estimates are:
using the row-sum and column-sum [matrix norms](https://en.wikipedia.org/wiki/Induced_norm) or
using the [Frobenius norm](https://en.wikipedia.org/wiki/Frobenius_norm). Including the scale factor, the iteration is now
- The [QR decomposition](https://en.wikipedia.org/wiki/QR_decomposition) can be used in a preparation step to reduce a singular matrix *A* to a smaller regular matrix, and inside every step to speed up the computation of the inverse.
- Heron's method for computing roots of  can be replaced by higher order methods, for instance based on [Halley's method](https://en.wikipedia.org/wiki/Halley's_method) of third order, resulting in
This iteration can again be combined with rescaling.

## See also

\[
[edit](https://en.wikipedia.org/w/index.php?title=Polar_decomposition&action=edit&section=14)\]

## References

\[
[edit](https://en.wikipedia.org/w/index.php?title=Polar_decomposition&action=edit&section=15)\]

1. [↑](https://en.wikipedia.org/wiki/Polar_decomposition#cite_ref-1) [Hall 2015](https://en.wikipedia.org/wiki/Polar_decomposition#CITEREFHall2015), Section 2.5.
2. [↑](https://en.wikipedia.org/wiki/Polar_decomposition#cite_ref-2) Zieliński, Paweł; Ziętak, Krystyna (1995-07-01). ["The polar decomposition— properties, applications and algorithms"](http://wydawnictwa.ptm.org.pl/index.php/matematyka-stosowana/article/view/1833). *Mathematica Applicanda*. **24** (38). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.14708/ma.v24i38.1833](https://doi.org/10.14708%2Fma.v24i38.1833). [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [2299-4009](https://search.worldcat.org/issn/2299-4009).
3. [↑](https://en.wikipedia.org/wiki/Polar_decomposition#cite_ref-3) [Hall 2015](https://en.wikipedia.org/wiki/Polar_decomposition#CITEREFHall2015), Theorem 2.17.
4. [↑](https://en.wikipedia.org/wiki/Polar_decomposition#cite_ref-4) [Hall 2015](https://en.wikipedia.org/wiki/Polar_decomposition#CITEREFHall2015), Section 13.3.
5. [↑](https://en.wikipedia.org/wiki/Polar_decomposition#cite_ref-higham1990_5-0) Higham, Nicholas J.; Schreiber, Robert S. (1990). ["Fast polar decomposition of an arbitrary matrix"](http://eprints.maths.manchester.ac.uk/340/1/0911038.pdf) (PDF). *SIAM J. Sci. Stat. Comput*. **11** (4). Philadelphia, PA, USA: Society for Industrial and Applied Mathematics: 648–655. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1137/0911038](https://doi.org/10.1137%2F0911038). [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [0196-5204](https://search.worldcat.org/issn/0196-5204). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [14268409](https://api.semanticscholar.org/CorpusID:14268409).
6. [↑](https://en.wikipedia.org/wiki/Polar_decomposition#cite_ref-6) [Hall 2015](https://en.wikipedia.org/wiki/Polar_decomposition#CITEREFHall2015), Lemma 2.18.
7. [↑](https://en.wikipedia.org/wiki/Polar_decomposition#cite_ref-7) Note how this implies, by the positivity of , that the eigenvalues are all real and strictly positive.
8. [↑](https://en.wikipedia.org/wiki/Polar_decomposition#cite_ref-8) Sobczyk, G. (1995) "Hyperbolic Number Plane", *[College Mathematics Journal](https://en.wikipedia.org/wiki/College_Mathematics_Journal)* 26:268–280.
9. [↑](https://en.wikipedia.org/wiki/Polar_decomposition#cite_ref-higham1986_9-0) Higham, Nicholas J. (1986). ["Computing the polar decomposition with applications"](http://eprints.maths.manchester.ac.uk/694/1/high86p.pdf) (PDF). *SIAM J. Sci. Stat. Comput*. **7** (4). Philadelphia, PA, USA: Society for Industrial and Applied Mathematics: 1160–1174. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1137/0907079](https://doi.org/10.1137%2F0907079). [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [0196-5204](https://search.worldcat.org/issn/0196-5204).
10. [↑](https://en.wikipedia.org/wiki/Polar_decomposition#cite_ref-byers2008_10-0) Byers, Ralph; Hongguo Xu (2008). "A New Scaling for Newton's Iteration for the Polar Decomposition and its Backward Stability". *SIAM J. Matrix Anal. Appl*. **30** (2). Philadelphia, PA, USA: Society for Industrial and Applied Mathematics: 822–843. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1137/070699895](https://doi.org/10.1137%2F070699895). [hdl](<https://en.wikipedia.org/wiki/Hdl_(identifier)>):[1808/17352](https://hdl.handle.net/1808%2F17352). [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [0895-4798](https://search.worldcat.org/issn/0895-4798).

- [Conway, J. B.](https://en.wikipedia.org/wiki/John_B._Conway) (1990). *A Course in Functional Analysis*. [Graduate Texts in Mathematics](https://en.wikipedia.org/wiki/Graduate_Texts_in_Mathematics). New York: Springer. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/978-1-4757-4383-8](https://doi.org/10.1007%2F978-1-4757-4383-8).
- [Douglas, R. G.](https://en.wikipedia.org/wiki/Ronald_G._Douglas) (1966). "On Majorization, Factorization, and Range Inclusion of Operators on Hilbert Space". *[Proc. Amer. Math. Soc.](https://en.wikipedia.org/wiki/Proceedings_of_the_American_Mathematical_Society)* **17** (2): 413–415. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1090/S0002-9939-1966-0203464-1](https://doi.org/10.1090%2FS0002-9939-1966-0203464-1).
- Hall, Brian C. (2015). *Lie Groups, Lie Algebras, and Representations: An Elementary Introduction*. Graduate Texts in Mathematics. Vol. 222 (2nd ed.). Springer. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-3319134666](https://en.wikipedia.org/wiki/Special:BookSources/978-3319134666).
- [Helgason, Sigurdur](<https://en.wikipedia.org/wiki/Sigurdur_Helgason_(mathematician)>) (1978). *Differential geometry, Lie groups, and symmetric spaces*. Academic Press. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-8218-2848-7](https://en.wikipedia.org/wiki/Special:BookSources/0-8218-2848-7).
