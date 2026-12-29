---
source_url: https://en.wikipedia.org/wiki/Kronecker_product
ingested: 2026-12-28
kind: web-capture
title: "Kronecker product"
sha256: f63d63719c7f0a81fea358beaea26c6b68b67b816a77fd6e2401416169a68465
---
# Kronecker product


In [mathematics](https://en.wikipedia.org/wiki/Mathematics), the **Kronecker product**, sometimes denoted by ⊗, is an [operation](<https://en.wikipedia.org/wiki/Operation_(mathematics)>) on two [matrices](<https://en.wikipedia.org/wiki/Matrix_(mathematics)>) of arbitrary size resulting in a [block matrix](https://en.wikipedia.org/wiki/Block_matrix). It is a specialization of the [tensor product](https://en.wikipedia.org/wiki/Tensor_product) (which is denoted by the same symbol) from vectors to matrices and gives the matrix of the [tensor product](https://en.wikipedia.org/wiki/Tensor_product) linear map with respect to a standard choice of [basis](<https://en.wikipedia.org/wiki/Basis_(linear_algebra)>). The Kronecker product is to be distinguished from the usual [matrix multiplication](https://en.wikipedia.org/wiki/Matrix_multiplication), which is an entirely different operation. The Kronecker product is also sometimes called **matrix direct product**.[\[1\]](https://en.wikipedia.org/wiki/Kronecker_product#cite_note-1)

The Kronecker product is named after the German mathematician [Leopold Kronecker](https://en.wikipedia.org/wiki/Leopold_Kronecker) (1823–1891), even though there is little evidence that he was the first to define and use it. The Kronecker product has also been called the *Zehfuss matrix*, and the *Zehfuss product*, after [Johann Georg Zehfuss](https://en.wikipedia.org/wiki/Johann_Georg_Zehfuss?action=edit&redlink=1), who in 1858 described this matrix operation, but *Kronecker product* is currently the most widely used term.[\[2\]](https://en.wikipedia.org/wiki/Kronecker_product#cite_note-2)<sup>[\[3\]](https://en.wikipedia.org/wiki/Kronecker_product#cite_note-3)</sup> The misattribution to Kronecker rather than Zehfuss was due to [Kurt Hensel](https://en.wikipedia.org/wiki/Kurt_Hensel).[\[4\]](https://en.wikipedia.org/wiki/Kronecker_product#cite_note-4)

## Definition

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kronecker_product&action=edit&section=1)\]

If **A** is an *m* × *n* matrix and **B** is a *p* × *q* matrix, then the Kronecker product **A** ⊗ **B** is the *pm* × *qn* block matrix:

more explicitly:

Using  and  to denote [truncating integer division](https://en.wikipedia.org/wiki/Truncating_integer_division) and [remainder](https://en.wikipedia.org/wiki/Remainder), respectively, and numbering the matrix elements starting from 0, one obtains

For the usual numbering starting from 1, one obtains

If **A** and **B** represent [linear transformations](https://en.wikipedia.org/wiki/Linear_transformations) **V**<sub>1</sub> → **W**<sub>1</sub> and **V**<sub>2</sub> → **W**<sub>2</sub>, respectively, then the [tensor product](https://en.wikipedia.org/wiki/Tensor_product) of the two maps is a map **V**<sub>1</sub> ⊗ **V**<sub>2</sub> → **W**<sub>1</sub> ⊗ **W**<sub>2</sub> represented by **A** ⊗ **B**.

### Examples

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kronecker_product&action=edit&section=2)\]

Similarly:

## Properties

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kronecker_product&action=edit&section=3)\]

### Relations to other matrix operations

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kronecker_product&action=edit&section=4)\]

1. **[Bilinearity](https://en.wikipedia.org/wiki/Bilinearity) and [associativity](https://en.wikipedia.org/wiki/Associativity):** The Kronecker product is a special case of the [tensor product](https://en.wikipedia.org/wiki/Tensor_product), so it is [bilinear](https://en.wikipedia.org/wiki/Bilinear_operator) and [associative](https://en.wikipedia.org/wiki/Associativity):
where **A**, **B** and **C** are matrices, **0** is a zero matrix, and *k* is a scalar.
2. **Non-[commutative](https://en.wikipedia.org/wiki/Commutative_operation):** In general, **A** ⊗ **B** and **B** ⊗ **A** are different matrices. However, **A** ⊗ **B** and **B** ⊗ **A** are permutation equivalent, meaning that there exist [permutation matrices](https://en.wikipedia.org/wiki/Permutation_matrix) **P** and **Q** such that[\[5\]](https://en.wikipedia.org/wiki/Kronecker_product#cite_note-5)
If **A** and **B** are square, then **A** ⊗ **B** and **B** ⊗ **A** are even permutation [similar](https://en.wikipedia.org/wiki/Similar_matrix), meaning that we can take **P** = **Q**<sup>T</sup>.
The matrices **P** and **Q** are perfect shuffle matrices, called the "commutation" matrix.<sup>[\[6\]](https://en.wikipedia.org/wiki/Kronecker_product#cite_note-6)</sup> The Commutation matrix **S**<sub>*p*, *q*</sub> can be constructed by taking slices of the **I**<sub>*r*</sub> identity matrix, where .
[MATLAB](https://en.wikipedia.org/wiki/MATLAB) colon notation is used here to indicate submatrices, and **I**<sub>*r*</sub> is the *r* × *r* identity matrix. If  and , then
3. **The mixed-product property:** If **A**, **B**, **C** and **D** are matrices of such size that one can form the [matrix products](https://en.wikipedia.org/wiki/Matrix_product) **AC** and **BD**, then[\[7\]](https://en.wikipedia.org/wiki/Kronecker_product#cite_note-liu5-7)
This is called the *mixed-product property*, because it mixes the ordinary matrix product and the Kronecker product.
As an immediate consequence (again, taking and ), In particular, using the *transpose* property from below, this means that if
and **Q** and **U** are [orthogonal](https://en.wikipedia.org/wiki/Orthogonal_matrix) (or [unitary](https://en.wikipedia.org/wiki/Unitary_matrix)), then **A** is also orthogonal (resp., unitary).
The mixed Kronecker matrix-vector product can be written as: where  is the [vectorization](<https://en.wikipedia.org/wiki/Vectorization_(mathematics)>) operator applied on  (formed by reshaping the matrix).
4. **[Commutator property](https://en.wikipedia.org/wiki/Commutator#Ring_theory):** If and are square matrices of the dimension , and and are square matrices of the dimension , then the commutator 
     ,
or 
     .
5. **[Hadamard product](<https://en.wikipedia.org/wiki/Hadamard_product_(matrices)>) (element-wise multiplication):** The mixed-product property also works for the element-wise product. If **A** and **C** are matrices of the same size, **B** and **D** are matrices of the same size, then[\[7\]](https://en.wikipedia.org/wiki/Kronecker_product#cite_note-liu5-7)
6. **The inverse of a Kronecker product:** It follows that **A** ⊗ **B** is [invertible](https://en.wikipedia.org/wiki/Invertible_matrix) [if and only if](https://en.wikipedia.org/wiki/If_and_only_if) both **A** and **B** are invertible, in which case the inverse is given by
The invertible product property holds for the [Moore–Penrose pseudoinverse](https://en.wikipedia.org/wiki/Moore–Penrose_pseudoinverse) as well,[\[7\]](https://en.wikipedia.org/wiki/Kronecker_product#cite_note-liu5-7)[\[8\]](https://en.wikipedia.org/wiki/Kronecker_product#cite_note-8)<sup>[\[9\]](https://en.wikipedia.org/wiki/Kronecker_product#cite_note-Sliu2025-9)</sup> that is
In the language of [category theory](https://en.wikipedia.org/wiki/Category_theory), the mixed-product property of the Kronecker product (and more general tensor product) shows that the category **Mat**<sub>*F*</sub> of matrices over a [field](<https://en.wikipedia.org/wiki/Field_(mathematics)>) *F* is in fact a [monoidal category](https://en.wikipedia.org/wiki/Monoidal_category), with objects natural numbers *n*, morphisms *n* → *m* are *n* × *m* matrices with entries in *F*, composition is given by matrix multiplication, [identity arrows](https://en.wikipedia.org/wiki/Identity_arrows?action=edit&redlink=1) are simply *n* × *n* [identity matrices](https://en.wikipedia.org/wiki/Identity_matrices) *I<sub>n</sub>*, and the tensor product is given by the Kronecker product.[\[10\]](https://en.wikipedia.org/wiki/Kronecker_product#cite_note-10)
**Mat**<sub>*F*</sub> is a concrete [skeleton category](<https://en.wikipedia.org/wiki/Skeleton_(category_theory)>) for the [equivalent category](https://en.wikipedia.org/wiki/Equivalence_of_categories) **FinVect**<sub>*F*</sub> of finite dimensional vector spaces over *F*, whose objects are such finite dimensional vector spaces *V*, arrows are *F*-linear maps *L* : *V* → *W*, and identity arrows are the identity maps of the spaces. The equivalence of categories amounts to simultaneously [choosing a basis](https://en.wikipedia.org/wiki/Axiom_of_choice) in every finite-dimensional vector space *V* over *F*; matrices' elements represent these mappings with respect to the chosen bases; and likewise the Kronecker product is the representation of the [tensor product](https://en.wikipedia.org/wiki/Tensor_product) in the chosen bases.
7. **[Transpose](https://en.wikipedia.org/wiki/Transpose):** Transposition and [conjugate transposition](https://en.wikipedia.org/wiki/Conjugate_transpose) are distributive over the Kronecker product:
     and
8. **[Determinant](https://en.wikipedia.org/wiki/Determinant):** Let **A** be an *n* × *n* matrix and let **B** be an *m* × *m* matrix. Then
The exponent in |**A**| is the order of **B** and the exponent in |**B**| is the order of **A**.
9. **Kronecker sum and [exponentiation](https://en.wikipedia.org/wiki/Matrix_exponential):** If **A** is *n* × *n*, **B** is *m* × *m*, and **I**<sub>*k*</sub> denotes the *k* × *k* [identity matrix](https://en.wikipedia.org/wiki/Identity_matrix) then we can define what is sometimes called the **Kronecker sum**, ⊕, by
This is *different* from the [*direct sum*](https://en.wikipedia.org/wiki/Direct_sum_of_matrices) of two matrices. This operation is related to the tensor product on [Lie algebras](https://en.wikipedia.org/wiki/Lie_algebra), as detailed below ([#Abstract properties](https://en.wikipedia.org/wiki/Kronecker_product#Abstract_properties)) in the point "Relation to the abstract [tensor product](https://en.wikipedia.org/wiki/Tensor_product)".
We have the following formula for the [matrix exponential](https://en.wikipedia.org/wiki/Matrix_exponential), which is useful in some numerical evaluations.[\[11\]](https://en.wikipedia.org/wiki/Kronecker_product#cite_note-11)
Kronecker sums appear naturally in [physics](https://en.wikipedia.org/wiki/Physics) when considering ensembles of non-interacting [systems](https://en.wikipedia.org/wiki/Physical_system).<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>
If *H<sup>r</sup>* is the Hamiltonian of the *r*th such system. Then the total Hamiltonian of the ensemble is
10. **[Vectorization](<https://en.wikipedia.org/wiki/Vectorization_(mathematics)>) of a Kronecker product:** Let  be an  matrix and  a  matrix. When the order of the Kronecker product and vectorization is interchanged, the two operations can be linked linearly through a function that involves the [commutation matrix](https://en.wikipedia.org/wiki/Commutation_matrix), . That is,  and  have the following relationship:
Furthermore, the above relation can be rearranged in terms of either or as follows: where
11. **[Outer Product](https://en.wikipedia.org/wiki/Outer_Product):** If  and  are arbitrary vectors, then the outer product between  and  is defined as . The Kronecker product is related to the outer product by: .

### Abstract properties

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kronecker_product&action=edit&section=5)\]

1. **[Spectrum](<https://en.wikipedia.org/wiki/Spectrum_(functional_analysis)>):** Suppose that **A** and **B** are square matrices of size *n* and *m* respectively. Let *λ*<sub>1</sub>, ..., *λ*<sub>*n*</sub> be the [eigenvalues](https://en.wikipedia.org/wiki/Eigenvalue) of **A** and *μ*<sub>1</sub>, ..., *μ*<sub>*m*</sub> be those of **B** (listed according to [multiplicity](<https://en.wikipedia.org/wiki/Multiplicity_(mathematics)>)). Then the [eigenvalues](https://en.wikipedia.org/wiki/Eigenvalues) of **A** ⊗ **B** are
It follows that the [trace](<https://en.wikipedia.org/wiki/Trace_(matrix)>) and [determinant](https://en.wikipedia.org/wiki/Determinant) of a Kronecker product are given by
2. **[Singular values](https://en.wikipedia.org/wiki/Singular_value_decomposition):** If **A** and **B** are rectangular matrices, then one can consider their [singular values](https://en.wikipedia.org/wiki/Singular_value_decomposition). Suppose that **A** has *r*<sub>**A**</sub> nonzero singular values, namely
Similarly, denote the nonzero singular values of **B** by
Then the Kronecker product **A** ⊗ **B** has *r***A***r*<sub>**B**</sub> nonzero singular values, namely
Since the [rank of a matrix](https://en.wikipedia.org/wiki/Rank_of_a_matrix) equals the number of nonzero singular values, we find that
3. **Relation to the abstract [tensor product](https://en.wikipedia.org/wiki/Tensor_product):** The Kronecker product of matrices corresponds to the abstract tensor product of linear maps. Specifically, if the vector spaces *V*, *W*, *X*, and *Y* have bases {*v*<sub>1</sub>, ..., *v*<sub>*m*</sub>}, {*w*<sub>1</sub>, ..., *w*<sub>*n*</sub>}, {*x*<sub>1</sub>, ..., *x*<sub>*d*</sub>}, and {*y*<sub>1</sub>, ..., *y*<sub>*e*</sub>}, respectively, and if the matrices *A* and *B* represent the linear transformations *S* : *V* → *X* and *T* : *W* → *Y*, respectively in the appropriate bases, then the matrix *A* ⊗ *B* represents the tensor product of the two maps, *S* ⊗ *T* : *V* ⊗ *W* → *X* ⊗ *Y* with respect to the basis {*v*<sub>1</sub> ⊗ *w*<sub>1</sub>, *v*<sub>1</sub> ⊗ *w*<sub>2</sub>, ..., *v*<sub>2</sub> ⊗ *w*<sub>1</sub>, ..., *v*<sub>*m*</sub> ⊗ *w*<sub>*n*</sub>} of *V* ⊗ *W* and the similarly defined basis of *X* ⊗ *Y* with the property that *A* ⊗ *B*(*v*<sub>*i*</sub> ⊗ *w*<sub>*j*</sub>) = (*Av*<sub>*i*</sub>) ⊗ (*Bw*<sub>*j*</sub>), where *i* and *j* are integers in the proper range.[\[12\]](https://en.wikipedia.org/wiki/Kronecker_product#cite_note-12)
When *V* and *W* are [Lie algebras](https://en.wikipedia.org/wiki/Lie_algebra), and *S* : *V* → *V* and *T* : *W* → *W* are [Lie algebra homomorphisms](https://en.wikipedia.org/wiki/Lie_algebra_homomorphism), the Kronecker sum of *A* and *B* represents the induced Lie algebra homomorphisms *V* ⊗ *W* → *V* ⊗ *W*.<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>
4. **Relation to [products of graphs](https://en.wikipedia.org/wiki/Graph_product):** The Kronecker product of the [adjacency matrices](https://en.wikipedia.org/wiki/Adjacency_matrix) of two [graphs](<https://en.wikipedia.org/wiki/Graph_(discrete_mathematics)>) is the adjacency matrix of the [tensor product graph](https://en.wikipedia.org/wiki/Tensor_product_of_graphs). The [Kronecker sum](https://en.wikipedia.org/wiki/Kronecker_product#Kronecker_sum_and_exponentiation) of the adjacency matrices of two [graphs](<https://en.wikipedia.org/wiki/Graph_(discrete_mathematics)>) is the adjacency matrix of the [Cartesian product graph](https://en.wikipedia.org/wiki/Cartesian_product_of_graphs).<sup>[\[13\]](https://en.wikipedia.org/wiki/Kronecker_product#cite_note-TAOCP0a-13)</sup>

## Matrix equations

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kronecker_product&action=edit&section=6)\]

The Kronecker product can be used to get a convenient representation for some matrix equations. Consider for instance the equation **AXB** = **C**, where **A**, **B** and **C** are given matrices and the matrix **X** is the unknown. We can use the "vec trick" to rewrite this equation as

Here, vec(**X**) denotes the [vectorization](<https://en.wikipedia.org/wiki/Vectorization_(mathematics)>) of the matrix **X**, formed by stacking the columns of **X** into a single [column vector](https://en.wikipedia.org/wiki/Column_vector).

It now follows from the properties of the Kronecker product that the equation **AXB** = **C** has a unique solution, if and only if **A** and **B** are invertible ([Horn & Johnson 1991](https://en.wikipedia.org/wiki/Kronecker_product#CITEREFHornJohnson1991), Lemma 4.3.1).

If **X** and **C** are row-ordered into the column vectors **u** and **v**, respectively, then ([Jain 1989](https://en.wikipedia.org/wiki/Kronecker_product#CITEREFJain1989), 2.8 Block Matrices and Kronecker Products)

The reason is that

### Applications

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kronecker_product&action=edit&section=7)\]

For an example of the application of this formula, see the article on the [Lyapunov equation](https://en.wikipedia.org/wiki/Lyapunov_equation). This formula also comes in handy in showing that the [matrix normal distribution](https://en.wikipedia.org/wiki/Matrix_normal_distribution) is a special case of the [multivariate normal distribution](https://en.wikipedia.org/wiki/Multivariate_normal_distribution). This formula is also useful for representing 2D [image processing](https://en.wikipedia.org/wiki/Image_processing) operations in matrix-vector form.

Another example is when a matrix can be factored as a Kronecker product, then matrix multiplication can be performed faster by using the above formula. This can be applied recursively, as done in the [radix-2 FFT](https://en.wikipedia.org/wiki/Cooley–Tukey_FFT_algorithm#The_radix-2_DIT_case) and the [Fast Walsh–Hadamard transform](https://en.wikipedia.org/wiki/Fast_Walsh–Hadamard_transform). Splitting a known matrix into the Kronecker product of two smaller matrices is known as the "nearest Kronecker product" problem, and can be solved exactly<sup>[\[14\]](https://en.wikipedia.org/wiki/Kronecker_product#cite_note-VanLoan-14)</sup> by using the [SVD](https://en.wikipedia.org/wiki/Singular_value_decomposition). To split a matrix into the Kronecker product of more than two matrices, in an optimal fashion, is a difficult problem and the subject of ongoing research; some authors cast it as a tensor decomposition problem.[\[15\]](https://en.wikipedia.org/wiki/Kronecker_product#cite_note-15)[\[16\]](https://en.wikipedia.org/wiki/Kronecker_product#cite_note-16)

In conjunction with the [least squares method](https://en.wikipedia.org/wiki/Least_squares), the Kronecker product can be used as an accurate solution to the [hand–eye calibration problem](https://en.wikipedia.org/wiki/Hand–eye_calibration_problem).[\[17\]](https://en.wikipedia.org/wiki/Kronecker_product#cite_note-17)

## Related matrix operations

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kronecker_product&action=edit&section=8)\]

Two related matrix operations are the **Tracy–Singh** and **[Khatri–Rao products](https://en.wikipedia.org/wiki/Khatri–Rao_product)**, which operate on [partitioned matrices](https://en.wikipedia.org/wiki/Block_matrix). Let the *m* × *n* matrix **A** be partitioned into the *m*<sub>*i*</sub> × *n*<sub>*j*</sub> blocks **A**<sub>*ij*</sub> and *p* × *q* matrix **B** into the *p<sub>k</sub>* × *q<sub>ℓ</sub>* blocks **B**<sub>*kl*</sub>, with of course Σ*<sub>i</sub> m<sub>i</sub>* = *m*, Σ*<sub>j</sub> n<sub>j</sub>* = *n*, Σ*<sub>k</sub> p<sub>k</sub>* = *p* and Σ*<sub>ℓ</sub> q<sub>ℓ</sub>* = *q*.

### Tracy–Singh product

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kronecker_product&action=edit&section=9)\]

The **Tracy–Singh product** is defined as[\[18\]](https://en.wikipedia.org/wiki/Kronecker_product#cite_note-18)[\[19\]](https://en.wikipedia.org/wiki/Kronecker_product#cite_note-19)[\[20\]](https://en.wikipedia.org/wiki/Kronecker_product#cite_note-20)

which means that the (*ij*)-th subblock of the *mp* × *nq* product **A  B** is the *m<sub>i</sub> p* × *n<sub>j</sub> q* matrix **A***ij***B**, of which the (*kℓ*)-th subblock equals the *m<sub>i</sub> p<sub>k</sub>* × *n<sub>j</sub> q<sub>ℓ</sub>* matrix **A**<sub>*ij*</sub> ⊗ **B**<sub>*kℓ*</sub>. Essentially the Tracy–Singh product is the pairwise Kronecker product for each pair of partitions in the two matrices.

For example, if **A** and **B** both are 2 × 2 partitioned matrices e.g.:

we get:

### Khatri–Rao product

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kronecker_product&action=edit&section=10)\]

- Block Kronecker product
- Column-wise Khatri–Rao product

### Face-splitting product

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kronecker_product&action=edit&section=11)\]

Mixed-products properties[\[21\]](https://en.wikipedia.org/wiki/Kronecker_product#cite_note-slyusar-21)

where  denotes the [Face-splitting product](https://en.wikipedia.org/wiki/Khatri–Rao_product#Face-splitting_product).[\[22\]](https://en.wikipedia.org/wiki/Kronecker_product#cite_note-lecture-22)[\[23\]](https://en.wikipedia.org/wiki/Kronecker_product#cite_note-slyusar2-23)

Similarly:[\[24\]](https://en.wikipedia.org/wiki/Kronecker_product#cite_note-DIPED-24)

where  and  are [vectors](<https://en.wikipedia.org/wiki/Vector_(mathematics_and_physics)>), and  denotes the [Hadamard product](<https://en.wikipedia.org/wiki/Hadamard_product_(matrices)>).

Similarly:

where  is vector [convolution](https://en.wikipedia.org/wiki/Convolution) and  is the [Fourier transform matrix](https://en.wikipedia.org/wiki/DFT_matrix) (this result is an evolving of [count sketch](https://en.wikipedia.org/wiki/Count_sketch) properties<sup>[\[26\]](https://en.wikipedia.org/wiki/Kronecker_product#cite_note-ninh-26)</sup>),[\[22\]](https://en.wikipedia.org/wiki/Kronecker_product#cite_note-lecture-22)[\[23\]](https://en.wikipedia.org/wiki/Kronecker_product#cite_note-slyusar2-23)

where  denotes the [column-wise Khatri–Rao product](https://en.wikipedia.org/wiki/Khatri–Rao_product#Column-wise_Khatri–Rao_product).

Similarly:

where  and  are [vectors](<https://en.wikipedia.org/wiki/Vector_(mathematics_and_physics)>).

## See also

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kronecker_product&action=edit&section=12)\]

## Notes

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kronecker_product&action=edit&section=13)\]

1. [↑](https://en.wikipedia.org/wiki/Kronecker_product#cite_ref-1) Weisstein, Eric W. ["Kronecker product"](https://mathworld.wolfram.com/KroneckerProduct.html). *mathworld.wolfram.com*. Retrieved 2020-09-06.
2. [↑](https://en.wikipedia.org/wiki/Kronecker_product#cite_ref-2) Zehfuss, G. (1858). ["Ueber eine gewisse Determinante"](http://resolver.sub.uni-goettingen.de/purl?PPN599415665_0003). *Zeitschrift für Mathematik und Physik*. **3**: 298–301.
3. [↑](https://en.wikipedia.org/wiki/Kronecker_product#cite_ref-3) Henderson, Harold V.; Pukelsheim, Friedrich; [Searle, Shayle R.](https://en.wikipedia.org/wiki/Shayle_R._Searle) (1983). "On the history of the kronecker product". *Linear and Multilinear Algebra*. **14** (2): 113–120. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1080/03081088308817548](https://doi.org/10.1080%2F03081088308817548). [hdl](<https://en.wikipedia.org/wiki/Hdl_(identifier)>):[1813/32834](https://hdl.handle.net/1813%2F32834). [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [0308-1087](https://search.worldcat.org/issn/0308-1087).
4. [↑](https://en.wikipedia.org/wiki/Kronecker_product#cite_ref-4) Sayed, Ali H. (2022-12-22). [*Inference and Learning from Data: Foundations*](https://books.google.com/books?id=VNWbEAAAQBAJ&dq=maximum+norm&pg=PA41). Cambridge University Press. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-1-009-21812-2](https://en.wikipedia.org/wiki/Special:BookSources/978-1-009-21812-2).
5. [↑](https://en.wikipedia.org/wiki/Kronecker_product#cite_ref-5) Henderson, H.V.; [Searle, S.R.](https://en.wikipedia.org/wiki/Shayle_R._Searle) (1980). ["The vec-permutation matrix, the vec operator and Kronecker products: A review"](https://ecommons.cornell.edu/bitstream/1813/32747/1/BU-645-M.pdf) (PDF). *Linear and Multilinear Algebra*. **9** (4): 271–288. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1080/03081088108817379](https://doi.org/10.1080%2F03081088108817379). [hdl](<https://en.wikipedia.org/wiki/Hdl_(identifier)>):[1813/32747](https://hdl.handle.net/1813%2F32747).
6. [↑](https://en.wikipedia.org/wiki/Kronecker_product#cite_ref-6) Van Loan, Charles F. (2000). ["The ubiquitous Kronecker product"](https://doi.org/10.1016%2Fs0377-0427%2800%2900393-9). *[Journal of Computational and Applied Mathematics](https://en.wikipedia.org/wiki/Journal_of_Computational_and_Applied_Mathematics)*. **123** (1–2): 85–100. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2000JCoAM.123...85L](https://scixplorer.org/abs/2000JCoAM.123...85L). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/s0377-0427(00)00393-9](https://doi.org/10.1016%2Fs0377-0427%2800%2900393-9).
7. [1](https://en.wikipedia.org/wiki/Kronecker_product#cite_ref-liu5_7-0) [2](https://en.wikipedia.org/wiki/Kronecker_product#cite_ref-liu5_7-1) [3](https://en.wikipedia.org/wiki/Kronecker_product#cite_ref-liu5_7-2) Liu, Shuangzhe; Trenkler, Götz; Kollo, Tõnu; von Rosen, Dietrich; Baksalary, Oskar Maria (2023). "Professor Heinz Neudecker and matrix differential calculus". *Statistical Papers*. **65** (4): 2605–2639. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/s00362-023-01499-w](https://doi.org/10.1007%2Fs00362-023-01499-w).
8. [↑](https://en.wikipedia.org/wiki/Kronecker_product#cite_ref-8) [Langville, Amy N.](https://en.wikipedia.org/wiki/Amy_Langville); Stewart, William J. (1 June 2004). ["The Kronecker product and stochastic automata networks"](https://doi.org/10.1016%2Fj.cam.2003.10.010). *Journal of Computational and Applied Mathematics*. **167** (2): 429–447. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2004JCoAM.167..429L](https://scixplorer.org/abs/2004JCoAM.167..429L). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/j.cam.2003.10.010](https://doi.org/10.1016%2Fj.cam.2003.10.010).
9. [↑](https://en.wikipedia.org/wiki/Kronecker_product#cite_ref-Sliu2025_9-0) Liu, Shuangzhe; Wang, Hongxing; Liu, Yonghui; Liu, Conan (2024). "Matrix derivatives and Kronecker products for the core and generalized core inverses". *Journal of Mathematical Analysis and Applications*. **535** (1) 128128. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/j.jmaa.2024.128128](https://doi.org/10.1016%2Fj.jmaa.2024.128128).
10. [↑](https://en.wikipedia.org/wiki/Kronecker_product#cite_ref-10) Macedo, Hugo Daniel; Oliveira, José Nuno (2013). "Typing linear algebra: A biproduct-oriented approach". *[Science of Computer Programming](https://en.wikipedia.org/wiki/Science_of_Computer_Programming)*. **78** (11): 2160–2191. [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1312.4818](https://arxiv.org/abs/1312.4818). [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[2013arXiv1312.4818M](https://scixplorer.org/abs/2013arXiv1312.4818M). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/j.scico.2012.07.012](https://doi.org/10.1016%2Fj.scico.2012.07.012). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [9846072](https://api.semanticscholar.org/CorpusID:9846072).
11. [↑](https://en.wikipedia.org/wiki/Kronecker_product#cite_ref-11) Brewer, J.W. (1969). "A note on Kronecker matrix products and matrix equation systems". *[SIAM Journal on Applied Mathematics](https://en.wikipedia.org/wiki/SIAM_Journal_on_Applied_Mathematics)*. **17** (3): 603–606. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1137/0117057](https://doi.org/10.1137%2F0117057).
12. [↑](https://en.wikipedia.org/wiki/Kronecker_product#cite_ref-12) Dummit, David S.; Foote, Richard M. (1999). *Abstract Algebra* (2 ed.). New York: John Wiley and Sons. pp. 401–402. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-471-36857-1](https://en.wikipedia.org/wiki/Special:BookSources/978-0-471-36857-1).
13. [↑](https://en.wikipedia.org/wiki/Kronecker_product#cite_ref-TAOCP0a_13-0) See [Knuth, D.E.](https://en.wikipedia.org/wiki/Donald_Knuth) ["Pre-Fascicle 0a: Introduction to Combinatorial Algorithms"](https://web.archive.org/web/20190513215832/http://www-cs-faculty.stanford.edu/~knuth/fasc0a.ps.gz) (zeroth printing, revision 2 ed.). answer to Exercise 96. Archived from [the original](http://www-cs-faculty.stanford.edu/~knuth/fasc0a.ps.gz) on 2019-05-13. Retrieved 2007-10-24, to appear as part of Knuth, D.E. *[The Art of Computer Programming](https://en.wikipedia.org/wiki/The_Art_of_Computer_Programming)*. Vol. 4A.
14. [↑](https://en.wikipedia.org/wiki/Kronecker_product#cite_ref-VanLoan_14-0) Van Loan, C.; Pitsianis, N. (1992). *Approximation with Kronecker Products*. Ithaca, NY: Cornell University Press.
15. [↑](https://en.wikipedia.org/wiki/Kronecker_product#cite_ref-15) King Keung Wu; Yam, Yeung; [Meng, Helen](https://en.wikipedia.org/wiki/Helen_Meng); Mesbahi, Mehran (2016). "Kronecker product approximation with multiple factor matrices via the tensor product algorithm". *2016 IEEE International Conference on Systems, Man, and Cybernetics (SMC)*. pp. 004277–004282. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/SMC.2016.7844903](https://doi.org/10.1109%2FSMC.2016.7844903). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-1-5090-1897-0](https://en.wikipedia.org/wiki/Special:BookSources/978-1-5090-1897-0). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [30695585](https://api.semanticscholar.org/CorpusID:30695585).
16. [↑](https://en.wikipedia.org/wiki/Kronecker_product#cite_ref-16) Dantas, Cássio F.; Cohen, Jérémy E.; Gribonval, Rémi (2018). ["Learning Fast Dictionaries for Sparse Representations Using Low-Rank Tensor Decompositions"](https://hal.inria.fr/hal-01709343v2/document). [*Latent Variable Analysis and Signal Separation*](https://hal.inria.fr/hal-01709343/file/notes%20%281%29.pdf) (PDF). Lecture Notes in Computer Science. Vol. 10891. pp. 456–466. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/978-3-319-93764-9\_42](https://doi.org/10.1007%2F978-3-319-93764-9_42). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-3-319-93763-2](https://en.wikipedia.org/wiki/Special:BookSources/978-3-319-93763-2). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [46963798](https://api.semanticscholar.org/CorpusID:46963798).
17. [↑](https://en.wikipedia.org/wiki/Kronecker_product#cite_ref-17) Li, Algo; et al. (4 September 2010). ["Simultaneous robot-world and hand-eye calibration using dual-quaternions and Kronecker product"](https://web.archive.org/web/20200209164546/https://pdfs.semanticscholar.org/225d/e4ea2d3f18b7743bfeabf925fa603fc47bcb.pdf) (PDF). *International Journal of the Physical Sciences*. **5** (10): 1530–1536. [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [7446157](https://api.semanticscholar.org/CorpusID:7446157). Archived from [the original](https://pdfs.semanticscholar.org/225d/e4ea2d3f18b7743bfeabf925fa603fc47bcb.pdf) (PDF) on 9 February 2020.
18. [↑](https://en.wikipedia.org/wiki/Kronecker_product#cite_ref-18) Tracy, D.S.; Singh, R.P. (1972). "A new matrix product and its applications in matrix differentiation". *[Statistica Neerlandica](https://en.wikipedia.org/wiki/Statistica_Neerlandica)*. **26** (4): 143–157. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1111/j.1467-9574.1972.tb00199.x](https://doi.org/10.1111%2Fj.1467-9574.1972.tb00199.x).
19. [↑](https://en.wikipedia.org/wiki/Kronecker_product#cite_ref-19) Liu, Shuangzhe (1999). ["Matrix Results on the Khatri–Rao and Tracy–Singh Products"](https://doi.org/10.1016%2FS0024-3795%2898%2910209-4). *Linear Algebra and Its Applications*. **289** (1–3): 267–277. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/S0024-3795(98)10209-4](https://doi.org/10.1016%2FS0024-3795%2898%2910209-4).
20. [↑](https://en.wikipedia.org/wiki/Kronecker_product#cite_ref-20) Liu, Shuangzhe; Trenkler, Götz (2008). "Hadamard, Khatri-Rao, Kronecker and other matrix products". *International Journal of Information and Systems Sciences*. **4** (1): 160–177.
21. [↑](https://en.wikipedia.org/wiki/Kronecker_product#cite_ref-slyusar_21-0) Slyusar, V.I. (1998) \[27 December 1996\]. ["End products in matrices in radar applications"](http://slyusar.kiev.ua/en/IZV_1998_3.pdf) (PDF). *[Radioelectronics and Communications Systems](https://en.wikipedia.org/wiki/Radioelectronics_and_Communications_Systems)*. **41** (3): 50–53.
22. [1](https://en.wikipedia.org/wiki/Kronecker_product#cite_ref-lecture_22-0) [2](https://en.wikipedia.org/wiki/Kronecker_product#cite_ref-lecture_22-1) Slyusar, Vadym (1999). ["New matrix operations for DSP"](https://www.researchgate.net/publication/342918804) (self-published lecture). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.13140/RG.2.2.31620.76164/1](https://doi.org/10.13140%2FRG.2.2.31620.76164%2F1) – via [ResearchGate](https://en.wikipedia.org/wiki/ResearchGate).
23. [1](https://en.wikipedia.org/wiki/Kronecker_product#cite_ref-slyusar2_23-0) [2](https://en.wikipedia.org/wiki/Kronecker_product#cite_ref-slyusar2_23-1) Slyusar, V.I. (March 13, 1998). ["A Family of Face Products of Matrices and its Properties"](http://slyusar.kiev.ua/FACE.pdf) (PDF). *Cybernetics and Systems Analysis C/C of Kibernetika I Sistemnyi Analiz. 1999*. **35** (3): 379–384. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/BF02733426](https://doi.org/10.1007%2FBF02733426). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [119661450](https://api.semanticscholar.org/CorpusID:119661450).
24. [↑](https://en.wikipedia.org/wiki/Kronecker_product#cite_ref-DIPED_24-0) Slyusar, V.I. (1997-09-15). [*New operations of matrices product for applications of radars*](http://slyusar.kiev.ua/DIPED_1997.pdf) (PDF). Direct and Inverse Problems of Electromagnetic and Acoustic Wave Theory (DIPED-97), Lviv. pp. 73–74.
25. [↑](https://en.wikipedia.org/wiki/Kronecker_product#cite_ref-tensorsketch_25-0) Ahle, Thomas Dybdahl; Knudsen, Jakob Bæk Tejs (2019-09-03). "Almost optimal tensor sketch". [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1909.01821](https://arxiv.org/abs/1909.01821) \[[cs.DS](https://arxiv.org/archive/cs.DS)\].
26. [↑](https://en.wikipedia.org/wiki/Kronecker_product#cite_ref-ninh_26-0) Ninh, Pham; [Pagh, Rasmus](https://en.wikipedia.org/wiki/Rasmus_Pagh) (2013). *Fast and scalable polynomial kernels via explicit feature maps*. SIGKDD international conference on Knowledge discovery and data mining. Association for Computing Machinery. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/2487575.2487591](https://doi.org/10.1145%2F2487575.2487591).

## References

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kronecker_product&action=edit&section=14)\]

- [Horn, Roger A.](https://en.wikipedia.org/wiki/Roger_Horn); [Johnson, Charles R.](https://en.wikipedia.org/wiki/Charles_Royal_Johnson) (1991). [*Topics in Matrix Analysis*](https://books.google.com/books?id=LeuNXB2bl5EC&q=%22Kronecker+product%22). Cambridge University Press. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-521-46713-1](https://en.wikipedia.org/wiki/Special:BookSources/978-0-521-46713-1).
- Jain, Anil K. (1989). [*Fundamentals of Digital Image Processing*](https://books.google.com/books?id=GANSAAAAMAAJ&q=%22Kronecker+product%22). Prentice Hall. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[1989fdip.book.....J](https://scixplorer.org/abs/1989fdip.book.....J). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-13-336165-0](https://en.wikipedia.org/wiki/Special:BookSources/978-0-13-336165-0).
- Steeb, Willi-Hans (1997). *Matrix Calculus and Kronecker Product with Applications and C++ Programs*. World Scientific Publishing. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-981-02-3241-2](https://en.wikipedia.org/wiki/Special:BookSources/978-981-02-3241-2).
- Steeb, Willi-Hans (2006). [*Problems and Solutions in Introductory and Advanced Matrix Calculus*](https://books.google.com/books?id=CSDbVU1Eg3UC&q=%22Kronecker+product%22). World Scientific Publishing. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-981-256-916-5](https://en.wikipedia.org/wiki/Special:BookSources/978-981-256-916-5).
- Liu, Shuangzhe; Trenkler, Götz (2008). "Hadamard, Khatri-Rao, Kronecker and other matrix products". *International Journal of Information and Systems Sciences*. **4**: 160–177.

## External links

\[
[edit](https://en.wikipedia.org/w/index.php?title=Kronecker_product&action=edit&section=15)\]

- ["Tensor product"](https://www.encyclopediaofmath.org/index.php?title=Tensor_product). *[Encyclopedia of Mathematics](https://en.wikipedia.org/wiki/Encyclopedia_of_Mathematics)*. EMS Press. 2001 \[1994\].
- ["Kronecker product"](https://planetmath.org/KroneckerProduct). *[PlanetMath](https://en.wikipedia.org/wiki/PlanetMath)*.
- ["Kronecker product"](http://mathworld.wolfram.com/KroneckerProduct.html). *MathWorld*.
- ["New Kronecker product problems"](https://web.archive.org/web/20211104202500/https://issc.uj.ac.za/downloads/problems/newkronecker.pdf) (PDF). Archived from [the original](http://issc.uj.ac.za/downloads/problems/newkronecker.pdf) (PDF) on 2021-11-04. Retrieved 2009-08-19.
- ["Earliest uses"](http://jeff560.tripod.com/k.html). The entry on the Kronecker, Zehfuss, or Direct Product of matrices has historical information.
- [calculate Kronecker product of two matrices](https://sourceforge.net/projects/kronecker/). *[SourceForge](https://en.wikipedia.org/wiki/SourceForge)* (generic C++ and Fortran 90 source code). 2015-06-27.
- ["Kronecker product"](http://rosettacode.org/wiki/Kronecker_product). *RosettaCode.org*. 31 December 2020. Retrieved 2021-01-13. Software source in more than 40 languages.
