---
source_url: https://en.wikipedia.org/wiki/Equivariant_map
ingested: 2026-12-28
kind: web-capture
title: "Equivariant map"
sha256: 90c0d16bbd15bebe36df78b4b405e669395d18b4f8d675a8d34a1c9375be8749
---
# Equivariant map

In [mathematics](https://en.wikipedia.org/wiki/Mathematics), **equivariance** is a form of [symmetry](https://en.wikipedia.org/wiki/Symmetry) for [functions](<https://en.wikipedia.org/wiki/Function_(mathematics)>) from one space with symmetry to another (such as [symmetric spaces](https://en.wikipedia.org/wiki/Symmetric_space)). A function is said to be an **equivariant map** when its domain and codomain are [acted on](<https://en.wikipedia.org/wiki/Group_action_(mathematics)>) by the same [symmetry group](https://en.wikipedia.org/wiki/Symmetry_group), and when the function [commutes](https://en.wikipedia.org/wiki/Commutative_property) with the action of the group. That is, applying a symmetry transformation and then computing the function produces the same result as computing the function and then applying the transformation.

Equivariant maps generalize the concept of [invariants](<https://en.wikipedia.org/wiki/Invariant_(mathematics)>), functions whose value is unchanged by a symmetry transformation of their argument. The value of an equivariant map is often (imprecisely) called an invariant.

In [statistical inference](https://en.wikipedia.org/wiki/Statistical_inference), equivariance under statistical transformations of data is an important property of various estimation methods; see [invariant estimator](https://en.wikipedia.org/wiki/Invariant_estimator) for details. In pure mathematics, equivariance is a central object of study in [equivariant topology](https://en.wikipedia.org/wiki/Equivariant_topology) and its subtopics [equivariant cohomology](https://en.wikipedia.org/wiki/Equivariant_cohomology) and [equivariant stable homotopy theory](https://en.wikipedia.org/wiki/Equivariant_stable_homotopy_theory).

## Examples

\[
[edit](https://en.wikipedia.org/w/index.php?title=Equivariant_map&action=edit&section=1)\]

### Elementary geometry

\[
[edit](https://en.wikipedia.org/w/index.php?title=Equivariant_map&action=edit&section=2)\]

In the geometry of [triangles](https://en.wikipedia.org/wiki/Triangle), the [area](https://en.wikipedia.org/wiki/Area) and [perimeter](https://en.wikipedia.org/wiki/Perimeter) of a triangle are invariants under [Euclidean transformations](https://en.wikipedia.org/wiki/Euclidean_transformation): translating, rotating, or reflecting a triangle does not change its area or perimeter. However, [triangle centers](https://en.wikipedia.org/wiki/Triangle_center) such as the [centroid](https://en.wikipedia.org/wiki/Centroid), [circumcenter](https://en.wikipedia.org/wiki/Circumcenter), [incenter](https://en.wikipedia.org/wiki/Incenter) and [orthocenter](https://en.wikipedia.org/wiki/Orthocenter) are not invariant, because moving a triangle will also cause its centers to move. Instead, these centers are equivariant: applying any Euclidean [congruence](<https://en.wikipedia.org/wiki/Congruence_(geometry)>) (a combination of a translation and rotation) to a triangle, and then constructing its center, produces the same point as constructing the center first, and then applying the same congruence to the center. More generally, all triangle centers are also equivariant under [similarity transformations](<https://en.wikipedia.org/wiki/Similarity_(geometry)>) (combinations of translation, rotation, reflection, and scaling),<sup>[\[1\]](https://en.wikipedia.org/wiki/Equivariant_map#cite_note-1)</sup>
and the centroid is equivariant under [affine transformations](https://en.wikipedia.org/wiki/Affine_transformation).[\[2\]](https://en.wikipedia.org/wiki/Equivariant_map#cite_note-2)

The same function may be an invariant for one group of symmetries and equivariant for a different group of symmetries. For instance, under similarity transformations instead of congruences the area and perimeter are no longer invariant: scaling a triangle also changes its area and perimeter. However, these changes happen in a predictable way: if a triangle is scaled by a factor of s, the perimeter also scales by s and the area scales by *s*<sup>2</sup>. In this way, the function mapping each triangle to its area or perimeter can be seen as equivariant for a multiplicative group action of the scaling transformations on the positive real numbers.

### Statistics

\[
[edit](https://en.wikipedia.org/w/index.php?title=Equivariant_map&action=edit&section=3)\]

Another class of simple examples comes from [statistical estimation](https://en.wikipedia.org/wiki/Statistical_estimation). The [mean](https://en.wikipedia.org/wiki/Mean) of a sample (a set of real numbers) is commonly used as a [central tendency](https://en.wikipedia.org/wiki/Central_tendency) of the sample. It is equivariant under [linear transformations](<https://en.wikipedia.org/wiki/Linear_function_(calculus)>) of the real numbers, so for instance it is unaffected by the choice of units used to represent the numbers. By contrast, the mean is not equivariant with respect to nonlinear transformations such as exponentials.

The [median](https://en.wikipedia.org/wiki/Median) of a sample is equivariant for a much larger group of transformations, the (strictly) [monotonic functions](https://en.wikipedia.org/wiki/Monotonic_function) of the real numbers. This analysis indicates that the median is more [robust](https://en.wikipedia.org/wiki/Robust_statistics) against certain kinds of changes to a data set, and that (unlike the mean) it is meaningful for [ordinal data](https://en.wikipedia.org/wiki/Ordinal_data).[\[3\]](https://en.wikipedia.org/wiki/Equivariant_map#cite_note-3)

The concepts of an [invariant estimator](https://en.wikipedia.org/wiki/Invariant_estimator) and equivariant estimator have been used to formalize this style of analysis.

### Representation theory

\[
[edit](https://en.wikipedia.org/w/index.php?title=Equivariant_map&action=edit&section=4)\]

In the [representation theory of finite groups](https://en.wikipedia.org/wiki/Representation_theory_of_finite_groups), a vector space equipped with a group that acts by linear transformations of the space is called a [linear representation](https://en.wikipedia.org/wiki/Linear_representation) of the group.
A [linear map](https://en.wikipedia.org/wiki/Linear_map) that commutes with the action is called an **intertwiner**. That is, an intertwiner is just an equivariant linear map between two representations. Alternatively, an intertwiner for representations of a group G over a [field](<https://en.wikipedia.org/wiki/Field_(mathematics)>) K is the same thing as a [module homomorphism](<https://en.wikipedia.org/wiki/Module_(mathematics)>) of *K*\[*G*\]-[modules](<https://en.wikipedia.org/wiki/Module_(mathematics)>), where *K*\[*G*\] is the [group ring](https://en.wikipedia.org/wiki/Group_ring) of *G*.[\[4\]](https://en.wikipedia.org/wiki/Equivariant_map#cite_note-4)

Under some conditions, if *X* and *Y* are both [irreducible representations](https://en.wikipedia.org/wiki/Irreducible_representation), then an intertwiner (other than the [zero map](https://en.wikipedia.org/wiki/Zero_map)) only exists if the two representations are equivalent (that is, are [isomorphic](https://en.wikipedia.org/wiki/Isomorphic) as [modules](<https://en.wikipedia.org/wiki/Module_(mathematics)>)). That intertwiner is then unique [up to](https://en.wikipedia.org/wiki/Up_to) a multiplicative factor (a non-zero [scalar](<https://en.wikipedia.org/wiki/Scalar_(mathematics)>) from K). These properties hold when the image of *K*\[*G*\] is a simple algebra, with centre K (by what is called [Schur's lemma](https://en.wikipedia.org/wiki/Schur's_lemma): see [simple module](https://en.wikipedia.org/wiki/Simple_module)). As a consequence, in important cases the construction of an intertwiner is enough to show the representations are effectively the same.[\[5\]](https://en.wikipedia.org/wiki/Equivariant_map#cite_note-5)

## Formalization

\[
[edit](https://en.wikipedia.org/w/index.php?title=Equivariant_map&action=edit&section=5)\]

Equivariance can be formalized using the concept of a [G-set](<https://en.wikipedia.org/wiki/Group_action_(mathematics)>) for a [group](<https://en.wikipedia.org/wiki/Group_(mathematics)>) G. This is a [mathematical object](https://en.wikipedia.org/wiki/Mathematical_object) consisting of a [mathematical set](<https://en.wikipedia.org/wiki/Set_(mathematics)>) S and a [group action](<https://en.wikipedia.org/wiki/Group_action_(mathematics)>) (on the left) of G on S.
If X and Y are both G-sets for the same group G, then a function *f* : *X* → *Y* is said to be equivariant if

  *f*(*g*·*x*) = *g*·*f*(*x*)

for all *g* ∈ *G* and all *x* in *X*.[\[6\]](https://en.wikipedia.org/wiki/Equivariant_map#cite_note-6)

If one or both of the actions are right actions the equivariance condition may be suitably modified:

  *f*(*x*·*g*) = *f*(*x*)·*g*; (right-right)
  *f*(*x*·*g*) = *g*<sup>−1</sup>·*f*(*x*); (right-left)
  *f*(*g*·*x*) = *f*(*x*)·*g*<sup>−1</sup>; (left-right)

Equivariant maps are [morphisms](https://en.wikipedia.org/wiki/Morphism) in the [category](<https://en.wikipedia.org/wiki/Category_(mathematics)>) of *G*-sets (for a fixed *G*).<sup>[\[7\]](https://en.wikipedia.org/wiki/Equivariant_map#cite_note-grm-7)</sup> Hence they are also known as ***G*-morphisms**,[\[7\]](https://en.wikipedia.org/wiki/Equivariant_map#cite_note-grm-7)***G*-maps**,<sup>[\[8\]](https://en.wikipedia.org/wiki/Equivariant_map#cite_note-8)</sup> or ***G*-homomorphisms**.[\[9\]](https://en.wikipedia.org/wiki/Equivariant_map#cite_note-9)[Isomorphisms](https://en.wikipedia.org/wiki/Isomorphism) of *G*-sets are simply [bijective](https://en.wikipedia.org/wiki/Bijective) equivariant maps.[\[7\]](https://en.wikipedia.org/wiki/Equivariant_map#cite_note-grm-7)

The equivariance condition can also be understood as the following [commutative diagram](https://en.wikipedia.org/wiki/Commutative_diagram).  Note that  denotes the map that takes an element  and returns .

## Generalization

\[
[edit](https://en.wikipedia.org/w/index.php?title=Equivariant_map&action=edit&section=6)\]

Equivariant maps can be generalized to arbitrary [categories](<https://en.wikipedia.org/wiki/Category_(mathematics)>) in a straightforward manner. Every group *G* can be viewed as a category with a single object ([morphisms](https://en.wikipedia.org/wiki/Morphism) in this category are just the elements of *G*). Given an arbitrary category *C*, a *representation* of *G* in the category *C* is a [functor](https://en.wikipedia.org/wiki/Functor) from *G* to *C*.<sup>[\[10\]](https://en.wikipedia.org/wiki/Equivariant_map#cite_note-10)</sup> Such a functor selects an object of *C* and a [subgroup](https://en.wikipedia.org/wiki/Subgroup) of [automorphisms](https://en.wikipedia.org/wiki/Automorphism) of that object. For example, a *G*-set is equivalent to a functor from *G* to the [category of sets](https://en.wikipedia.org/wiki/Category_of_sets), **Set**, and a linear representation is equivalent to a functor to the [category of vector spaces](https://en.wikipedia.org/wiki/Category_of_vector_spaces) over a field, **Vect**<sub>*K*</sub>.

Given two representations, ρ and σ, of *G* in *C*, an equivariant map between those representations is simply a [natural transformation](https://en.wikipedia.org/wiki/Natural_transformation) from ρ to σ. Using natural transformations as morphisms, one can form the category of all representations of *G* in *C*. This is just the [functor category](https://en.wikipedia.org/wiki/Functor_category) *C*<sup>*G*</sup>.

For another example, take *C* = **Top**, the [category of topological spaces](https://en.wikipedia.org/wiki/Category_of_topological_spaces). A representation of *G* in **Top** is a [topological space](https://en.wikipedia.org/wiki/Topological_space) on which *G* acts [continuously](https://en.wikipedia.org/wiki/Continuous_function). An equivariant map is then a continuous map *f*: *X* → *Y* between representations which commutes with the action of *G*.

## See also

\[
[edit](https://en.wikipedia.org/w/index.php?title=Equivariant_map&action=edit&section=7)\]

- [Curtis–Hedlund–Lyndon theorem](https://en.wikipedia.org/wiki/Curtis–Hedlund–Lyndon_theorem), a characterization of [cellular automata](https://en.wikipedia.org/wiki/Cellular_automata) in terms of equivariant maps

## References

\[
[edit](https://en.wikipedia.org/w/index.php?title=Equivariant_map&action=edit&section=8)\]

1. [↑](https://en.wikipedia.org/wiki/Equivariant_map#cite_ref-1) [Kimberling, Clark](https://en.wikipedia.org/wiki/Clark_Kimberling) (1994), "Central Points and Central Lines in the Plane of a Triangle", *[Mathematics Magazine](https://en.wikipedia.org/wiki/Mathematics_Magazine)*, **67** (3): 163–187, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.2307/2690608](https://doi.org/10.2307%2F2690608), [JSTOR](<https://en.wikipedia.org/wiki/JSTOR_(identifier)>) [2690608](https://www.jstor.org/stable/2690608), [MR](<https://en.wikipedia.org/wiki/MR_(identifier)>) [1573021](https://mathscinet.ams.org/mathscinet-getitem?mr=1573021). "Similar triangles have similarly situated centers", p. 164.
2. [↑](https://en.wikipedia.org/wiki/Equivariant_map#cite_ref-2) The centroid is the only affine equivariant center of a triangle, but more general convex bodies can have other affine equivariant centers; see e.g. Neumann, B. H. (1939), "On some affine invariants of closed convex regions", *Journal of the London Mathematical Society*, Second Series, **14** (4): 262–272, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1112/jlms/s1-14.4.262](https://doi.org/10.1112%2Fjlms%2Fs1-14.4.262), [MR](<https://en.wikipedia.org/wiki/MR_(identifier)>) [0000978](https://mathscinet.ams.org/mathscinet-getitem?mr=0000978).
3. [↑](https://en.wikipedia.org/wiki/Equivariant_map#cite_ref-3) Sarle, Warren S. (September 14, 1997), [*Measurement theory: Frequently asked questions (Version 3)*](https://web.archive.org/web/20220403003741/http://www.medicine.mcgill.ca/epidemiology/courses/EPIB654/Summer2010/EF/measurement%20scales.pdf) (PDF), SAS Institute Inc., archived from [the original](https://www.medicine.mcgill.ca/epidemiology/courses/EPIB654/Summer2010/EF/measurement%20scales.pdf) (PDF) on April 3, 2022, retrieved April 24, 2016. Revision of a chapter in *Disseminations of the International Statistical Applications Institute* (4th ed.), vol. 1, 1995, Wichita: ACG Press, pp. 61–66.
4. [↑](https://en.wikipedia.org/wiki/Equivariant_map#cite_ref-4) Fuchs, Jürgen; Schweigert, Christoph (1997), [*Symmetries, Lie algebras and representations: A graduate course for physicists*](https://books.google.com/books?id=B_JQryjNYyAC&pg=PA70), Cambridge Monographs on Mathematical Physics, Cambridge University Press, Cambridge, p. 70, [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-521-56001-2](https://en.wikipedia.org/wiki/Special:BookSources/0-521-56001-2), [MR](<https://en.wikipedia.org/wiki/MR_(identifier)>) [1473220](https://mathscinet.ams.org/mathscinet-getitem?mr=1473220).
5. [↑](https://en.wikipedia.org/wiki/Equivariant_map#cite_ref-5) Sexl, Roman U.; Urbantke, Helmuth K. (2001), [*Relativity, groups, particles: Special relativity and relativistic symmetry in field and particle physics*](https://books.google.com/books?id=iyj0CAAAQBAJ&pg=PA165), Springer Physics, Vienna: Springer-Verlag, p. 165, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/978-3-7091-6234-7](https://doi.org/10.1007%2F978-3-7091-6234-7), [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [3-211-83443-5](https://en.wikipedia.org/wiki/Special:BookSources/3-211-83443-5), [MR](<https://en.wikipedia.org/wiki/MR_(identifier)>) [1798479](https://mathscinet.ams.org/mathscinet-getitem?mr=1798479).
6. [↑](https://en.wikipedia.org/wiki/Equivariant_map#cite_ref-6) Pitts, Andrew M. (2013), [*Nominal Sets: Names and Symmetry in Computer Science*](https://books.google.com/books?id=VVehscCSPh8C&pg=PA14), Cambridge Tracts in Theoretical Computer Science, vol. 57, Cambridge University Press, Definition 1.2, p. 14, [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [9781107244689](https://en.wikipedia.org/wiki/Special:BookSources/9781107244689).
7. [1](https://en.wikipedia.org/wiki/Equivariant_map#cite_ref-grm_7-0) [2](https://en.wikipedia.org/wiki/Equivariant_map#cite_ref-grm_7-1) [3](https://en.wikipedia.org/wiki/Equivariant_map#cite_ref-grm_7-2) Auslander, Maurice; Buchsbaum, David (2014), [*Groups, Rings, Modules*](https://books.google.com/books?id=VW2TAwAAQBAJ&pg=PA86), Dover Books on Mathematics, Dover Publications, pp. 86–87, [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [9780486490823](https://en.wikipedia.org/wiki/Special:BookSources/9780486490823).
8. [↑](https://en.wikipedia.org/wiki/Equivariant_map#cite_ref-8) Segal, G. B. (1971), "Equivariant stable homotopy theory", *Actes du Congrès International des Mathématiciens (Nice, 1970), Tome 2*, Gauthier-Villars, Paris, pp. 59–63, [MR](<https://en.wikipedia.org/wiki/MR_(identifier)>) [0423340](https://mathscinet.ams.org/mathscinet-getitem?mr=0423340).
9. [↑](https://en.wikipedia.org/wiki/Equivariant_map#cite_ref-9) Adhikari, Mahima Ranjan; Adhikari, Avishek (2014), [*Basic modern algebra with applications*](https://books.google.com/books?id=lBO7BAAAQBAJ&pg=PA142), New Delhi: Springer, p. 142, [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/978-81-322-1599-8](https://doi.org/10.1007%2F978-81-322-1599-8), [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-81-322-1598-1](https://en.wikipedia.org/wiki/Special:BookSources/978-81-322-1598-1), [MR](<https://en.wikipedia.org/wiki/MR_(identifier)>) [3155599](https://mathscinet.ams.org/mathscinet-getitem?mr=3155599).
10. [↑](https://en.wikipedia.org/wiki/Equivariant_map#cite_ref-10) Wellner, Zoe (May 3, 2024). [""Colorful Equivariant Topological Methods in Discrete Mathematics""](https://kilthub.cmu.edu/articles/thesis/Colorful_Equivariant_Topological_Methods_in_Discrete_Mathematics/27307428?file=50004795). *kilthub.cmu.edu*. Retrieved 2026-09-05.
