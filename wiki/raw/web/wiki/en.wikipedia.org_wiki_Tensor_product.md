---
source_url: https://en.wikipedia.org/wiki/Tensor_product
ingested: 2026-12-28
kind: web-capture
title: "Tensor product"
sha256: d00828e2ec9949920db36a4b76a13b07607b026d038f886c254cbf44443be5d9
---
# Tensor product

In [mathematics](https://en.wikipedia.org/wiki/Mathematics), the **tensor product**  of two [vector spaces](https://en.wikipedia.org/wiki/Vector_space)  and  (over the same [field](<https://en.wikipedia.org/wiki/Field_(mathematics)>)) is a vector space to which is associated a [bilinear map](https://en.wikipedia.org/wiki/Bilinear_map)  that maps a pair , where , to an element of  denoted .[\[1\]](https://en.wikipedia.org/wiki/Tensor_product#cite_note-1)

An element of the form  is called the **tensor product** of  and . An element of  is a [tensor](https://en.wikipedia.org/wiki/Tensor), and the tensor product of two vectors is sometimes called an *elementary tensor* or a *decomposable tensor*. The elementary tensors [span](https://en.wikipedia.org/wiki/Linear_span)  in the sense that every element of  is a sum of elementary tensors. If [bases](<https://en.wikipedia.org/wiki/Basis_(linear_algebra)>) are given for  and , a basis of  is formed by all tensor products of a basis element of  and a basis element of .

The tensor product of two vector spaces captures the properties of all bilinear maps in the sense that a bilinear map from  into another vector space  factors uniquely through a [linear map](https://en.wikipedia.org/wiki/Linear_map)  (see [§ Universal property](https://en.wikipedia.org/wiki/Tensor_product#Universal_property)), i.e. the bilinear map is associated to a unique linear map from the tensor product  to .

Tensor products are used in many application areas, including physics and engineering. For example, in [general relativity](https://en.wikipedia.org/wiki/General_relativity), the [gravitational field](https://en.wikipedia.org/wiki/Gravitational_field) is described through the [metric tensor](https://en.wikipedia.org/wiki/Metric_tensor), which is a [tensor field](https://en.wikipedia.org/wiki/Tensor_field) with one tensor at each point of the [space-time](https://en.wikipedia.org/wiki/Space-time) [manifold](https://en.wikipedia.org/wiki/Manifold), and each belonging to the tensor product of the [cotangent space](https://en.wikipedia.org/wiki/Cotangent_space) at the point with itself.

## Definitions and constructions

\[
[edit](https://en.wikipedia.org/w/index.php?title=Tensor_product&action=edit&section=1)\]

The *tensor product* of two vector spaces is a vector space that is defined [up to](https://en.wikipedia.org/wiki/Up_to) an [isomorphism](https://en.wikipedia.org/wiki/Isomorphism). There are several equivalent ways to define it. Most consist of defining explicitly a vector space that is called a tensor product, and, generally, the equivalence proof results almost immediately from the basic properties of the vector spaces that are so defined.

The tensor product can also be defined through a [universal property](https://en.wikipedia.org/wiki/Universal_property); see [§ Universal property](https://en.wikipedia.org/wiki/Tensor_product#Universal_property), below. As for every universal property, all [objects](<https://en.wikipedia.org/wiki/Object_(category_theory)>) that satisfy the property are isomorphic through a unique isomorphism that is compatible with the universal property. When this definition is used, the other definitions may be viewed as constructions of objects satisfying the universal property and as proofs that there are objects satisfying the universal property, that is that tensor products exist.

### From bases

\[
[edit](https://en.wikipedia.org/w/index.php?title=Tensor_product&action=edit&section=2)\]

Let V and W be two [vector spaces](https://en.wikipedia.org/wiki/Vector_space) over a [field](<https://en.wikipedia.org/wiki/Field_(mathematics)>) F, with respective [bases](<https://en.wikipedia.org/wiki/Basis_(linear_algebra)>)  and .

The *tensor product*  of V and W is a vector space that has as a basis the set of all  with  and , regarded purely as symbols with no further meaning. This definition can be formalized in the following way (this formalization is rarely used in practice, as the preceding informal definition is generally sufficient):  is the set of [functions](<https://en.wikipedia.org/wiki/Function_(mathematics)>) from the [Cartesian product](https://en.wikipedia.org/wiki/Cartesian_product)  to F that have a finite number of nonzero values. The [pointwise operations](https://en.wikipedia.org/wiki/Pointwise_operation) make  a vector space. The function that maps  to 1 and the other elements of  to 0 is denoted .

The set , called the *tensor product* of the bases  and , is straightforwardly a basis of .

Equivalently, we can  define  to be the set of [bilinear forms](https://en.wikipedia.org/wiki/Bilinear_form) on  that are nonzero at only a finite number of elements of . To see this, given   and a bilinear form ,  we can decompose  and  in the bases  and  as:
where only a finite number of 's and 's are nonzero, and find by the bilinearity of  that:

Hence, we see that the value of for any is uniquely and totally determined by the values that it takes on . This lets us extend the maps defined on as before into bilinear maps , by letting:

Then we can express any bilinear form  as a (potentially infinite) formal linear combination of the  maps according to:
making these maps similar to a [Schauder basis](https://en.wikipedia.org/wiki/Schauder_basis) for the vector space  of all bilinear forms on . To instead have it be a proper Hamel [basis](<https://en.wikipedia.org/wiki/Basis_(linear_algebra)>), it only remains to add the requirement that  is nonzero at an only a finite number of elements of , and consider the subspace of such maps instead.

In either construction, the *tensor product of two vectors* is defined from their decomposition on the bases. More precisely, taking the basis decompositions of  and  as before:

This definition is quite clearly derived from the coefficients of  in the expansion by bilinearity of  using the bases  and , as done above. It is then straightforward to verify that with this definition, the map  is a bilinear map from  to  satisfying the [universal property](https://en.wikipedia.org/wiki/Universal_property) that any construction of the tensor product satisfies (see below).

If arranged into a rectangular array, the [coordinate vector](https://en.wikipedia.org/wiki/Coordinate_vector) of  is the [outer product](https://en.wikipedia.org/wiki/Outer_product) of the coordinate vectors of   and . Therefore, the tensor product is a generalization of the outer product, that is, an abstraction of it beyond coordinate vectors.

A limitation of this definition of the tensor product is that, if one changes bases, a different tensor product is defined. However, the decomposition on one basis of the elements of the other basis defines a [canonical isomorphism](https://en.wikipedia.org/wiki/Canonical_isomorphism) between the two tensor products of vector spaces, which allows identifying them. Also, contrarily to the two following alternative definitions, this definition cannot be extended into a definition of the [tensor product of modules](https://en.wikipedia.org/wiki/Tensor_product_of_modules) over a [ring](<https://en.wikipedia.org/wiki/Ring_(mathematics)>).

### As a quotient space

\[
[edit](https://en.wikipedia.org/w/index.php?title=Tensor_product&action=edit&section=3)\]

A construction of the tensor product that is basis independent can be obtained in the following way.

Let V and W be two [vector spaces](https://en.wikipedia.org/wiki/Vector_space) over a [field F](<https://en.wikipedia.org/wiki/Field_(mathematics)>).

One considers first a vector space L that has the [Cartesian product](https://en.wikipedia.org/wiki/Cartesian_product)  as a [basis](<https://en.wikipedia.org/wiki/Basis_(linear_algebra)>). That is, the basis elements of L are the [pairs](https://en.wikipedia.org/wiki/Ordered_pair)  with  and . To get such a vector space, one can define it as the vector space of the [functions](<https://en.wikipedia.org/wiki/Function_(mathematics)>)  that have a finite number of nonzero values and identifying  with the function that takes the value 1 on  and 0 otherwise.

Let R be the [linear subspace](https://en.wikipedia.org/wiki/Linear_subspace) of L that is spanned by the relations that the tensor product must satisfy. More precisely, R is [spanned by](https://en.wikipedia.org/wiki/Linear_span) the elements of one of the forms:

where , and .

Then, the tensor product is defined as the [quotient space](<https://en.wikipedia.org/wiki/Quotient_space_(linear_algebra)>):

and the image of in this quotient is denoted .

It is straightforward to prove that the result of this construction satisfies the [universal property](https://en.wikipedia.org/wiki/Universal_property) considered below. (A very similar construction can be used to define the [tensor product of modules](https://en.wikipedia.org/wiki/Tensor_product_of_modules).)

### Universal property

\[
[edit](https://en.wikipedia.org/w/index.php?title=Tensor_product&action=edit&section=4)\]

In this section, the [universal property](https://en.wikipedia.org/wiki/Universal_property) satisfied by the tensor product is described. As for every universal property, two objects that satisfy the property are related by a unique [isomorphism](https://en.wikipedia.org/wiki/Isomorphism). It follows that this is a (non-constructive) way to define the tensor product of two vector spaces. In this context, the preceding constructions of tensor products may be viewed as proofs of existence of the tensor product so defined.

A consequence of this approach is that every property of the tensor product can be deduced from the universal property, and that, in practice, one may forget the method that has been used to prove its existence.

The "universal-property definition" of the tensor product of two vector spaces is the following (recall that a [bilinear map](https://en.wikipedia.org/wiki/Bilinear_map) is a function that is *separately* [linear](https://en.wikipedia.org/wiki/Linear_map) in each of its arguments):

  The *tensor product* of two vector spaces V and W is a vector space denoted as , together with a bilinear map  from  to , such that, for every bilinear map , there is a *unique* linear map , such that  (that is,  for every  and ).

### Linearly disjoint

\[
[edit](https://en.wikipedia.org/w/index.php?title=Tensor_product&action=edit&section=5)\]

Like the universal property above, the following characterization may also be used to determine whether or not a given vector space and given bilinear map form a tensor product.[\[2\]](https://en.wikipedia.org/wiki/Tensor_product#cite_note-FOOTNOTETrèves2006403–404-2)

**Theorem**—Let , and  be complex vector spaces and let  be a bilinear map. Then  is a tensor product of  and  if and only if<sup>[\[2\]](https://en.wikipedia.org/wiki/Tensor_product#cite_note-FOOTNOTETrèves2006403–404-2)</sup> the image of  spans all of  (that is, ), and also  and  are *-linearly disjoint*, which by definition means that for all positive integers  and all elements  and  such that ,

1. if all  are [linearly independent](https://en.wikipedia.org/wiki/Linearly_independent) then all  are , and
2. if all are linearly independent then all are .

Equivalently, and are -linearly disjoint if and only if for all linearly independent sequences in and all linearly independent sequences in , the vectors are linearly independent.

For example, it follows immediately that if  and , where  and  are positive integers, then one may set  and define the bilinear map as 
to form the tensor product of  and .<sup>[\[3\]](https://en.wikipedia.org/wiki/Tensor_product#cite_note-FOOTNOTETrèves2006407-3)</sup> Often, this map  is denoted by  so that

As another example, suppose that  is the vector space of all complex-valued functions on a set  with addition and scalar multiplication defined pointwise (meaning that  is the map  and  is the map ). Let  and  be any sets and for any  and , let  denote the function defined by . 
If  and  are vector subspaces then the vector subspace  of  together with the bilinear map: 
form a tensor product of  and .[\[3\]](https://en.wikipedia.org/wiki/Tensor_product#cite_note-FOOTNOTETrèves2006407-3)

## Properties

\[
[edit](https://en.wikipedia.org/w/index.php?title=Tensor_product&action=edit&section=6)\]

### Dimension

\[
[edit](https://en.wikipedia.org/w/index.php?title=Tensor_product&action=edit&section=7)\]

If *V* and *W* are vector spaces of finite [dimension](<https://en.wikipedia.org/wiki/Dimension_(linear_algebra)>), then  is finite-dimensional, and its dimension is the product of the dimensions of *V* and *W*.

This results from the fact that a basis of  is formed by taking all tensor products of a basis element of *V* and a basis element of *W*.

### Associativity

\[
[edit](https://en.wikipedia.org/w/index.php?title=Tensor_product&action=edit&section=8)\]

The tensor product is [associative](https://en.wikipedia.org/wiki/Associative) in the sense that, given three vector spaces , there is a canonical isomorphism:

that maps to .

This allows omitting parentheses in the tensor product of more than two vector spaces or vectors.

### Commutativity as vector space operation

\[
[edit](https://en.wikipedia.org/w/index.php?title=Tensor_product&action=edit&section=9)\]

The tensor product of two vector spaces  and  is [commutative](https://en.wikipedia.org/wiki/Commutative)  in the sense that there is a canonical isomorphism:

that maps to .

On the other hand, even when , the tensor product of vectors is not commutative; that is , in general.

The map  from  to itself induces a linear [automorphism](https://en.wikipedia.org/wiki/Automorphism) that is called a **braiding map**. 
More generally and as usual (see [tensor algebra](https://en.wikipedia.org/wiki/Tensor_algebra)), let  denote the tensor product of n copies of the vector space V. For every [permutation](https://en.wikipedia.org/wiki/Permutation) s of the first n positive integers, the map:

induces a linear automorphism of , which is called a braiding map. This determines a right [action](https://en.wikipedia.org/wiki/Group_action) of the [symmetric group](https://en.wikipedia.org/wiki/Symmetric_group)  on .

## Tensor product of linear maps

\[
[edit](https://en.wikipedia.org/w/index.php?title=Tensor_product&action=edit&section=10)\]

Given a linear map , and a vector space W, the *tensor product:*

is the unique linear map such that:

The tensor product is defined similarly.

Given two linear maps and , their tensor product:

is the unique linear map that satisfies:

One has:

In terms of [category theory](https://en.wikipedia.org/wiki/Category_theory), this means that the tensor product is a [bifunctor](https://en.wikipedia.org/wiki/Bifunctor) from the [category](<https://en.wikipedia.org/wiki/Category_(mathematics)>) of vector spaces to itself.[\[4\]](https://en.wikipedia.org/wiki/Tensor_product#cite_note-4)

If f and g are both [injective](https://en.wikipedia.org/wiki/Injective) or [surjective](https://en.wikipedia.org/wiki/Surjective), then the same is true for all above defined linear maps. In particular, the tensor product with a vector space is an [exact functor](https://en.wikipedia.org/wiki/Exact_functor); this means that every [exact sequence](https://en.wikipedia.org/wiki/Exact_sequence) is mapped to an exact sequence ([tensor products of modules](https://en.wikipedia.org/wiki/Tensor_product_of_modules) do not transform injections into injections, but they are [right exact functors](https://en.wikipedia.org/wiki/Right_exact_functor)).

By choosing bases of all vector spaces involved, the linear maps *f* and *g* can be represented by [matrices](<https://en.wikipedia.org/wiki/Matrix_(mathematics)>). Then, depending on how the tensor  is vectorized, the matrix describing the tensor product  is the [Kronecker product](https://en.wikipedia.org/wiki/Kronecker_product) of the two matrices. For example, if *V*, *X*, *W*, and *U* above are all two-dimensional and bases have been fixed for all of them, and *f* and *g* are given by the matrices:
respectively, then the tensor product of these two matrices is:

The resultant rank is at most 4, and thus the resultant dimension is 4. *rank* here denotes the [tensor rank](https://en.wikipedia.org/wiki/Tensor_rank) i.e. the number of requisite indices (while the [matrix rank](https://en.wikipedia.org/wiki/Matrix_rank) counts the number of degrees of freedom in the resulting array).<sup>\[*[clarification needed](https://en.wikipedia.org/wiki/Wikipedia:Please_clarify)*\]</sup> .

A [dyadic product](https://en.wikipedia.org/wiki/Dyadic_product) is the special case of the tensor product between two vectors of the same dimension.

## General tensors

\[
[edit](https://en.wikipedia.org/w/index.php?title=Tensor_product&action=edit&section=11)\]

For non-negative integers *r* and *s* a type  [tensor](https://en.wikipedia.org/wiki/Tensor) on a vector space *V* is an element of:
Here  is the [dual vector space](https://en.wikipedia.org/wiki/Dual_vector_space) (which consists of all [linear maps](https://en.wikipedia.org/wiki/Linear_map) *f* from *V* to the ground field *K*).

There is a product map, called the *(tensor) product of tensors*:[\[5\]](https://en.wikipedia.org/wiki/Tensor_product#cite_note-5)

It is defined by grouping all occurring "factors" *V* together: writing  for an element of *V* and  for an element of the dual space:

If *V* is finite dimensional, then picking a basis of *V* and the corresponding [dual basis](https://en.wikipedia.org/wiki/Dual_basis) of  naturally induces a basis of  (this basis is described in the [article on Kronecker products](https://en.wikipedia.org/wiki/Kronecker_product#Abstract_properties)). In terms of these bases, the [components](https://en.wikipedia.org/wiki/Coordinate_vector) of a (tensor) product of two (or more) [tensors](https://en.wikipedia.org/wiki/Tensor) can be computed. For example, if *F* and *G* are two [covariant](https://en.wikipedia.org/wiki/Covariance_and_contravariance_of_vectors) tensors of orders *m* and *n* respectively (i.e.  and ), then the components of their tensor product are given by:[\[6\]](https://en.wikipedia.org/wiki/Tensor_product#cite_note-6)

Thus, the components of the tensor product of two tensors are the ordinary product of the components of each tensor. Another example: let **U** be a tensor of type (1, 1) with components , and let **V** be a tensor of type  with components . Then:
and:

Tensors equipped with their product operation form an [algebra](https://en.wikipedia.org/wiki/Algebra_over_a_field), called the [tensor algebra](https://en.wikipedia.org/wiki/Tensor_algebra), which is [graded](https://en.wikipedia.org/wiki/Graded_algebra) by the order of a tensor.

### Evaluation map and tensor contraction

\[
[edit](https://en.wikipedia.org/w/index.php?title=Tensor_product&action=edit&section=12)\]

For tensors of type (1, 1) there is a canonical **evaluation map:**
defined by its action on pure tensors:

More generally, for tensors of type , with *r*, *s* > 0, there is a map, called [tensor contraction](https://en.wikipedia.org/wiki/Tensor_contraction):
(The copies of  and  on which this map is to be applied must be specified.)

On the other hand, if  is *finite-dimensional*, there is a canonical map in the other direction (called the **coevaluation map**):
where  is any basis of , and  is its [dual basis](https://en.wikipedia.org/wiki/Dual_basis). This map does not depend on the choice of basis.[\[7\]](https://en.wikipedia.org/wiki/Tensor_product#cite_note-7)

The interplay of evaluation and coevaluation can be used to characterize finite-dimensional vector spaces without referring to bases.[\[8\]](https://en.wikipedia.org/wiki/Tensor_product#cite_note-8)

### Adjoint representation

\[
[edit](https://en.wikipedia.org/w/index.php?title=Tensor_product&action=edit&section=13)\]

The tensor product  may be naturally viewed as a module for the [Lie algebra](https://en.wikipedia.org/wiki/Lie_algebra)  by means of the diagonal action: for simplicity let us assume , then, for each ,
where  is the [transpose](https://en.wikipedia.org/wiki/Transpose) of *u*, that is, in terms of the obvious pairing on ,

There is a canonical isomorphism given by:

Under this isomorphism, every *u* in  may be first viewed as an endomorphism of  and then viewed as an endomorphism of . In fact it is the [adjoint representation](https://en.wikipedia.org/wiki/Adjoint_representation_of_a_Lie_algebra) ad(*u*) of .

## Linear maps as tensors

\[
[edit](https://en.wikipedia.org/w/index.php?title=Tensor_product&action=edit&section=14)\]

Given two finite dimensional vector spaces *U*, *V* over the same field *K*, denote the [dual space](https://en.wikipedia.org/wiki/Dual_space) of *U* as *U\**, and the *K*-vector space of all linear maps from *U* to *V* as Hom(*U*,*V*). There is an isomorphism:
defined by an action of the pure tensor  on an element of ,

Its "inverse" can be defined using a basis  and its dual basis  as in the section "[Evaluation map and tensor contraction](https://en.wikipedia.org/wiki/Tensor_product#Evaluation_map_and_tensor_contraction)" above:

This result implies:
which automatically gives the important fact that  forms a basis of  where  are bases of *U* and *V*.

Furthermore, given three vector spaces *U*, *V*, *W* the tensor product is linked to the vector space of *all* linear maps, as follows:
This is an example of [adjoint functors](https://en.wikipedia.org/wiki/Adjoint_functor): the tensor product is "left adjoint" to Hom.

## Tensor products of modules over a ring

\[
[edit](https://en.wikipedia.org/w/index.php?title=Tensor_product&action=edit&section=15)\]

The tensor product of two [modules](<https://en.wikipedia.org/wiki/Module_(mathematics)>) *A* and *B* over a [commutative](https://en.wikipedia.org/wiki/Commutative_ring)[ring](<https://en.wikipedia.org/wiki/Ring_(mathematics)>) *R* is defined in exactly the same way as the tensor product of vector spaces over a field:
where now  is the [free *R*-module](https://en.wikipedia.org/wiki/Free_module) generated by the cartesian product and *G* is the *R*-module generated by [these relations](https://en.wikipedia.org/wiki/Tensor_product_of_modules#Balanced_product).

More generally, the tensor product can be defined even if the ring is [non-commutative](https://en.wikipedia.org/wiki/Noncommutative_ring). In this case *A* has to be a right-*R*-module and *B* is a left-*R*-module, and instead of the last two relations above, the relation:
is imposed. If *R* is non-commutative, this is no longer an *R*-module, but just an [abelian group](https://en.wikipedia.org/wiki/Abelian_group).

The universal property also carries over, slightly modified: the map  defined by  is a [middle linear map](https://en.wikipedia.org/wiki/Tensor_product_of_modules#Balanced_product) (referred to as "the canonical middle linear map"<sup>[\[9\]](https://en.wikipedia.org/wiki/Tensor_product#cite_note-9)</sup>); that is, it satisfies:[\[10\]](https://en.wikipedia.org/wiki/Tensor_product#cite_note-chen-10)

The first two properties make *φ* a bilinear map of the [abelian group](https://en.wikipedia.org/wiki/Abelian_group) . For any middle linear map  of , a unique [group homomorphism](https://en.wikipedia.org/wiki/Group_homomorphism) *f* of  satisfies , and this property determines  within [group isomorphism](https://en.wikipedia.org/wiki/Group_isomorphism). See the [main article](https://en.wikipedia.org/wiki/Tensor_product_of_modules) for details.

### Tensor product of modules over a non-commutative ring

\[
[edit](https://en.wikipedia.org/w/index.php?title=Tensor_product&action=edit&section=16)\]

Let *A* be a right *R*-module and *B* be a left *R*-module. Then the tensor product of *A* and *B* is an abelian group defined by:
where  is a [free abelian group](https://en.wikipedia.org/wiki/Free_abelian_group) over  and G is the subgroup of  generated by relations:

The universal property can be stated as follows. Let *G* be an abelian group with a map  that is bilinear, in the sense that:

Then there is a unique map such that for all and .

Furthermore, we can give a module structure under some extra conditions:

1. If *A* is a (*S*,*R*)-bimodule, then  is a left *S*-module, where .
2. If *B* is a (*R*,*S*)-bimodule, then  is a right *S*-module, where .
3. If *A* is a (*S*,*R*)-bimodule and *B* is a (*R*,*T*)-bimodule, then  is a (*S*,*T*)-bimodule, where the left and right actions are defined in the same way as the previous two examples.
4. If *R* is a commutative ring, then *A* and *B* are (*R*,*R*)-bimodules where  and . By 3), we can conclude  is a (*R*,*R*)-bimodule.

### Computing the tensor product

\[
[edit](https://en.wikipedia.org/w/index.php?title=Tensor_product&action=edit&section=17)\]

For vector spaces, the tensor product  is quickly computed since bases of *V* of *W* immediately determine a basis of , as was mentioned above. For modules over a general (commutative) ring, not every module is free. For example, **Z**/*n***Z** is not a free abelian group (**Z**-module). The tensor product with **Z**/*n***Z** is given by:

More generally, given a [presentation](https://en.wikipedia.org/wiki/Presentation_of_a_module) of some *R*-module *M*, that is, a number of generators  together with relations:
the tensor product can be computed as the following [cokernel](https://en.wikipedia.org/wiki/Cokernel):

Here , and the map  is determined by sending some  in the *j*th copy of  to  (in ). Colloquially, this may be rephrased by saying that a presentation of *M* gives rise to a presentation of . This is referred to by saying that the tensor product is a [right exact functor](https://en.wikipedia.org/wiki/Right_exact_functor). It is not in general left exact, that is, given an injective map of *R*-modules , the tensor product:
is not usually injective. For example, tensoring the (injective) map given by multiplication with *n*, *n* : **Z** → **Z** with **Z**/*n***Z** yields the zero map 0 : **Z**/*n***Z** → **Z**/*n***Z**, which is not injective. Higher [Tor functors](https://en.wikipedia.org/wiki/Tor_functor) measure the defect of the tensor product being not left exact. All higher Tor functors are assembled in the [derived tensor product](https://en.wikipedia.org/wiki/Derived_tensor_product).

## Tensor product of algebras

\[
[edit](https://en.wikipedia.org/w/index.php?title=Tensor_product&action=edit&section=18)\]

Let *R* be a commutative ring. The tensor product of *R*-modules applies, in particular, if *A* and *B* are [*R*-algebras](<https://en.wikipedia.org/wiki/Algebra_(ring_theory)>). In this case, the tensor product  is an *R*-algebra itself by putting:
For example:

A particular example is when *A* and *B* are fields containing a common subfield *R*. The [tensor product of fields](https://en.wikipedia.org/wiki/Tensor_product_of_fields) is closely related to [Galois theory](https://en.wikipedia.org/wiki/Galois_theory): if, say, *A* = *R*\[*x*\] / *f*(*x*), where *f* is some [irreducible polynomial](https://en.wikipedia.org/wiki/Irreducible_polynomial) with coefficients in *R*, the tensor product can be calculated as:
where now *f* is interpreted as the same polynomial, but with its coefficients regarded as elements of *B*. In the larger field *B*, the polynomial may become reducible, which brings in Galois theory. For example, if *A* = *B* is a [Galois extension](https://en.wikipedia.org/wiki/Galois_extension) of *R*, then:
is isomorphic (as an *A*-algebra) to .

## Eigenconfigurations of tensors

\[
[edit](https://en.wikipedia.org/w/index.php?title=Tensor_product&action=edit&section=19)\]

Square [matrices](<https://en.wikipedia.org/wiki/Matrix_(mathematics)>)  with entries in a [field](<https://en.wikipedia.org/wiki/Field_(mathematics)>)  represent [linear maps](https://en.wikipedia.org/wiki/Linear_map) of [vector spaces](https://en.wikipedia.org/wiki/Vector_space), say , and thus linear maps  of [projective spaces](https://en.wikipedia.org/wiki/Projective_spaces) over . If  is [nonsingular](https://en.wikipedia.org/wiki/Invertible_matrix) then  is [well-defined](https://en.wikipedia.org/wiki/Well-defined) everywhere, and the [eigenvectors](https://en.wikipedia.org/wiki/Eigenvalues_and_eigenvectors) of  correspond to the fixed points of . The *eigenconfiguration* of  consists of  points in , provided  is generic and  is [algebraically closed](https://en.wikipedia.org/wiki/Algebraically_closed_field). The fixed points of nonlinear maps are the eigenvectors of tensors. Let  be a -dimensional tensor of format  with entries  lying in an algebraically closed field  of [characteristic](<https://en.wikipedia.org/wiki/Characteristic_(algebra)>) zero. Such a tensor  defines [polynomial maps](https://en.wikipedia.org/wiki/Morphism_of_algebraic_varieties)  and  with coordinates:

Thus each of the  coordinates of  is a [homogeneous polynomial](https://en.wikipedia.org/wiki/Homogeneous_polynomial)  of degree  in . The eigenvectors of  are the solutions of the constraint:
and the eigenconfiguration is given by the [variety](https://en.wikipedia.org/wiki/Algebraic_variety) of the  [minors](<https://en.wikipedia.org/wiki/Minor_(linear_algebra)>) of this matrix.[\[11\]](https://en.wikipedia.org/wiki/Tensor_product#cite_note-11)

## Other examples of tensor products

\[
[edit](https://en.wikipedia.org/w/index.php?title=Tensor_product&action=edit&section=20)\]

### Topological tensor products

\[
[edit](https://en.wikipedia.org/w/index.php?title=Tensor_product&action=edit&section=21)\]

[Hilbert spaces](https://en.wikipedia.org/wiki/Hilbert_space) generalize finite-dimensional vector spaces to arbitrary dimensions. There is [an analogous operation](https://en.wikipedia.org/wiki/Tensor_product_of_Hilbert_spaces), also called the "tensor product," that makes Hilbert spaces a [symmetric monoidal category](https://en.wikipedia.org/wiki/Symmetric_monoidal_category).  It is essentially constructed as the [metric space completion](https://en.wikipedia.org/wiki/Complete_metric_space#Completion) of the algebraic tensor product discussed above.  However, it does not satisfy the obvious analogue of the universal property defining tensor products;<sup>[\[12\]](https://en.wikipedia.org/wiki/Tensor_product#cite_note-12)</sup> the morphisms for that property must be restricted to [Hilbert–Schmidt operators](https://en.wikipedia.org/wiki/Hilbert–Schmidt_operator).[\[13\]](https://en.wikipedia.org/wiki/Tensor_product#cite_note-13)

In situations where the imposition of an inner product is inappropriate, one can still attempt to complete the algebraic tensor product, as a [topological tensor product](https://en.wikipedia.org/wiki/Topological_tensor_product).  However, such a construction is no longer uniquely specified: in many cases, there are multiple natural topologies on the algebraic tensor product.

### Tensor product of graded vector spaces

\[
[edit](https://en.wikipedia.org/w/index.php?title=Tensor_product&action=edit&section=22)\]

Some vector spaces can be decomposed into [direct sums](https://en.wikipedia.org/wiki/Direct_sum) of subspaces. In such cases, the tensor product of two spaces can be decomposed into sums of products of the subspaces (in analogy to the way that multiplication distributes over addition).

### Tensor product of representations

\[
[edit](https://en.wikipedia.org/w/index.php?title=Tensor_product&action=edit&section=23)\]

Vector spaces endowed with an additional multiplicative structure are called [algebras](https://en.wikipedia.org/wiki/Algebra_over_a_field). The tensor product of such algebras is described by the [Littlewood–Richardson rule](https://en.wikipedia.org/wiki/Littlewood–Richardson_rule).

### Tensor product of algebraic fields

\[
[edit](https://en.wikipedia.org/w/index.php?title=Tensor_product&action=edit&section=24)\]

Given two fields that are [algebraic extensions](https://en.wikipedia.org/wiki/Algebraic_extension) of a common base field, their tensor product over the base field is again algebraic over the base field.  Specifically, it is the algebraic extension generated by the products of the generators of the original two fields.<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup> For example, the tensor product over the rational numbers of  and  is generated by , , , and , and can be denoted .

### Tensor product of quadratic forms

\[
[edit](https://en.wikipedia.org/w/index.php?title=Tensor_product&action=edit&section=25)\]

### Tensor product of multilinear forms

\[
[edit](https://en.wikipedia.org/w/index.php?title=Tensor_product&action=edit&section=26)\]

Given two [multilinear forms](https://en.wikipedia.org/wiki/Multilinear_form)  and  on a vector space  over the field  their tensor product is the multilinear form:[\[14\]](https://en.wikipedia.org/wiki/Tensor_product#cite_note-An_Introduction_to_Manifolds-14)

This is a special case of the [product of tensors](https://en.wikipedia.org/wiki/Tensor_product#General_tensors) if they are seen as multilinear maps (see also [tensors as multilinear maps](https://en.wikipedia.org/wiki/Tensor#As_multilinear_maps)). Thus the components of the tensor product of multilinear forms can be computed by the [Kronecker product](https://en.wikipedia.org/wiki/Kronecker_product).

### Tensor product of sheaves of modules

\[
[edit](https://en.wikipedia.org/w/index.php?title=Tensor_product&action=edit&section=27)\]

### Tensor product of line bundles

\[
[edit](https://en.wikipedia.org/w/index.php?title=Tensor_product&action=edit&section=28)\]

### Tensor product of fields

\[
[edit](https://en.wikipedia.org/w/index.php?title=Tensor_product&action=edit&section=29)\]

### Tensor product of graphs

\[
[edit](https://en.wikipedia.org/w/index.php?title=Tensor_product&action=edit&section=30)\]

It should be mentioned that, though called "tensor product", this is not a tensor product of graphs in the above sense; actually it is the [category-theoretic product](<https://en.wikipedia.org/wiki/Product_(category_theory)>) in the category of graphs and [graph homomorphisms](https://en.wikipedia.org/wiki/Graph_homomorphism). However it is actually the [Kronecker tensor product](https://en.wikipedia.org/wiki/Kronecker_product) of the [adjacency matrices](https://en.wikipedia.org/wiki/Adjacency_matrix) of the graphs. Compare also the section [Tensor product of linear maps](https://en.wikipedia.org/wiki/Tensor_product#Tensor_product_of_linear_maps) above.

### Monoidal categories

\[
[edit](https://en.wikipedia.org/w/index.php?title=Tensor_product&action=edit&section=31)\]

The most general setting for the tensor product is the [monoidal category](https://en.wikipedia.org/wiki/Monoidal_category). It captures the algebraic essence of tensoring, without making any specific reference to what is being tensored. Thus, all tensor products can be expressed as an application of the monoidal category to some particular setting, acting on some particular objects.

## Quotient algebras

\[
[edit](https://en.wikipedia.org/w/index.php?title=Tensor_product&action=edit&section=32)\]

A number of important subspaces of the [tensor algebra](https://en.wikipedia.org/wiki/Tensor_algebra) can be constructed as [quotients](<https://en.wikipedia.org/wiki/Quotient_space_(linear_algebra)>): these include the [exterior algebra](https://en.wikipedia.org/wiki/Exterior_algebra), the [symmetric algebra](https://en.wikipedia.org/wiki/Symmetric_algebra), the [Clifford algebra](https://en.wikipedia.org/wiki/Clifford_algebra), the [Weyl algebra](https://en.wikipedia.org/wiki/Weyl_algebra), and the [universal enveloping algebra](https://en.wikipedia.org/wiki/Universal_enveloping_algebra) in general.

The exterior algebra is constructed from the [exterior product](https://en.wikipedia.org/wiki/Exterior_product). Given a vector space *V*, the exterior product  is defined as:

When the underlying field of *V* does not have characteristic 2, then this definition is equivalent to:

The image of  in the exterior product is usually denoted  and satisfies, by construction, . Similar constructions are possible for  (*n* factors), giving rise to , the *n*th [exterior power](https://en.wikipedia.org/wiki/Exterior_power) of *V*. The latter notion is the basis of [differential *n*-forms](https://en.wikipedia.org/wiki/Differential_form).

The symmetric algebra is constructed in a similar manner, from the [symmetric product](https://en.wikipedia.org/wiki/Symmetric_tensor#symmetric_product):

More generally:

That is, in the symmetric algebra two adjacent vectors (and therefore all of them) can be interchanged. The resulting objects are called [symmetric tensors](https://en.wikipedia.org/wiki/Symmetric_tensor).

## In computer programming

\[
[edit](https://en.wikipedia.org/w/index.php?title=Tensor_product&action=edit&section=33)\]

[Array programming languages](https://en.wikipedia.org/wiki/Array_programming_languages) may have this pattern built in. For example, in [APL](https://en.wikipedia.org/wiki/APL_programming_language) the tensor product is expressed as `○.×` (for example `A ○.× B` or `A ○.× B ○.× C`). In [J](https://en.wikipedia.org/wiki/J_programming_language) the tensor product is the dyadic form of `*/` (for example `a */ b` or `a */ b */ c`).

J's treatment also allows the representation of some tensor fields, as `a` and `b` may be functions instead of constants. This product of two functions is a derived function, and if `a` and `b` are [differentiable](https://en.wikipedia.org/wiki/Differentiable_function), then `a */ b` is differentiable.

However, these kinds of notation are not universally present in array languages. Other array languages may require explicit treatment of indices (for example, [MATLAB](https://en.wikipedia.org/wiki/MATLAB)), and/or may not support [higher-order functions](https://en.wikipedia.org/wiki/Higher-order_function) such as the [Jacobian derivative](https://en.wikipedia.org/wiki/Jacobian_matrix_and_determinant) (for example, [Fortran](https://en.wikipedia.org/wiki/Fortran)/APL).

## Generalizations

\[
[edit](https://en.wikipedia.org/w/index.php?title=Tensor_product&action=edit&section=34)\]

A generalization of this concept can be found in [tensor product of modules](https://en.wikipedia.org/wiki/Tensor_product_of_modules).

## See also

\[
[edit](https://en.wikipedia.org/w/index.php?title=Tensor_product&action=edit&section=35)\]

***[tensor product](https://en.wiktionary.org/wiki/Special:Search/tensor%20product)***in Wiktionary, the free dictionary.

- [Dyadics](https://en.wikipedia.org/wiki/Dyadics) – Second order tensor in vector algebra
- [Extension of scalars](https://en.wikipedia.org/wiki/Extension_of_scalars) – Operation in algebra
- [Monoidal category](https://en.wikipedia.org/wiki/Monoidal_category) – Category admitting tensor products
- [Tensor algebra](https://en.wikipedia.org/wiki/Tensor_algebra) – Universal construction in multilinear algebra
- [Tensor contraction](https://en.wikipedia.org/wiki/Tensor_contraction) – Operation in mathematics
- [Topological tensor product](https://en.wikipedia.org/wiki/Topological_tensor_product) – Tensor product constructions for topological vector spaces

## Notes

\[
[edit](https://en.wikipedia.org/w/index.php?title=Tensor_product&action=edit&section=36)\]

1. [↑](https://en.wikipedia.org/wiki/Tensor_product#cite_ref-1) [Introduction to the Tensor Product](https://web.math.ucsb.edu/~jhateley/project/tensor.pdf)
2. [1](https://en.wikipedia.org/wiki/Tensor_product#cite_ref-FOOTNOTETrèves2006403–404_2-0) [2](https://en.wikipedia.org/wiki/Tensor_product#cite_ref-FOOTNOTETrèves2006403–404_2-1) [Trèves 2006](https://en.wikipedia.org/wiki/Tensor_product#CITEREFTrèves2006), pp. 403–404.
3. [1](https://en.wikipedia.org/wiki/Tensor_product#cite_ref-FOOTNOTETrèves2006407_3-0) [2](https://en.wikipedia.org/wiki/Tensor_product#cite_ref-FOOTNOTETrèves2006407_3-1) [Trèves 2006](https://en.wikipedia.org/wiki/Tensor_product#CITEREFTrèves2006), pp. 407.
4. [↑](https://en.wikipedia.org/wiki/Tensor_product#cite_ref-4) [Hazewinkel, Michiel](https://en.wikipedia.org/wiki/Michiel_Hazewinkel); Gubareni, Nadezhda Mikhaĭlovna; Gubareni, Nadiya; Kirichenko, Vladimir V. (2004). *Algebras, rings and modules*. Springer. p. 100. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-1-4020-2690-4](https://en.wikipedia.org/wiki/Special:BookSources/978-1-4020-2690-4).
5. [↑](https://en.wikipedia.org/wiki/Tensor_product#cite_ref-5) [Bourbaki (1989)](https://en.wikipedia.org/wiki/Tensor_product#CITEREFBourbaki1989), p. 244 defines the usage "tensor product of *x* and *y*", elements of the respective modules.
6. [↑](https://en.wikipedia.org/wiki/Tensor_product#cite_ref-6) Analogous formulas also hold for [contravariant](https://en.wikipedia.org/wiki/Covariance_and_contravariance_of_vectors) tensors, as well as tensors of mixed variance. Although in many cases such as when there is an [inner product](https://en.wikipedia.org/wiki/Inner_product) defined, the distinction is irrelevant.
7. [↑](https://en.wikipedia.org/wiki/Tensor_product#cite_ref-7) ["The Coevaluation on Vector Spaces"](https://unapologetic.wordpress.com/2008/11/13/the-coevaluation-on-vector-spaces/). *The Unapologetic Mathematician*. 2008-11-13. [Archived](https://web.archive.org/web/20170202080439/https://unapologetic.wordpress.com/2008/11/13/the-coevaluation-on-vector-spaces/) from the original on 2017-02-02. Retrieved 2017-01-26.
8. [↑](https://en.wikipedia.org/wiki/Tensor_product#cite_ref-8) See [Dualizable object](https://en.wikipedia.org/wiki/Dualizable_object).
9. [↑](https://en.wikipedia.org/wiki/Tensor_product#cite_ref-9) Hungerford, Thomas W. (1974). *Algebra*. Springer. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-387-90518-9](https://en.wikipedia.org/wiki/Special:BookSources/0-387-90518-9).
10. [↑](https://en.wikipedia.org/wiki/Tensor_product#cite_ref-chen_10-0) Chen, Jungkai Alfred (Spring 2004), ["Tensor product"](http://www.math.ntu.edu.tw/~jkchen/S04AA/S04AAL10.pdf) (PDF), *Advanced Algebra II* (lecture notes), National Taiwan University, [archived](https://web.archive.org/web/20160304040639/http://www.math.ntu.edu.tw/~jkchen/S04AA/S04AAL10.pdf) (PDF) from the original on 2016-03-04`{{`[citation](https://en.wikipedia.org/wiki/Template:Citation)}}
:  CS1 maint: location missing publisher ([link](https://en.wikipedia.org/wiki/Category:CS1_maint:_location_missing_publisher))
11. [↑](https://en.wikipedia.org/wiki/Tensor_product#cite_ref-11) Abo, H.; [Seigal, A.](https://en.wikipedia.org/wiki/Anna_Seigal); [Sturmfels, B.](https://en.wikipedia.org/wiki/Bernd_Sturmfels) (2015). "Eigenconfigurations of Tensors". [arXiv](<https://en.wikipedia.org/wiki/ArXiv_(identifier)>):[1505.05729](https://arxiv.org/abs/1505.05729) \[[math.AG](https://arxiv.org/archive/math.AG)\].
12. [↑](https://en.wikipedia.org/wiki/Tensor_product#cite_ref-12) Garrett, Paul (July 22, 2010). ["Non-existence of tensor products of Hilbert spaces"](https://www-users.cse.umn.edu/~garrett/m/v/nonexistence_tensors.pdf) (PDF).
13. [↑](https://en.wikipedia.org/wiki/Tensor_product#cite_ref-13) Kadison, Richard V.; Ringrose, John R. (1997). *Fundamentals of the theory of operator algebras*. [Graduate Studies in Mathematics](https://en.wikipedia.org/wiki/Graduate_Studies_in_Mathematics). Vol. I. Providence, R.I.: [American Mathematical Society](https://en.wikipedia.org/wiki/American_Mathematical_Society). Thm. 2.6.4. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-8218-0819-1](https://en.wikipedia.org/wiki/Special:BookSources/978-0-8218-0819-1). [MR](<https://en.wikipedia.org/wiki/MR_(identifier)>) [1468229](https://mathscinet.ams.org/mathscinet-getitem?mr=1468229).
14. [↑](https://en.wikipedia.org/wiki/Tensor_product#cite_ref-An_Introduction_to_Manifolds_14-0) Tu, L. W. (2010). [*An Introduction to Manifolds*](https://en.wikipedia.org/wiki/An_Introduction_to_Manifolds). Universitext. Springer. p. 25. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-1-4419-7399-3](https://en.wikipedia.org/wiki/Special:BookSources/978-1-4419-7399-3).

## References

\[
[edit](https://en.wikipedia.org/w/index.php?title=Tensor_product&action=edit&section=37)\]

- [Bourbaki, Nicolas](https://en.wikipedia.org/wiki/Nicolas_Bourbaki) (1989). *Elements of mathematics, Algebra I*. Springer-Verlag. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [3-540-64243-9](https://en.wikipedia.org/wiki/Special:BookSources/3-540-64243-9).
- [Gowers, Timothy](https://en.wikipedia.org/wiki/Tim_Gowers). ["How to lose your fear of tensor products"](https://www.dpmms.cam.ac.uk/~wtg10/tensors3.html). [Archived](https://web.archive.org/web/20210507014709/https://www.dpmms.cam.ac.uk/~wtg10/tensors3.html) from the original on 7 May 2021.
- Grillet, Pierre A. (2007). *Abstract Algebra*. Springer Science+Business Media, LLC. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0387715674](https://en.wikipedia.org/wiki/Special:BookSources/978-0387715674).
- [Halmos, Paul](https://en.wikipedia.org/wiki/Paul_Halmos) (1974). *Finite dimensional vector spaces*. Springer. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-387-90093-4](https://en.wikipedia.org/wiki/Special:BookSources/0-387-90093-4).
- [Hungerford, Thomas W.](https://en.wikipedia.org/wiki/Thomas_W._Hungerford) (2003). *Algebra*. Springer. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0387905189](https://en.wikipedia.org/wiki/Special:BookSources/0387905189).
- [Lang, Serge](https://en.wikipedia.org/wiki/Serge_Lang) (2002), *[Algebra](<https://en.wikipedia.org/wiki/Algebra_(Lang)>)*, [Graduate Texts in Mathematics](https://en.wikipedia.org/wiki/Graduate_Texts_in_Mathematics), vol. 211 (Revised third ed.), New York: Springer-Verlag, [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-387-95385-4](https://en.wikipedia.org/wiki/Special:BookSources/978-0-387-95385-4), [MR](<https://en.wikipedia.org/wiki/MR_(identifier)>) [1878556](https://mathscinet.ams.org/mathscinet-getitem?mr=1878556), [Zbl](<https://en.wikipedia.org/wiki/Zbl_(identifier)>) [0984.00001](https://zbmath.org/?format=complete&q=an:0984.00001)
- [Mac Lane, S.](https://en.wikipedia.org/wiki/Saunders_Mac_Lane); [Birkhoff, G.](https://en.wikipedia.org/wiki/Garrett_Birkhoff) (1999). *Algebra*. AMS Chelsea. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-8218-1646-2](https://en.wikipedia.org/wiki/Special:BookSources/0-8218-1646-2).
- Aguiar, M.; Mahajan, S. (2010). *Monoidal functors, species and Hopf algebras*. CRM Monograph Series Vol 29. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-8218-4776-3](https://en.wikipedia.org/wiki/Special:BookSources/978-0-8218-4776-3).
- [Trèves, François](https://en.wikipedia.org/wiki/François_Trèves) (2006) \[1967\]. *Topological Vector Spaces, Distributions and Kernels*. Mineola, N.Y.: Dover Publications. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-486-45352-1](https://en.wikipedia.org/wiki/Special:BookSources/978-0-486-45352-1). [OCLC](<https://en.wikipedia.org/wiki/OCLC_(identifier)>) [853623322](https://search.worldcat.org/oclc/853623322).
- ["Bibliography on the nonabelian tensor product of groups"](http://pages.bangor.ac.uk/~mas010/nonabtens.html).
